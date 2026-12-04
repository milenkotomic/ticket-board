import json
import os
import subprocess
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BOARD = os.path.join(ROOT, "skills", "ticket-board", "scripts", "board.py")


def ready(tickets):
    board = {"title": "t", "tickets": tickets}
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "x.tickets.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(board, f)
        return subprocess.run(["python3", BOARD, "ready", path], capture_output=True, text=True)


def tk(n, state=None, blocked_by=(), issue=None):
    t = {"n": n, "title": f"Ticket {n}", "blocked_by": list(blocked_by)}
    if state:
        t["state"] = state
    if issue:
        t["issue"] = issue
    return t


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


class ReadyTests(unittest.TestCase):
    def test_lists_unblocked_and_not_done(self):
        p = ready([tk(1, "Done"), tk(2, blocked_by=[1]), tk(3, blocked_by=[2]), tk(4, "In Progress")])
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = p.stdout.strip().splitlines()
        self.assertEqual(len(lines), 2, p.stdout)
        self.assertTrue(lines[0].startswith("#2 ") and "Ticket 2" in lines[0])
        self.assertTrue(lines[1].startswith("#4 "))

    def test_waits_for_every_blocker(self):
        p = ready([tk(1, "Done"), tk(2), tk(3, blocked_by=[1, 2])])
        self.assertNotIn("Ticket 3", p.stdout)

    def test_done_tickets_not_listed(self):
        p = ready([tk(1, "Done"), tk(2)])
        self.assertNotIn("Ticket 1", p.stdout)
        self.assertIn("Ticket 2", p.stdout)

    def test_published_board_shows_issue_numbers(self):
        p = ready([tk(1, issue=11), tk(2, issue=12)])
        self.assertIn("#11 ", p.stdout)
        self.assertIn("#12 ", p.stdout)
        self.assertNotIn("#1 ", p.stdout)

    def test_local_board_shows_ticket_numbers(self):
        p = ready([tk(1), tk(2)])
        self.assertIn("#1 ", p.stdout)
        self.assertIn("#2 ", p.stdout)

    def test_nothing_ready_prints_one_line_and_exits_0(self):
        p = ready([tk(1, "Done"), tk(2, "Done")])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(len(p.stdout.strip().splitlines()), 1)
        self.assertNotIn("Ticket", p.stdout)

    def test_unknown_blocker_is_refused(self):
        p = ready([tk(1, blocked_by=[9])])
        self.assertEqual(p.returncode, 1)

    def test_lowercase_done_is_not_done(self):
        p = ready([tk(1, "done"), tk(2, blocked_by=[1])])
        self.assertIn("Ticket 1", p.stdout)
        self.assertNotIn("Ticket 2", p.stdout)

    def test_board_file_is_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.tickets.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"title": "t", "tickets": [tk(1)]}, f)
            before = open(path, "rb").read()
            subprocess.run(["python3", BOARD, "ready", path], capture_output=True)
            self.assertEqual(open(path, "rb").read(), before)

    def test_docs_and_version(self):
        for f in ("skills/ticket-board/SKILL.md", "skills/ticket-board/references/format.md", "README.md"):
            self.assertIn("board.py ready", read(f), f)
        v = json.loads(read(".claude-plugin/plugin.json"))["version"]
        self.assertNotEqual(v, "0.3.0")


if __name__ == "__main__":
    unittest.main()
