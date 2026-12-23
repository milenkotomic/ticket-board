# ticket-board

A Claude Code skill that turns a spec or a plan into tickets you can review,
then publishes them as GitHub issues on a GitHub Project and keeps them in sync
when you rewrite them.

- **Draft**: slices the spec into vertical tickets with explicit "blocked by"
  order, expand and contract steps for wide changes, and checkable acceptance
  criteria (optionally Gherkin).
- **Review**: renders a styled HTML board with filters. Mark each ticket "looks
  good" or "needs change", add a note, and copy the whole review back into chat.
- **Sync**: one `tickets.json` owns titles, bodies, phase and area; GitHub owns
  status. `board.py sync` reads GitHub in one request, diffs locally, and writes
  only the tickets that changed in one batched request. Edits made directly on
  GitHub are reported, never overwritten.
- **Follow-ups**: findings that surface during other work (a debugging
  report, a review) go on a local `docs/tickets/follow-ups.tickets.json`
  instead of a memory or a handoff note. You pick which ones are kept, each
  gets an origin line and checkable criteria, and `board.py set` tracks
  their status without GitHub. Publish the board only if you want to.
- **Reads design docs**: when the spec comes from the
  [design-doc](https://github.com/milenkotomic/design-doc) plugin, `Decided`
  lines are sliced as usual, `Assumed` lines carry the assumption on the
  ticket, and `Open` lines become a spike that blocks the tickets depending
  on the answer. With
  [review-map](https://github.com/milenkotomic/review-map) installed, a change
  can be checked against a published ticket with `/review-map --spec <issue>`.

## Install

```
claude plugin marketplace add milenkotomic/claude-plugins
claude plugin install ticket-board@milenkotomic
```

Requires Python 3 and the GitHub CLI logged in with the `project` scope
(`gh auth refresh -s project`). Drafting and the review page work without `gh`.

## Use

In Claude Code: "make tickets from docs/specs/notes.md", review the page, paste
the review, then "publish the tickets to owner/repo". Later: "ticket 4 also
needs X, update GitHub".

The script works on its own too:

```
python3 skills/ticket-board/scripts/board.py check  notes.tickets.json
python3 skills/ticket-board/scripts/board.py render notes.tickets.json
python3 skills/ticket-board/scripts/board.py plan   notes.tickets.json
python3 skills/ticket-board/scripts/board.py sync   notes.tickets.json --yes-create-project
python3 skills/ticket-board/scripts/board.py diff   notes.tickets.json 4
python3 skills/ticket-board/scripts/board.py set    docs/tickets/follow-ups.tickets.json 2 done   # a published ticket: its Project Status
python3 skills/ticket-board/scripts/board.py ready  docs/tickets/follow-ups.tickets.json
python3 skills/ticket-board/scripts/board.py list
```

File format and field ownership: [`references/format.md`](skills/ticket-board/references/format.md).
Slicing rules: [`references/slicing.md`](skills/ticket-board/references/slicing.md).

## Test

`tests/bench_sync.py owner/scratch-repo` publishes a 30-ticket board to a
scratch repo, rewrites 3 tickets, and checks that the update touches exactly
those 3 in under 30 seconds and that a hand edit on GitHub is detected. It
closes the issues and deletes the Project afterwards.

## Evals

`evals/` holds the cases for `claude plugin eval`: one folder per case with the
prompt, a `setup.sh` where the case needs files, and one grader per assertion.

```
claude plugin eval . --scaffold --allow-tools Bash Write Edit
```

`--scaffold` runs each case's `setup.sh`, which prepares the run's working
directory. Add `--runs 1 --ablation none` for a quick pass (the default is three
runs per case plus a run without the plugin).

`evals-live/update-after-rewrite` needs a scratch GitHub repo and a board
published to it with `tests/bench_sync.py --keep`, so it is run by hand.

## License

MIT
