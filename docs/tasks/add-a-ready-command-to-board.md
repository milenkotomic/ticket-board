# Add a ready command to board.py that lists the tickets ready to start: ticket 1 of /Users/miletomic/Developer/skills/ship-task/docs/tickets/ship-task.tickets.json, use its summary and acceptance criteria as the spec

Test command: `python3 -m unittest discover -s tests -v`

## Approach

Add `cmd_ready(path)` to `skills/ticket-board/scripts/board.py`, wired as
`board.py ready <tickets.json>` next to `check`, `set` and `list`. It loads the
board with `checked()` (so a broken file is refused the same way as elsewhere),
treats a ticket as done when its `state` is `Done` (the value `sync` pulls from
GitHub and `board.py set ... done` writes), and prints every ticket that is not
done and whose `blocked_by` tickets are all done, in board order.

Each line is `#<number> <title>`. The number is the GitHub issue number when the
ticket has an `issue`, otherwise the ticket number `n`, decided per ticket so a
board is never printed with a made-up number. When nothing is ready it prints
one line (`nothing is ready to start`) and exits 0. The command only reads: it
never writes the board or calls GitHub.

Docs: add the command to the `board.py` module docstring, to `SKILL.md` (a line
in the status step of the follow-ups flow and where the script is introduced),
to `references/format.md` (what "ready" means in terms of `state` and
`blocked_by`) and to the README command list. Bump the plugin version in
`.claude-plugin/plugin.json` from 0.3.0 to 0.4.0 (new command, nothing removed).

## Tests first

All in a new `tests/test_ready.py` (stdlib `unittest`, runs `board.py` as a
subprocess on a temporary board, no network). The existing `tests/bench_sync.py`
does not match the discover pattern, so it stays out of the run.

- `test_lists_unblocked_and_not_done`: tickets 1 (Done), 2 (blocked by 1), 3
  (blocked by 2), 4 (no blockers, Todo): prints 2 and 4 only. Proves the
  not-done and blocked-by-all-done rule.
- `test_waits_for_every_blocker`: a ticket blocked by one Done and one Todo
  ticket is not listed. Proves "all", not "any".
- `test_done_tickets_not_listed`: a Done ticket with no blockers is absent.
- `test_published_board_shows_issue_numbers`: tickets with `issue` 11 and 12
  print `#11` and `#12`, not their `n`.
- `test_local_board_shows_ticket_numbers`: tickets without `issue` print `#n`.
- `test_nothing_ready_prints_one_line_and_exits_0`: every ticket done or
  blocked: exactly one output line, return code 0.
- `test_docs_and_version`: `ready` appears in `SKILL.md`, `references/format.md`
  and `README.md`, and `plugin.json` version is not 0.3.0. Proves the fourth
  criterion.

## Acceptance criteria

- [ ] `board.py ready <tickets.json>` prints the tickets that are not done and whose `blocked_by` tickets are all done; on a published board each line shows the GitHub issue number, on a local board the ticket number
- [ ] A board where nothing is ready prints one line saying so and exits 0
- [ ] The skill text, `references/format.md` and the README mention the command, and the plugin version is bumped

## Rulings

None.
