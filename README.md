<p align="center">
  <img src="assets/banner.svg" alt="Himalaya: environments for recursive self-improvement" width="100%">
</p>

<p align="center">
  <b>A small open format and two zero-dependency checkers for building RSI (recursive self-improvement) RL environments from hill-climbing problems.</b>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-6f63d9?style=flat-square"></a>
  <img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-3d406b?style=flat-square&logo=python&logoColor=white">
  <img alt="Dependencies: none" src="https://img.shields.io/badge/dependencies-none-2f8f6b?style=flat-square">
  <img alt="Format version 1" src="https://img.shields.io/badge/format-v1-c9707a?style=flat-square">
  <img alt="Tasks: Harbor" src="https://img.shields.io/badge/tasks-Harbor-f3b27a?style=flat-square">
</p>

<p align="center">
  <a href="#why">Why</a> ·
  <a href="#the-route">The route</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#seeds">Seeds</a> ·
  <a href="#camps">Camps</a> ·
  <a href="#as-an-rl-environment">As an RL environment</a> ·
  <a href="FORMAT.md">Spec</a> ·
  <a href="#community">Community</a>
</p>

---

## Why

Some problems never run out of room. Pack circles tighter, forecast load better, image the sky with less error: a
program can always score a little higher, and the best attempt so far is the natural place to start the next one.

That is the shape of **recursive self-improvement**: an agent improves on its own best work, again and again, and a
verifier says honestly whether it got better. Himalaya gives those problems one shared shape, so they can be collected,
built into tasks, climbed and compared without every team inventing its own folder layout.

> **Himalaya defines and checks. It runs nothing.**
> Who authors a task, which model climbs, on which machine and how many times is your call. Himalaya only says what
> each stage must leave behind, and checks that it did.

## The route

<p align="center">
  <img src="assets/stages.svg" alt="scout writes a seed; base camp builds a Harbor task and N solutions; each climb starts from a camp and leaves the next camp" width="100%">
</p>

| Stage | What happens | What it leaves | Checked by |
|---|---|---|---|
| 🧭 **scout** | find a problem where a program can keep getting better; write it down | a **seed**: `himalaya.json` (+ a generated `HIMALAYA.md`) | `himalaya.py` |
| ⛺ **base camp** | an author turns the seed into a runnable [Harbor](https://github.com/harbor-framework/harbor) task and makes N solutions | `base-camp/` with the task, the solutions and `camp.json` | `camps.py` |
| 🧗 **climb** | start from a camp with **supplies**, push the score higher | the next camp: `camp-k/` with a submission and `camp.json` | `camps.py` |

Two styles of climb, named the mountaineer's way:

- **alpine**: no supplies. Just the task; go.
- **expedition**: some or all of what lies below (earlier camps, their rewards, notes) comes along.

## Quick start

No install, no dependencies: clone and run with any Python 3.

```bash
git clone https://github.com/ALE-Astronomy/himalaya && cd himalaya

bin/himalaya stages                                   # the three stages on one screen
bin/himalaya seeds check examples                     # validate the example seeds  (exit 0 = valid)
bin/himalaya camps show examples/ascents/circle-packing   # base camp and camp 1 of a worked ascent
```

Write your own seed:

```bash
mkdir my-problem && python3 himalaya.py template > my-problem/himalaya.json   # every key, empty
$EDITOR my-problem/himalaya.json                          # fill the seven required keys
python3 himalaya.py check my-problem                      # validate
python3 himalaya.py render my-problem                     # write HIMALAYA.md for whoever builds the task
```

Record a climb:

```bash
python3 camps.py new-climb my-ascent --from camp-1 --supplies "camp 1 and its reward"
python3 camps.py check my-ascent
```

## Seeds

A seed is the problem, written down before any task exists. Wherever the idea came from (a past competition, a paper,
a research note), it lands in the same layout, and one builder can turn any seed into a task.

**Seven keys are required. Everything else is optional and free:** any key or block the format does not know is
allowed anywhere.

```jsonc
{
  "himalaya": "1",
  "id": "circle-packing",
  "name": "Packing unequal circles in a square",
  "problem": { "task":   "Given circle radii, place them without overlap in the smallest square." },
  "verify":  { "design": "Check no overlaps (tolerance 1e-9); measure the enclosing square. Exact, repeatable." },
  "reward":  { "design": "Square side / area lower bound; lower is better. Invalid results get no reward." },
  "room":    { "why":    "No efficient exact method is known; published packings keep improving." }
}
```

| Block | Answers |
|---|---|
| `problem` | what must a program do? |
| `verify` | how is a result checked, and where does the truth come from? |
| `reward` | how does a checked result become a number? |
| `room` | why is there a hill to climb at all? |
| `private`, `origin` | notes that must never leave: the checker refuses home paths and your own forbidden patterns everywhere else |

```
<id>/
  himalaya.json   the seed
  HIMALAYA.md     generated, human-readable text of the same
  files/          optional attachments
```

Full specification: **[FORMAT.md](FORMAT.md)**.

## Camps

One seed's camps live together in an **ascent** folder. Each camp records where it came from, what it was given and
what it scored, in a small `camp.json`.

```
<ascent>/
  base-camp/   camp.json · task/ (the Harbor task) · solutions/<name>/
  camp-1/      camp.json · submission/ · supplies/ (optional)
  camp-2/      ...
```

```json
{
  "himalaya_camp": "1",
  "kind": "climb",
  "from": "base-camp",
  "supplies": "both base-camp solutions and their rewards",
  "submission": "submission",
  "reward": 0.912
}
```

`camps.py check` makes sure camps are numbered without gaps, every climb starts from an earlier camp, and every task,
solution and submission it names really exists. Full definitions: **[STAGES.md](STAGES.md)**.

## As an RL environment

| RL environment | Himalaya |
|---|---|
| task / environment | the Harbor task built at base camp |
| reward function | the seed's `verify` + `reward`, implemented in the task's verifier |
| initial state | a camp: base camp, or any camp above it |
| episode | one climb |
| next state | the camp that climb leaves |
| curriculum / context | the supplies: what of the camps below the climber is given |

Because every climb leaves a camp that the next climb can start from, an ascent is a trajectory of self-improvement
that can be replayed, compared across climbers, or used as training data.

## What's inside

```
himalaya.py     the seed format's checker and renderer (standard library only)
camps.py        the camp records' checker (standard library only)
bin/himalaya    one entry point: stages · seeds · camps
FORMAT.md       the seed format, version 1
STAGES.md       the stages and camp records, version 1
examples/       two seeds and a worked ascent (circle packing: base camp + camp 1)
tests/          python3 -m unittest discover tests
```

## Design choices

- **Small on purpose.** A format that records, not judges. Quality rules belong to the people and pipelines that use
  seeds.
- **No starting point in the seed.** The climbers are AI; finding a first method is the easy part.
- **Anything a climb produces belongs to the camps,** never to the seed.
- **Privacy is built in.** `private` and `origin` blocks never leave; the checker refuses absolute home paths and any
  pattern you list in a `.himalaya-inside` file anywhere outside them.

## License

[MIT](LICENSE).

## Community

This repository is where Himalaya is released and where we collect ideas from the community. Development happens
elsewhere; each release is exported here.

- 🧭 **Know a problem with room to climb?** [Propose a seed](../../issues/new?template=seed.yml).
- 🐞 **Found something wrong?** [Report it](../../issues/new?template=bug.yml).
- 💬 **Questions, or an ascent to show?** [Discussions](../../discussions).

See [CONTRIBUTING.md](CONTRIBUTING.md) for how pull requests are handled.
