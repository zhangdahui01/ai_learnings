#!/usr/bin/env python3
"""Install the QA agent-team kit into a repository, create the shared knowledge repo, or audit both.

    python3 scaffold.py install --repo <repo dir> [--name NAME] [--one-line TEXT] [--test-command CMD]
                                [--brain-path ../testops-brain] [--skills-dir skills] [--agents-dir agents]
                                [--with-patent] [--dry-run]
    python3 scaffold.py brain --dir <knowledge repo dir> [--with-patent] [--dry-run]
    python3 scaffold.py check --repo <repo dir> [--brain <knowledge repo dir>]

Nothing is ever overwritten: a file that already exists is kept and listed as "kept". Stdlib only.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")

REPO_FILES = [  # (template, destination; {skills} and {agents} are replaced)
    ("AGENTS.md.tmpl", "AGENTS.md"),
    ("REVIEW.md.tmpl", "REVIEW.md"),
    ("map.md.tmpl", "docs/map.md"),
    ("pull_request_template.md.tmpl", ".github/pull_request_template.md"),
    ("dispatch.json.tmpl", "{agents}/dispatch.json"),
    ("handoff/SKILL.md", "{skills}/handoff/SKILL.md"),
    ("verify/SKILL.md", "{skills}/verify/SKILL.md"),
    ("../scripts/chain_verify.py", "scripts/chain_verify.py"),
]
REQUIRED = ["AGENTS.md", "REVIEW.md", "docs/map.md", "{agents}/dispatch.json", "{agents}/author.md",
            "{agents}/verifier.md", "{agents}/reviewer.md", "{skills}/handoff/SKILL.md", "{skills}/verify/SKILL.md",
            "scripts/chain_verify.py"]
BRAIN_REQUIRED = ["index.md", "system-map/README.md", "runbooks", "incidents", "decisions", "journal", "evals"]
CLAUDE_POINTER = "Read `AGENTS.md` first; it is the single source of instructions for every agent in this repository.\n"


def _render(text: str, values: dict) -> str:
    for key, value in values.items():
        text = text.replace("{{%s}}" % key, value)
    return text


def _write(path: str, text: str, dry_run: bool, log: list) -> None:
    if os.path.exists(path):
        log.append(("kept", path))
        return
    log.append(("new", path))
    if dry_run:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _read(*parts) -> str:
    with open(os.path.join(TEMPLATES, *parts), encoding="utf-8") as f:
        return f.read()


def _role_files(folder: str) -> list:
    return sorted(name for name in os.listdir(os.path.join(TEMPLATES, folder)) if name.endswith(".md"))


def install(repo: str, name="", one_line="", test_command="", brain_path="../testops-brain", skills_dir="skills",
            agents_dir="agents", with_patent=False, dry_run=False) -> list:
    repo = os.path.abspath(repo)
    if not os.path.isdir(repo):
        raise SystemExit("not a directory: %s" % repo)
    values = {
        "REPO_NAME": name or os.path.basename(repo),
        "ONE_LINE": one_line or "(one sentence: what this repository is and which hop of the chain it owns)",
        "TEST_COMMAND": test_command or "(the one command that runs this repository's checks)",
        "BRAIN_PATH": brain_path,
    }
    places = {"skills": skills_dir.strip("/"), "agents": agents_dir.strip("/")}
    log = []
    for template, dest in REPO_FILES:
        _write(os.path.join(repo, dest.format(**places)), _render(_read(template), values), dry_run, log)
    for role in _role_files("roles"):
        _write(os.path.join(repo, places["agents"], role), _read("roles", role), dry_run, log)
    if with_patent:
        for role in _role_files("patent-roles"):
            _write(os.path.join(repo, places["agents"], "patent", role), _read("patent-roles", role), dry_run, log)
    claude = os.path.join(repo, "CLAUDE.md")
    if os.path.exists(claude):
        with open(claude, encoding="utf-8") as f:
            log.append(("kept" if "AGENTS.md" in f.read() else "kept, add a line that points to AGENTS.md", claude))
    else:
        _write(claude, CLAUDE_POINTER, dry_run, log)
    return log


def brain(directory: str, with_patent=False, dry_run=False) -> list:
    directory = os.path.abspath(directory)
    log = []
    root = os.path.join(TEMPLATES, "brain")
    for base, _dirs, files in os.walk(root):
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(base, name), root)
            if rel.startswith("patents") and not with_patent:
                continue
            _write(os.path.join(directory, rel), _read("brain", rel), dry_run, log)
    for role in _role_files("roles"):
        _write(os.path.join(directory, "agents", role), _read("roles", role), dry_run, log)
    _write(os.path.join(directory, "agents", "dispatch.json"), _read("dispatch.json.tmpl"), dry_run, log)
    if with_patent:
        for role in _role_files("patent-roles"):
            _write(os.path.join(directory, "agents", "patent", role), _read("patent-roles", role), dry_run, log)
    return log


def check(repo: str, brain_dir="", skills_dir="skills", agents_dir="agents") -> tuple:
    """Returns (rows, ok): one row per required piece, and whether nothing required is missing."""
    repo = os.path.abspath(repo)
    places = {"skills": skills_dir.strip("/"), "agents": agents_dir.strip("/")}
    rows = []
    for rel in REQUIRED:
        rel = rel.format(**places)
        rows.append((rel, os.path.exists(os.path.join(repo, rel))))
    agents_md = os.path.join(repo, "AGENTS.md")
    if os.path.exists(agents_md):
        with open(agents_md, encoding="utf-8") as f:
            lines = f.read().splitlines()
        rows.append(("AGENTS.md is 100 lines or fewer (%d)" % len(lines), len(lines) <= 100))
        rows.append(("AGENTS.md has no unfilled placeholder", not any("{{" in line for line in lines)))
    if brain_dir:
        for rel in BRAIN_REQUIRED:
            rows.append(("brain: " + rel, os.path.exists(os.path.join(os.path.abspath(brain_dir), rel))))
    return rows, all(present for _name, present in rows)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("install")
    p.add_argument("--repo", required=True)
    p.add_argument("--name", default="")
    p.add_argument("--one-line", default="")
    p.add_argument("--test-command", default="")
    p.add_argument("--brain-path", default="../testops-brain")
    p.add_argument("--skills-dir", default="skills")
    p.add_argument("--agents-dir", default="agents")
    p.add_argument("--with-patent", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("brain")
    p.add_argument("--dir", required=True)
    p.add_argument("--with-patent", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("check")
    p.add_argument("--repo", required=True)
    p.add_argument("--brain", default="")
    p.add_argument("--skills-dir", default="skills")
    p.add_argument("--agents-dir", default="agents")
    args = parser.parse_args(argv)
    if args.command == "check":
        rows, ok = check(args.repo, args.brain, args.skills_dir, args.agents_dir)
        for name, present in rows:
            print("  %-7s %s" % ("ok" if present else "MISSING", name))
        return 0 if ok else 1
    if args.command == "install":
        log = install(args.repo, args.name, args.one_line, args.test_command, args.brain_path, args.skills_dir,
                      args.agents_dir, args.with_patent, args.dry_run)
    else:
        log = brain(args.dir, args.with_patent, args.dry_run)
    for action, path in log:
        print("  %-5s %s" % (action, path))
    print("%s%d new, %d kept" % ("dry run: " if args.dry_run else "", sum(a == "new" for a, _ in log),
                                 sum(a != "new" for a, _ in log)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
