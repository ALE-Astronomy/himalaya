# The Himalaya format, version 1

A **Himalaya seed** is the seed of a hill-climbing RSI problem: a problem that a program can keep getting better at,
written down before any task exists. Whatever produced the idea (a census of public competitions, an improvised problem,
a paper, a research topic, a person's note), it lands in the same folder, and one builder can turn any seed into a task.

The format is only for such seeds. It has one aim and one design choice.

- **Aim: open-ended or large-margin optimizable problems.** A seed says what a program must do, defines how a result is
  verified, defines how the reward is designed, and argues why there is a hill to climb. A problem with a single right
  answer and nothing to climb is not a seed.
- **Design choice: maximal flexibility.** Seven keys are required. Everything else is optional, and any key or block
  the format does not know is allowed anywhere. The format records what a seed says; it does not judge whether the seed
  is good. Quality rules belong to the people and pipelines that use seeds, not to the format.

What the format leaves out, on purpose:

- **A starting point.** The climbers are AI; finding a first method is trivial. (A reward design may still name what
  scores 0. That is part of the reward, not a starting method.)
- **Unseen cases, and whether the verifier is shared with the solver.** Those are decided when a task is built from the
  seed. Many tasks have no separate hidden cases at all: solver and grader run the same verifier.
- **Anything a climb produces.** Measured levels and winning methods belong to the task, not to its seed.

## Where it sits

```
mechanisms (census, improvised, papers, topics, notes)  ->  Himalaya seed  ->  builder  ->  task  ->  climb
```

Each mechanism has an adapter that writes seeds. The builder reads only seeds.

## The folder

```
<id>/
  himalaya.json   required   the seed
  HIMALAYA.md     generated  the same content as text, for whoever builds the task (never edited by hand)
  files/          optional   anything the seed brings: notes, sample data, scripts, logs
```

The folder's name is the seed's `id`. A **set** is any folder that holds seed folders; sets can nest.

## himalaya.json

One JSON object.

| Key or block | Required inside it | What it answers |
|---|---|---|
| `himalaya` | (itself) | the format version, `"1"` |
| `id` | (itself) | lower-case letters, digits, `.`, `-`, `_`; 2 to 80 characters; equals the folder name |
| `name` | (itself) | the problem's name |
| `problem` | `task` | What must a program do? |
| `verify` | `design` | How is a result verified? |
| `reward` | `design` | How does a verified result become a reward? |
| `room` | `why` | Why is there a hill to climb? |
| `data` | nothing (optional block) | What data does it run on, if any? |
| `origin` | nothing (optional block) | What produced this seed? |
| `private` | nothing (optional block) | Whatever the builder needs and nobody outside may see |

The verifier and the reward are the heart of a seed, and both are **designs**, not descriptions: written so that
someone could implement them.

- `verify.design` says what the verifier receives from the program, what truth it checks against and where that truth
  comes from, what it computes, and whether two verifications of the same result agree.
- `reward.design` says how the verifier's result becomes a number: the measure, its direction, and what scores 0 and
  what scores 1 when the reward has such anchors.

Optional top-level keys: `field`, `kind`, `years`, `labels` (a list).

### Known optional keys

Known keys are type-checked when present. Suggested values are only suggestions: another value gives a warning.

| Block | Key | Type | Meaning |
|---|---|---|---|
| `problem` | `task` | text | one sentence: what the program is given and what it returns |
| | `description` | text | the problem in full |
| | `protocol` | text | how the program is run and asked (one shot, a persistent process, rounds) |
| | `inputs`, `outputs` | text | forms of what goes in and comes out |
| | `deliverable` | text | what is submitted (a script, a program, a file) |
| | `compute` | text | what it needs to run |
| `verify` | `design` | text | the verifier, as above |
| | `truth` | text | where the truth comes from (an exact check, a simulator, later observations, held-out answers, the objective itself) |
| | `repeatable` | text | whether two verifications of one result agree, and how closely |
| | `cost` | text | time and compute of one verification |
| | `case_unit` | text | what one verified case is |
| | `n_cases` | integer or text | how many cases one verification covers |
| `reward` | `design` | text | the reward, as above |
| | `metric` | text | the measure's name |
| | `objective` | text | what is maximised or minimised |
| | `kind` | text | forecast, optimization, reconstruction, compression, control-sim, labels, solve-count, time, other |
| | `bound` | text | bounded, none, unclear, uncomputable |
| | `ceiling` | text | the best possible value, if known |
| | `direction` | text | higher, lower |
| | `components` | text or list | parts of the reward kept apart |
| `room` | `why` | text | the argument for a hill: why a plain method is far from the best one, or why there is no top |
| | `margin` | text | open, large, moderate, small, none, unknown |
| | `best_known` | text | the best published or known result |
| | `ladder` | list | known results, in order |
| | `noise` | text | how much a result moves between repeats or samples |
| | `measured` | true or false | whether the numbers in this block were measured (false: estimates) |
| `data` | `description` | text | what the data is |
| | `access` | text | open, own, login, rules, request, none, unknown |
| | `licence`, `size` | text | |
| | `gb` | number | gigabytes |
| | `urls` | list | public links |
| `origin` | `mechanism` | text | census, improvised, paper, topic, note, ... |
| | `set` | text | the batch it was made in |
| | `made_by`, `made_at` | text | |
| | `parents` | list | ids of seeds it was derived from |
| | `catalogue_id` | text | its id in an external index, if it has one |

### Free keys and blocks

Any other key may be added to any block, and any other block at the top level. The checker type-checks nothing in
them, and `HIMALAYA.md` shows them: a free key at the end of its block, a free block after the known ones. This is how a
mechanism keeps what it knows beyond the format, for example a suggested split into practice and later cases. A key that
proves useful across mechanisms can become a known key in a later version.

### Open and private

`private` and `origin` never leave: not into a task, not into anything that is delivered or shown. Everything else in a
seed is **open**: a builder may copy from it into a task (what a task shows its solver is the builder's decision).

What must stay inside differs by project (a data vendor's name, an account, a customer). A project lists it as regular
expressions, one per line, in a file named `.himalaya-inside` in any folder above its seeds. The checker refuses a seed
with a match anywhere outside `private` and `origin`. Absolute home paths (`/Users/<name>`, `/home/<name>`) are always
refused there.

## HIMALAYA.md

Generated from `himalaya.json` by `himalaya.py render`, in a fixed order: the problem, the verifier, the reward, the
hill, data, free blocks, then the private and origin blocks under headings that say they are private. It opens with a
reminder that a seed is a proposal: numbers are estimates unless `room.measured` is true, and the builder may change the
verifier's details and the reward scale where the data or the scoring does not work as written. The checker fails a
folder whose `HIMALAYA.md` differs from what its `himalaya.json` renders to.

## What the checker enforces

`himalaya.py check` gives errors (the folder is not a valid seed) and warnings (worth a look).

- Errors: `himalaya.json` missing or not an object; a required key missing or empty; a known key of the wrong type; a
  bad `id` or one that differs from the folder name; a wrong version; something that must stay inside found outside
  `private` and `origin`; `HIMALAYA.md` out of date.
- Warnings: a value outside the suggested list; `HIMALAYA.md` missing.

It does not check that the problem is good, that the hill is real, that the verifier is sound, or that the data exists.
Those are judgements, and they differ by domain.

## Versions

`"himalaya": "1"`. Adding an optional known key or a suggested value does not change the version. Changing what is
required, or the meaning of a required key, does.

## Writing an adapter

An adapter maps one mechanism's records to seeds. Use the module:

```python
from himalaya import VERSION, clean, put, problems
doc = clean({"himalaya": VERSION, "id": sid, "name": ..., "problem": {"task": ...}, "verify": {"design": ...},
             "reward": {"design": ...}, "room": {"why": ...}, "data": {...}, "private": {...},
             "origin": {"mechanism": "...", "set": "..."}})
put(folder, doc)                  # writes himalaya.json and HIMALAYA.md
errors, warnings = problems(folder)
```

`clean` drops empty values, so a seed holds only what is known. Put anything that names a vendor, an account, a customer
or a path into `private`.
