"""The help text of climb."""
USAGE = """climb: one ledger for a loop that improves a score. The script decides what counts as better, not the agent.

climb start NAME --eval CMD --target X --confirm CMD|none [--lock PATH]... [--min] [--flat 5]
climb try NAME "the one thing that changed"
climb confirm NAME          score the best version on the held-out set, shown only as an average
climb learn NAME "lesson"   keep a cause or a trap. Every later try, status and session shows it again
climb pause NAME "why"      the loop waits for the user or was stopped by the user. The next try ends the pause
climb relock NAME "why" [--eval CMD] [--confirm CMD|none] [--lock PATH]...
                            accept changed data or a changed evaluator, add locks, and measure a new baseline
climb status NAME           exit 0 done, 1 go on, 3 flat. Also shows what failed and what was learned
climb log NAME              every row of the ledger
climb hold SESSION          for the Stop hook: the climbs that this session must go on with
climb brief                 a short status of the unfinished climbs of the last 14 days in this project

CMD runs from the root of the git repository and prints one JSON object as its last line: {"group/item": score, ...}.
A group is the unit that new data comes in: a document, book, customer, domain or seed.
With "group/class/item", every try also names the classes that got worse.
Each version is saved under refs/climb/NAME. No command changes a file of yours, the branch or the index. Ignored files and the content of submodules are not saved.
"""
