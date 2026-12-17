# Threads

The cluster pages of the Atlas are made of **threads**. A thread starts from a contested claim and shows every move in the debate indented under the move it answers, like replies in a discussion. Each thread is one file in `content/threads/`.

The rows (`content/rows/`) stay the scholarly records: summary, sources, responses, verification. A move points at a row rather than copying it, so the same argument can appear in several threads with one record behind it.

## A thread file

```yaml
id: chinese-room-and-the-replies      # permanent: must match the file name
title: The Chinese Room and the replies
clusters: ['2']                        # the first is its home cluster; list more to show it in other clusters too
order: 1                               # its position within each cluster
claim: Running the right program is enough for understanding (what Searle calls strong AI).
moves:
- id: chinese-room-argument
  answers: claim
  side: against
  type: Counterexample
  row: '2.01'
  gist: Searle follows the program for Chinese by hand. Fluent answers come out; he understands none of it.
- id: systems-reply
  answers: chinese-room-argument
  side: for
  type: Redescription
  row: '2.02'
  gist: Searle in the room is one part of a system. The whole system understands.
stands: There is no agreed verdict on which reply works. ...
next:                                  # where the argument goes next (shown under the thread)
- row: '5.03'
  why: an earlier, parallel move against functionalism
```

## The fields of a move

| Field | Required | What it holds |
| --- | --- | --- |
| `id` | yes | A short name, unique in the thread: lower-case letters, digits and single hyphens. Permanent once published, because links use it. |
| `answers` | yes | The `id` of the move it replies to, or `claim`. |
| `side` | yes | `for`, `against` or `reframe`, relative to the **thread's claim** (not the cluster's question). The Atlas works out whether a move is a reply or a development of the same side from its parent. |
| `type` | yes | A short label for the kind of move: Counterexample, Rejoinder, Redescription, Evidence… |
| `row` or `label` | one of them | `row`: the argument's row ID. `label`: a name, for a move with no row of its own (for example "Searle’s rejoinder"); give it a source. |
| `gist` | recommended | One or two sentences: what the move says at this point in the thread. |
| `explain` | optional | A sentence on what the move does here, shown under "Explain this move". |
| `sources` | optional | Sources at this step, each with a `row` or a `cite`, and a `role` saying what it contributes. |
| `next` | optional | Where this line of argument continues: a `row`, or a `thread` (and optionally a `move`), with an optional `why`. Shown as arrows on the move. |
| `see` | optional | Related places worth reading, in the same form as `next`. Shown under "Explain this move". |

### Several sources at one step

```yaml
  sources:
  - row: '2.02'
    role: States the reply
  - cite: Searle (1980), pp. 419–420. https://doi.org/10.1017/S0140525X00005756
    role: Searle’s report of the reply, and his answer
  - row: '5.01'
    role: The functionalist view the reply relies on
```

Use `row` when the source already has a row, so its summary and verification are shared. Use `cite` for anything else.

## Links between threads

- **Same argument, several threads.** Use the same `row` in each. The Atlas lists the others under "Also appears in", in both places, automatically.
- **A branch continues elsewhere.** Add `next` to the move, pointing at a row or at `thread` + `move`. A row link opens the first thread where that row is a move, preferring the row's own cluster.
- **One thread in several clusters.** List them under `clusters`. The thread is edited in one place and shown in each.
- Links never copy one thread into another, so threads cannot loop into each other and each branch is edited in one place.

## What the build checks

Every change is built and checked. The build stops, naming the file and move, if:

- a thread's `id` doesn't match its file name, or an `id` uses other characters;
- two moves in a thread share an `id`;
- `answers` names no move, or a chain of answers never reaches the claim;
- `side` is not `for`, `against` or `reframe`, or `type` is missing;
- a move has both or neither of `row` and `label`;
- a row, thread or move named anywhere doesn't exist;
- a row is not a move in any thread of its own cluster.

## Adding a thread or a move

1. Copy an existing thread file, rename it (the new name is the `id`), and edit it. Or add a move to an existing thread: give it an `id`, say what it `answers`, and place it after the move it answers.
2. Open a pull request. The build runs on it and reports any problem.
3. Add a line to `content/changelog.yaml`.

Thread and move IDs are permanent once published, since links point at them. To retire a move, keep its `id` out of new links rather than reusing it for something else.
