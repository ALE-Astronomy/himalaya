# The Himalaya stages, version 1

Himalaya defines three stages of a hill-climbing RSI problem and what each one leaves behind. It does not run them:
whoever builds a task chooses the authors, the models, the machines, the grading and the number of attempts. Like the
seed format, a definition records what a stage left and does not judge it.

```
scout  ──▶  seed  ──▶  base camp  ──climb──▶  camp 1  ──climb──▶  camp 2  ──▶ ...
            (FORMAT.md)   (a task + N solutions)   (each climb leaves the next camp)
```

## scout

Scouting finds hill-climbing problems and writes each one down as a **seed**. The seed is defined by `FORMAT.md`: what a
program must do, how a result is verified, how the reward is designed, and why there is a hill. Any mechanism can scout:
a census of public competitions, competitions improvised on a topic, a paper, a note.

## base camp

The first camp is called **base camp**: it is the authoring step. An author turns one seed into a Harbor task and
makes **N solutions** to it, each to the best of its effort. Base camp is that task and those N solutions.

The definition stops there. Whether and how the solutions are graded, what N is, which author and model write them,
and on which machine are decisions of whoever builds base camp.

## climb

A **climb** starts from a camp with **supplies** and leaves the next camp: climb 1 leaves camp 1, climb 2 leaves camp 2. Supplies are whatever the climber is given. That might be the
camps below with their rewards, some of them, notes, or nothing.

- **alpine**: a climb with no supplies.
- **expedition**: a climb with supplies.
  Expedition styles differ only in their supplies.

The climber, its settings and how many climbs there are belong to whoever runs the climbs.

## The ascent folder

One seed's camps live together in one folder, an **ascent** (any name):

```
<ascent>/
  base-camp/
    camp.json          the base camp record
    task/              the Harbor task (task.toml, instruction.md, environment/, tests/, solution/, ...)
    solutions/<name>/  each solution, a complete submission of whatever the task asks for
  camp-1/
    camp.json          the record of climb 1
    submission/        what climb 1 left
    supplies/          optional: a copy of exactly what the climb agent was given
  camp-2/ ...
```

Paths inside a `camp.json` are relative to its camp folder. The layout above is the default; `task`, the solutions'
`path` and `submission` may point elsewhere inside the camp folder.

### base-camp/camp.json

| Key | Required | Type | Meaning |
|---|---|---|---|
| `himalaya_camp` | yes | `"1"` | the version of this definition |
| `kind` | yes | `"base"` | |
| `seed` | yes | object | `id` (the seed's id) and optionally `path` (where the seed folder is, relative to the ascent; an absolute home path goes into `private`) |
| `task` | yes | text | the Harbor task folder; it holds at least `task.toml` and `instruction.md` |
| `solutions` | yes | list | N ≥ 1 entries `{"name", "path"}`, each a non-empty folder; optional `note` |
| `author`, `made_at`, `notes` | no | text | who made it and when; anything worth knowing |
| `private` | no | object | never leaves (as in a seed) |

### camp-k/camp.json

| Key | Required | Type | Meaning |
|---|---|---|---|
| `himalaya_camp` | yes | `"1"` | |
| `kind` | yes | `"climb"` | |
| `from` | yes | text | the camp the climb started from: `base-camp`, or `camp-<j>` with j < k |
| `supplies` | yes | text or list | what the climb agent was given, described; `"none"` for an alpine climb |
| `submission` | yes | text | the folder of what the climb left; not empty |
| `climber`, `reward`, `made_at`, `notes` | no | text, number | who climbed, the reward if one was measured, when, anything worth knowing |
| `private` | no | object | never leaves |

Any other key is allowed anywhere: an implementation keeps what it knows there. For example, a builder that grades
base camp's solutions puts a `reward` on each solution. Camps are numbered 1, 2, ... without gaps.

## Open and private

As for a seed: `private` never leaves an ascent. The patterns of a `.himalaya-inside` file in any folder above an ascent
are refused anywhere else in its `camp.json` files.

## What the checker enforces

`camps.py check` (also `bin/himalaya camps check`) gives errors and warnings.

- **Errors:**
  - a missing or malformed `camp.json`;
  - a missing required key, or a known key of the wrong type;
  - a task folder without `task.toml` or `instruction.md`;
  - a solution or submission folder that is missing or empty;
  - camps not numbered 1..k;
  - a `from` that is not an earlier camp;
  - a private pattern outside `private`.
- **Warnings:**
  - no camp yet, only base camp;
  - two solutions with one name;
  - a `supplies/` folder for a climb whose supplies are `"none"`.

It does not grade anything, run anything, or judge whether a camp is good.

## Versions

`"himalaya_camp": "1"`. Adding an optional key does not change the version. Changing what is required does.
