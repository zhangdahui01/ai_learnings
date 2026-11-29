import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import chain_verify as cv  # noqa: E402


def chain(*statuses, known=()):
    def probe(status):
        return lambda ctx: cv.Result(status, "detail of %s" % status)
    return cv.Chain("t", [cv.Hop("h%d" % i, "hop %d" % i, "owner", probe(s)) for i, s in enumerate(statuses)], list(known))


class ChainVerifyTest(unittest.TestCase):
    def test_all_pass(self):
        report = cv.run_once(chain(cv.PASS, cv.PASS), {"run_id": 7})
        self.assertEqual((report.verdict, report.exit_code, report.broken_at), ("PASS", 0, None))

    def test_stops_at_first_failure_and_marks_the_rest_not_reached(self):
        report = cv.run_once(chain(cv.PASS, cv.FAIL, cv.PASS), {})
        self.assertEqual(report.verdict, "FAIL")
        self.assertEqual(report.broken_at, "h1")
        self.assertEqual([r["status"] for r in report.results], [cv.PASS, cv.FAIL, cv.NOT_REACHED])
        self.assertEqual(report.exit_code, 1)

    def test_wait_is_incomplete_not_failed(self):
        report = cv.run_once(chain(cv.PASS, cv.WAIT, cv.PASS), {})
        self.assertEqual((report.verdict, report.exit_code), ("INCOMPLETE", 2))

    def test_skip_goes_on_and_is_reported_as_unverified(self):
        report = cv.run_once(chain(cv.SKIP, cv.PASS), {})
        self.assertEqual((report.verdict, report.unverified), ("PASS_UNVERIFIED", ["h0"]))
        self.assertEqual(report.exit_code, 2)

    def test_probe_exception_is_a_skip_not_a_pass(self):
        def boom(ctx):
            raise RuntimeError("db down")
        report = cv.run_once(cv.Chain("t", [cv.Hop("a", "a", "o", boom)]), {})
        self.assertEqual(report.results[0]["status"], cv.SKIP)
        self.assertIn("db down", report.results[0]["detail"])

    def test_probe_must_return_a_result(self):
        report = cv.run_once(cv.Chain("t", [cv.Hop("a", "a", "o", lambda ctx: True)]), {})
        self.assertEqual(report.verdict, "FAIL")

    def test_known_failure_gives_the_diagnosis(self):
        known = [cv.KnownFailure(r"no idle \w+ \w+ device", "device", "no free device", "register the devices again")]
        c = cv.Chain("t", [cv.Hop("a", "a", "o", lambda ctx: cv.fail("no available device: no idle KR shop device"))], known)
        d = cv.run_once(c, {}).diagnosis
        self.assertEqual((d["category"], d["fix"]), ("device", "register the devices again"))

    def test_unknown_failure_keeps_the_probe_hint(self):
        c = cv.Chain("t", [cv.Hop("a", "a", "o", lambda ctx: cv.fail("odd", hint="look at the log", category="environment"))])
        d = cv.run_once(c, {}).diagnosis
        self.assertEqual((d["category"], d["fix"], d["matched"]), ("environment", "look at the log", None))

    def test_secrets_never_reach_the_report(self):
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzdmMifQ.c2lnbmF0dXJl"
        c = cv.Chain("t", [cv.Hop("a", "a", "o", lambda ctx: cv.ok("got Bearer abcdefghijklmnop and %s" % jwt,
                                                              qa_token="secret-value", nested={"password": "p@ss-1234"},
                                                              line='"token": "abcdef123456"'))])
        text = str(cv.run_once(c, {}).to_dict())
        for secret in (jwt, "abcdefghijklmnop", "secret-value", "p@ss-1234", "abcdef123456"):
            self.assertNotIn(secret, text)

    def test_watch_runs_until_the_chain_is_complete(self):
        state = {"n": 0}

        def probe(ctx):
            state["n"] += 1
            return cv.ok("done") if state["n"] >= 3 else cv.wait("not yet")
        sleeps = []
        report = cv.run(cv.Chain("t", [cv.Hop("a", "a", "o", probe)]), {}, watch=True, timeout=100, interval=5,
                        sleep=sleeps.append, clock=lambda: 0)
        self.assertEqual((report.verdict, sleeps), ("PASS", [5, 5]))

    def test_watch_gives_up_at_the_timeout(self):
        clock = iter([0, 0, 50, 200, 200])
        report = cv.run(chain(cv.WAIT), {}, watch=True, timeout=100, sleep=lambda s: None, clock=lambda: next(clock))
        self.assertEqual(report.verdict, "INCOMPLETE")

    def test_markdown_card_and_console(self):
        known = [cv.KnownFailure("detail of FAIL", "case", "selector changed", "fix the page object")]
        report = cv.run_once(chain(cv.PASS, cv.FAIL, known=known), {"run_id": 9})
        card = report.to_markdown()
        self.assertIn("run 9: FAIL", card)
        self.assertIn("**Category:** case", card)
        out = io.StringIO()
        cv.print_report(report, out)
        self.assertIn("broken at h1 [case]", out.getvalue())


if __name__ == "__main__":
    unittest.main()


class UnlinkedEvidenceTest(unittest.TestCase):
    def test_evidence_not_tied_to_the_run_gets_no_known_failure_match(self):
        chain = cv.Chain("demo", [cv.Hop("a", "A", "team", lambda ctx: cv.fail("disk full", category="environment",
                                                                          unlinked=True))],
                         [cv.KnownFailure("disk full", "device", "the disk is full", "free space")])
        report = cv.run_once(chain, {})
        self.assertIsNone(report.diagnosis["matched"])
        self.assertFalse(report.diagnosis["linked"])
        self.assertEqual(report.diagnosis["category"], "environment")

    def test_an_unmatched_cause_is_redacted(self):
        chain = cv.Chain("demo", [cv.Hop("a", "A", "team", lambda ctx: cv.fail("token=abcdef123456 rejected"))], [])
        report = cv.run_once(chain, {})
        self.assertNotIn("abcdef123456", report.diagnosis["cause"])
