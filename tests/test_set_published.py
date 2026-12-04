import json
import os
import re
import stat
import subprocess
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BOARD = os.path.join(ROOT, "skills", "ticket-board", "scripts", "board.py")

FAKE_GH = '''#!/usr/bin/env python3
import json, os, re, sys
payload = json.loads(sys.stdin.read() or "{}")
query = payload.get("query", "")
state = json.load(open(os.environ["FAKE_GH_STATE"]))
if query.lstrip().startswith("mutation"):
    with open(os.environ["FAKE_GH_LOG"], "a") as f:
        f.write(json.dumps(query) + "\\n")
    aliases = re.findall(r"^\\s*(\\w+): ", query, re.M)
    print(json.dumps({"data": {a: {"clientMutationId": None} for a in aliases}}))
else:
    with open(os.environ["FAKE_GH_LOG"], "a") as f:
        f.write("QUERY\\n")
    print(json.dumps({"data": state}))
'''


def remote(permission="WRITE", item=True, options=("Todo", "In Progress", "Done")):
    issue = {"id": "I11", "number": 11, "state": "OPEN", "title": "Ticket 1", "body": "", "url": "u",
             "parent": None, "blockedBy": {"nodes": []},
             "projectItems": {"nodes": [{"id": "ITEM11", "project": {"id": "P1"},
                                         "status": {"name": "Todo"}, "phase": None, "area": None}] if item else []}}
    project = {"id": "P1", "number": 1, "url": "u", "title": "p", "fields": {"nodes": [
        {"id": "F_STATUS", "name": "Status", "options": [{"id": "OPT_" + o.replace(" ", "_"), "name": o} for o in options]},
    ]}}
    return {"repo": {"id": "R", "nameWithOwner": "o/r", "viewerPermission": permission, "owner": {"id": "O", "login": "o"},
                     "i11": issue}, "project": project}


class SetPublished(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = self.tmp.name
        bindir = os.path.join(d, "bin")
        os.mkdir(bindir)
        gh = os.path.join(bindir, "gh")
        with open(gh, "w") as f:
            f.write(FAKE_GH)
        os.chmod(gh, os.stat(gh).st_mode | stat.S_IEXEC)
        self.env = dict(os.environ, PATH=bindir + os.pathsep + os.environ["PATH"],
                        FAKE_GH_STATE=os.path.join(d, "state.json"), FAKE_GH_LOG=os.path.join(d, "log"))
        self.board = os.path.join(d, "x.tickets.json")
        self.write_board()
        self.remote(remote())

    def write_board(self):
        board = {"title": "t", "github": {"repo": "o/r", "project": {"id": "P1", "number": 1, "url": "https://github.com/users/o/projects/1"}},
                 "tickets": [{"n": 1, "title": "Ticket 1", "issue": 11, "blocked_by": []},
                             {"n": 2, "title": "Ticket 2", "blocked_by": []}]}
        with open(self.board, "w") as f:
            json.dump(board, f)

    def remote(self, state):
        with open(self.env["FAKE_GH_STATE"], "w") as f:
            json.dump(state, f)

    def set(self, n, state):
        return subprocess.run(["python3", BOARD, "set", self.board, str(n), state], capture_output=True, text=True, env=self.env)

    def mutations(self):
        if not os.path.exists(self.env["FAKE_GH_LOG"]):
            return []
        return [json.loads(l) for l in open(self.env["FAKE_GH_LOG"]) if l.strip() != "QUERY"]

    def calls(self):
        return os.path.exists(self.env["FAKE_GH_LOG"])

    def ticket(self, n):
        return next(t for t in json.load(open(self.board))["tickets"] if t["n"] == n)

    def test_doing_sets_in_progress_on_the_project_item(self):
        p = self.set(1, "doing")
        self.assertEqual(p.returncode, 0, p.stderr)
        sent = self.mutations()
        self.assertEqual(len(sent), 1)
        self.assertEqual(len(re.findall("updateProjectV2ItemFieldValue", sent[0])), 1)
        for part in ('projectId: "P1"', 'itemId: "ITEM11"', 'fieldId: "F_STATUS"', 'singleSelectOptionId: "OPT_In_Progress"'):
            self.assertIn(part, sent[0])
        self.assertEqual(self.ticket(1)["state"], "In Progress")

    def test_an_unpublished_ticket_makes_no_github_call(self):
        p = self.set(2, "doing")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertFalse(self.calls())
        self.assertEqual(self.ticket(2)["state"], "In Progress")

    def test_without_push_rights_it_refuses_and_changes_nothing(self):
        self.remote(remote(permission="READ"))
        before = open(self.board).read()
        p = self.set(1, "doing")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("READ access", p.stderr)
        self.assertEqual(self.mutations(), [])
        self.assertEqual(open(self.board).read(), before)

    def test_a_missing_item_or_option_is_refused_and_changes_nothing(self):
        for state, word in ((remote(item=False), "item"), (remote(options=("Todo", "Done")), "In Progress")):
            self.remote(state)
            before = open(self.board).read()
            p = self.set(1, "doing")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(word, p.stderr)
            self.assertEqual(self.mutations(), [])
            self.assertEqual(open(self.board).read(), before)


class Docs(unittest.TestCase):
    def read(self, path):
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return f.read()

    def test_the_text_describes_the_new_behaviour(self):
        for path in ("skills/ticket-board/references/format.md", "skills/ticket-board/SKILL.md"):
            text = self.read(path)
            self.assertNotIn("refuses a ticket that has an issue", text, path)
        self.assertIn("In Progress on its Project item", self.read("skills/ticket-board/references/format.md"))
        self.assertIn("published ticket", self.read("skills/ticket-board/SKILL.md"))

    def test_the_version_is_bumped(self):
        self.assertNotEqual(json.loads(self.read(".claude-plugin/plugin.json"))["version"], "0.4.0")


if __name__ == "__main__":
    unittest.main()
