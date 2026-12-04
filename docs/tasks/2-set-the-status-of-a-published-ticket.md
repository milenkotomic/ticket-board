# Set the status of a published ticket on its GitHub Project

Test command: `python3 -m unittest discover -s tests`

## Approach

Ticket 2 of `docs/tickets/ship-task.tickets.json` in the ship-task repository
(its spec lives there; this code lives here). It is not stacked on the ship-task
pull requests #6 and #7: it is a different repository, so it branches from this
repository's main.

`cmd_set` in `skills/ticket-board/scripts/board.py` refuses a ticket with an
`issue`. For one, it now:

1. reads the repository, the Project and the ticket's issue with
   `read_remote` (one request) and calls `require_write`, so without push
   rights it dies with the existing message and has changed nothing;
2. finds the ticket's item on the board's Project (`item_in`) and the Status
   option whose name is Todo / In Progress / Done (case-insensitive, `To Do`
   accepted for Todo); a missing Project, item, field or option is refused
   with what is missing, changing nothing;
3. sets the Status with one `updateProjectV2ItemFieldValue` through `batched`,
   and only after GitHub accepted it writes `state` to the board file.

A ticket with no issue behaves as today (writes `state` locally, no GitHub
call). `doing` is the case the ship-task skill needs; `todo` and `done` work
the same way (Done still normally comes from the pull request closing the
issue, and the next sync pulls it).

Docs: the `board.py` docstring, `SKILL.md`, `references/format.md` (the `state`
row said "refuses a ticket that has an issue") and the README. Plugin version
0.4.0 to 0.5.0.

## Tests first

`tests/test_set_published.py`, stdlib `unittest`, with a fake `gh` script put
first on `PATH` that answers `gh api graphql` from a JSON file and records each
mutation:

- `doing` on a published ticket sends one `updateProjectV2ItemFieldValue` with
  the In Progress option id for that ticket's item, and the board file's
  `state` becomes `In Progress`;
- the same command on an unpublished ticket makes no `gh` call and writes
  `state` as before;
- with `viewerPermission` READ it exits non-zero, says why, sends no mutation
  and leaves the board file unchanged;
- a Project with no matching item or no `In Progress` option is refused, with
  no mutation and the file unchanged;
- `SKILL.md`, `references/format.md` and the README no longer say the command
  refuses a ticket with an issue, and the plugin version is not 0.4.0.

## Acceptance criteria

- [ ] `board.py set N doing` on a ticket with an issue sets the Status field of its Project item to In Progress
- [ ] The same command on an unpublished ticket behaves as it does today; without push rights on the repository it refuses and says why, changing nothing
- [ ] The skill text and `references/format.md` describe the new behaviour, and the plugin version is bumped

## Rulings

- Not stacked: ticket 2's code is in the `ticket-board` repository, so this
  pull request's base is that repository's main, not PR #7. Recommended:
  merge it independently.
- The plan phase was not stopped for a read: this run was asked to implement
  tickets 6, 9 and 2 in one go.
- Four criteria folded to three (no-push-rights joined the unpublished one).
- `todo` and `done` also work on a published ticket. Recommended: keep, they
  cost nothing and `sync` pulls the same values.
