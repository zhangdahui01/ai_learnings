#!/usr/bin/env python3
"""Hop-by-hop verification of an end-to-end chain, with evidence (stdlib only).

A chain is an ordered list of hops (portal -> orchestrator -> gateway -> agent -> device -> report ...).
Each hop has a read-only probe that answers one question, "did this hop happen for this run?", and
returns evidence. The runner stops judging at the first hop that failed or has not happened yet, so the
answer is always "the chain is intact" or "it broke at hop N, here is the evidence and the known cause".

    from chain_verify import Chain, Hop, ok, fail, wait, skip, KnownFailure, main

    def portal(ctx):
        row = ctx["db"].report(ctx["run_id"])
        return ok("report %s exists" % row["id"], report=row) if row else fail("no report row")

    chain = Chain("app-e2e", [Hop("portal", "Portal created the run", "portal", portal), ...],
                  known_failures=[KnownFailure(r"no idle .* device", "device", "no free device", "re-register devices")])
    sys.exit(main(chain, context_factory))

Probe results: ok (hop proven), fail (hop proven broken), wait (not happened yet), skip (cannot be checked
here, e.g. no credentials: the chain goes on and the verdict says which hops were not verified).
"""
import argparse
import json
import re
import sys
import time
from dataclasses import dataclass, field
from typing import Callable, List, Optional

PASS, FAIL, WAIT, SKIP, NOT_REACHED = "PASS", "FAIL", "WAIT", "SKIP", "NOT_REACHED"
CATEGORIES = ("product", "case", "environment", "device", "config", "unknown")

_SECRET_PATTERNS = (
    re.compile(r"eyJ[0-9A-Za-z_-]{8,}\.[0-9A-Za-z_-]{8,}\.[0-9A-Za-z_-]{4,}"),
    re.compile(r"(?i)(bearer\s+)[0-9A-Za-z._~+/=-]{12,}"),
    re.compile(r"(?i)((?:token|password|secret|cookie)\"?\s*[:=]\s*\"?)[^\s\",}]{6,}"),
)


def redact(text) -> str:
    """Mask JWTs, bearer tokens and token/password/secret values in evidence text."""
    text = str(text)
    text = _SECRET_PATTERNS[0].sub("<jwt>", text)
    text = _SECRET_PATTERNS[1].sub(r"\1<redacted>", text)
    return _SECRET_PATTERNS[2].sub(r"\1<redacted>", text)


def _clean(value):
    if isinstance(value, dict):
        return {str(k): ("<redacted>" if re.search(r"(?i)token|password|secret|cookie", str(k)) else _clean(v))
                for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return redact(value)


@dataclass
class Result:
    status: str
    detail: str = ""
    evidence: dict = field(default_factory=dict)
    hint: str = ""
    category: str = ""


def ok(detail="", **evidence) -> Result:
    return Result(PASS, detail, evidence)


def fail(detail="", hint="", category="", **evidence) -> Result:
    return Result(FAIL, detail, evidence, hint, category)


def wait(detail="", **evidence) -> Result:
    return Result(WAIT, detail, evidence)


def skip(detail="", **evidence) -> Result:
    return Result(SKIP, detail, evidence)


@dataclass
class Hop:
    key: str
    title: str
    owner: str
    probe: Callable[[dict], Result]


@dataclass
class KnownFailure:
    pattern: str
    category: str
    cause: str
    fix: str


@dataclass
class Chain:
    name: str
    hops: List[Hop]
    known_failures: List[KnownFailure] = field(default_factory=list)


@dataclass
class Report:
    chain: str
    run_id: str
    results: list
    verdict: str
    broken_at: Optional[str]
    diagnosis: Optional[dict]
    unverified: list

    @property
    def exit_code(self) -> int:
        return {"PASS": 0, "FAIL": 1}.get(self.verdict, 2)

    def to_dict(self) -> dict:
        return {"chain": self.chain, "run_id": self.run_id, "verdict": self.verdict, "broken_at": self.broken_at,
                "diagnosis": self.diagnosis, "unverified": self.unverified, "hops": self.results}

    def to_markdown(self) -> str:
        mark = {PASS: "PASS", FAIL: "FAIL", WAIT: "WAIT", SKIP: "SKIP", NOT_REACHED: "-"}
        lines = ["### Chain %s, run %s: %s" % (self.chain, self.run_id, self.verdict), "",
                 "| # | hop | owner | status | detail |", "|---|---|---|---|---|"]
        for i, r in enumerate(self.results, 1):
            lines.append("| %d | %s | %s | %s | %s |" % (i, r["title"], r["owner"], mark[r["status"]],
                                                      r["detail"].replace("|", "/").replace("\n", " ")[:160]))
        if self.diagnosis:
            d = self.diagnosis
            lines += ["", "**Broken at:** %s" % self.broken_at, "**Category:** %s" % d["category"],
                      "**Cause:** %s" % d["cause"], "**Suggested fix:** %s" % d["fix"]]
        if self.unverified:
            lines += ["", "**Not verified here:** %s" % ", ".join(self.unverified)]
        return "\n".join(lines) + "\n"


def diagnose(chain: Chain, hop: Hop, result: Result) -> dict:
    """Known cause of a failed hop: first matching known failure, else the probe's own hint and category."""
    category = result.category if result.category in CATEGORIES else "unknown"
    if result.evidence.get("unlinked"):
        # Evidence that is not tied to this run by an id must not be turned into a definite cause.
        return {"category": category, "cause": redact(result.detail), "matched": None, "linked": False,
                "fix": result.hint or "collect the evidence of hop '%s' and decide by hand" % hop.key}
    text = result.detail + " " + json.dumps(_clean(result.evidence), default=str, ensure_ascii=False)
    for known in chain.known_failures:
        if re.search(known.pattern, text, re.I | re.S):
            return {"category": known.category, "cause": known.cause, "fix": known.fix, "matched": known.pattern}
    return {"category": category, "cause": redact(result.detail) or "no known cause matched",
            "fix": result.hint or "collect the evidence of hop '%s' and decide by hand" % hop.key, "matched": None}


def run_once(chain: Chain, ctx: dict) -> Report:
    results, broken_at, diagnosis, unverified, stopped, verdict = [], None, None, [], False, "PASS"
    for hop in chain.hops:
        if stopped:
            results.append({"key": hop.key, "title": hop.title, "owner": hop.owner, "status": NOT_REACHED,
                            "detail": "", "evidence": {}})
            continue
        try:
            result = hop.probe(ctx)
            if not isinstance(result, Result):
                result = fail("probe returned %r instead of a Result" % type(result).__name__, category="config")
        except Exception as e:  # a probe that cannot run proves nothing about the hop
            result = skip("probe error: %s: %s" % (type(e).__name__, redact(e)))
        results.append({"key": hop.key, "title": hop.title, "owner": hop.owner, "status": result.status,
                        "detail": redact(result.detail), "evidence": _clean(result.evidence)})
        if result.status == FAIL:
            stopped, verdict, broken_at = True, "FAIL", hop.key
            diagnosis = diagnose(chain, hop, result)
        elif result.status == WAIT:
            stopped, verdict, broken_at = True, "INCOMPLETE", hop.key
        elif result.status == SKIP:
            unverified.append(hop.key)
    if verdict == "PASS" and unverified:
        verdict = "PASS_UNVERIFIED"
    return Report(chain.name, str(ctx.get("run_id", "")), results, verdict, broken_at, diagnosis, unverified)


def run(chain: Chain, ctx: dict, watch=False, timeout=1800, interval=20, sleep=time.sleep, clock=time.time,
        on_round=None) -> Report:
    """Run the chain once, or with ``watch`` keep re-running while a hop is still waiting."""
    deadline = clock() + timeout
    while True:
        report = run_once(chain, ctx)
        if on_round:
            on_round(report)
        if not watch or report.verdict != "INCOMPLETE" or clock() >= deadline:
            return report
        sleep(interval)


def print_report(report: Report, out=sys.stdout) -> None:
    out.write("chain %s  run %s  verdict %s\n" % (report.chain, report.run_id, report.verdict))
    for i, r in enumerate(report.results, 1):
        out.write("  %2d %-11s %-34s %s\n" % (i, r["status"], r["title"][:34], r["detail"][:120]))
    if report.diagnosis:
        d = report.diagnosis
        out.write("broken at %s [%s]\n  cause: %s\n  fix:   %s\n" % (report.broken_at, d["category"], d["cause"], d["fix"]))
    if report.unverified:
        out.write("not verified here: %s\n" % ", ".join(report.unverified))


def main(chain: Chain, context_factory: Callable[[argparse.Namespace], dict], argv=None, extra_args=None) -> int:
    parser = argparse.ArgumentParser(description="Verify the %s chain hop by hop (read-only)." % chain.name)
    parser.add_argument("--run-id", default="", help="id of the run to verify (default: the latest)")
    parser.add_argument("--watch", action="store_true", help="keep checking while a hop is still waiting")
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--interval", type=int, default=20)
    parser.add_argument("--json", dest="json_path", default="", help="write the evidence JSON to this file")
    parser.add_argument("--card", dest="card_path", default="", help="write the Markdown result card to this file")
    if extra_args:
        extra_args(parser)
    args = parser.parse_args(argv)
    ctx = context_factory(args)
    ctx.setdefault("run_id", args.run_id)
    report = run(chain, ctx, watch=args.watch, timeout=args.timeout, interval=args.interval)
    print_report(report)
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, ensure_ascii=False, indent=1, default=str)
    if args.card_path:
        with open(args.card_path, "w", encoding="utf-8") as f:
            f.write(report.to_markdown())
    return report.exit_code
