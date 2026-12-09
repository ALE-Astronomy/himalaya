#!/usr/bin/env python3
"""Base camp and camps of an ascent (STAGES.md, version 1): template, check, show, new-climb. Standard library only.

    python3 camps.py template base|climb        an empty camp.json
    python3 camps.py check ASCENT...            exit 0 = every ascent is valid (errors and warnings printed)
    python3 camps.py show ASCENT                the seed, base camp's solutions, then each camp
    python3 camps.py new-climb ASCENT [--from CAMP] [--supplies TEXT]
                                                creates the next camp-<k>/ with a camp.json skeleton and submission/

Module: problems(ascent) -> (errors, warnings); camps(ascent) -> ["base-camp", "camp-1", ...]; new_climb(...).
Nothing here grades, runs or judges a camp.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from himalaya import INSIDE_FILE, inside  # noqa: E402  (the seed format's privacy rule)

VERSION = "1"
BASE = "base-camp"
CAMP = re.compile(r"^camp-([1-9][0-9]*)$")
CLOSED = ("private",)
TEMPLATES = {
    "base": {"himalaya_camp": VERSION, "kind": "base", "seed": {"id": "", "path": ""}, "task": "task",
             "solutions": [{"name": "", "path": "solutions/"}], "author": "", "made_at": "", "notes": "", "private": {}},
    "climb": {"himalaya_camp": VERSION, "kind": "climb", "from": BASE, "supplies": "none", "submission": "submission",
              "climber": "", "reward": None, "made_at": "", "notes": "", "private": {}},
}


def camps(ascent):
    """base-camp (if present) and camp-<k> folders, in order."""
    names = os.listdir(ascent) if os.path.isdir(ascent) else []
    nums = sorted(int(CAMP.match(n).group(1)) for n in names if CAMP.match(n) and os.path.isdir(os.path.join(ascent, n)))
    return ([BASE] if BASE in names else []) + [f"camp-{k}" for k in nums]


def _load(ascent, name):
    f = os.path.join(ascent, name, "camp.json")
    try:
        doc = json.load(open(f, encoding="utf-8"))
    except FileNotFoundError:
        return None, f"{name}: no camp.json"
    except ValueError as e:
        return None, f"{name}: camp.json is not JSON ({e})"
    if not isinstance(doc, dict):
        return None, f"{name}: camp.json is not an object"
    return doc, None


def _folder(camp_dir, rel):
    return os.path.normpath(os.path.join(camp_dir, str(rel)))


def _nonempty(p):
    return os.path.isdir(p) and any(True for _ in os.scandir(p))


def _inside_camp(camp_dir, p):
    return os.path.commonpath([os.path.abspath(camp_dir), os.path.abspath(p)]) == os.path.abspath(camp_dir)


def problems(ascent):
    """(errors, warnings) for one ascent folder."""
    err, warn = [], []
    names = camps(ascent)
    if BASE not in names:
        return [f"no {BASE}/"], warn
    try:
        rx = inside(ascent)
    except re.error as e:
        return [f"a {INSIDE_FILE} file holds a bad pattern: {e}"], warn
    nums = [int(CAMP.match(n).group(1)) for n in names if CAMP.match(n)]
    if nums != list(range(1, len(nums) + 1)):
        err.append(f"camps must be numbered 1..k without gaps (found {', '.join(map(str, nums))})")
    if not nums:
        warn.append("no camp yet: only base camp")
    for name in names:
        doc, e = _load(ascent, name)
        if e:
            err.append(e); continue
        d = os.path.join(ascent, name)
        p = f"{name}: "
        if doc.get("himalaya_camp") != VERSION:
            err.append(p + f'himalaya_camp must be "{VERSION}"')
        want = "base" if name == BASE else "climb"
        if doc.get("kind") != want:
            err.append(p + f'kind must be "{want}"')
        if name == BASE:
            s = doc.get("seed")
            if not isinstance(s, dict) or not str(s.get("id") or "").strip():
                err.append(p + "seed must be an object with an id")
            t = doc.get("task")
            if not isinstance(t, str) or not t.strip():
                err.append(p + "task must name the Harbor task folder")
            else:
                td = _folder(d, t)
                if not _inside_camp(d, td):
                    err.append(p + "task must be a folder inside the camp")
                else:
                    for f in ("task.toml", "instruction.md"):
                        if not os.path.isfile(os.path.join(td, f)):
                            err.append(p + f"the task folder {t!r} has no {f}")
            sols = doc.get("solutions")
            if not isinstance(sols, list) or not sols:
                err.append(p + "solutions must list at least one solution")
            else:
                seen = set()
                for i, x in enumerate(sols):
                    if not isinstance(x, dict) or not str(x.get("name") or "").strip() or not str(x.get("path") or "").strip():
                        err.append(p + f"solutions[{i}] needs a name and a path"); continue
                    if x["name"] in seen:
                        warn.append(p + f"two solutions are named {x['name']!r}")
                    seen.add(x["name"])
                    sd = _folder(d, x["path"])
                    if not _inside_camp(d, sd):
                        err.append(p + f"solution {x['name']!r}: its path must be inside the camp")
                    elif not _nonempty(sd):
                        err.append(p + f"solution {x['name']!r}: {x['path']!r} is missing or empty")
        else:
            k = int(CAMP.match(name).group(1))
            fr = doc.get("from")
            m = CAMP.match(str(fr or ""))
            if not (fr == BASE or (m and int(m.group(1)) < k and f"camp-{m.group(1)}" in names)):
                err.append(p + f"from must be {BASE} or an earlier camp (got {fr!r})")
            sup = doc.get("supplies")
            if not (isinstance(sup, str) and sup.strip()) and not (isinstance(sup, list) and sup):
                err.append(p + 'supplies must describe what the climb agent was given ("none" for an alpine climb)')
            elif sup == "none" and _nonempty(os.path.join(d, "supplies")):
                warn.append(p + 'supplies is "none" but a supplies/ folder holds files')
            sub = doc.get("submission")
            if not isinstance(sub, str) or not sub.strip():
                err.append(p + "submission must name the folder of what the climb left")
            else:
                sd = _folder(d, sub)
                if not _inside_camp(d, sd):
                    err.append(p + "submission must be a folder inside the camp")
                elif not _nonempty(sd):
                    err.append(p + f"submission {sub!r} is missing or empty")
            r = doc.get("reward")
            if r is not None and (isinstance(r, bool) or not isinstance(r, (int, float))):
                err.append(p + "reward must be a number when given")
        for key, v in doc.items():
            if key in CLOSED:
                continue
            mm = rx.search(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
            if mm:
                err.append(p + f"{key} names something that must stay inside ({mm.group(0)!r}): move it to private")
    return err, warn


def ascents_in(path):
    """An ascent is a folder holding base-camp/; a path may be one, or hold several (any depth)."""
    if os.path.isdir(os.path.join(path, BASE)):
        return [path]
    out = []
    for root, dirs, _ in os.walk(path):
        if BASE in dirs:
            out.append(root); dirs[:] = []
        dirs[:] = [x for x in dirs if not x.startswith(".")]
    return sorted(out)


def _reward(v):
    return "" if v is None else f"{v:.6g}" if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v)


def show(ascent):
    lines = []
    for name in camps(ascent):
        doc, e = _load(ascent, name)
        if e:
            lines.append(e); continue
        if name == BASE:
            s = doc.get("seed") or {}
            lines.append(f"seed       {s.get('id', '?')}" + (f"  ({s['path']})" if s.get("path") else ""))
            lines.append(f"base camp  task {doc.get('task')!r}, {len(doc.get('solutions') or [])} solutions"
                         + (f", author {doc['author']}" if doc.get("author") else ""))
            for x in doc.get("solutions") or []:
                lines.append(f"             {x.get('name', '?'):24} {_reward(x.get('reward')):>10}  {x.get('note') or ''}".rstrip())
        else:
            sup = doc.get("supplies")
            sup = sup if isinstance(sup, str) else f"{len(sup)} items: " + "; ".join(map(str, sup))[:80]
            style = "alpine" if sup == "none" else "expedition"
            lines.append(f"{name:10} from {doc.get('from')}, {style}, reward {_reward(doc.get('reward')) or '-'}"
                         + (f", climber {doc['climber']}" if doc.get("climber") else ""))
            lines.append(f"             supplies: {sup}")
    return "\n".join(lines)


def new_climb(ascent, frm=None, supplies="none"):
    """Make the next camp folder with a camp.json skeleton and an empty submission/; returns its path."""
    names = camps(ascent)
    if BASE not in names:
        raise SystemExit(f"{ascent}: no {BASE}/")
    k = len([n for n in names if CAMP.match(n)]) + 1
    frm = frm or (names[-1] if names else BASE)
    if frm not in names:
        raise SystemExit(f"{ascent}: no camp {frm!r} to start from")
    d = os.path.join(ascent, f"camp-{k}")
    os.makedirs(os.path.join(d, "submission"))
    doc = dict(TEMPLATES["climb"], **{"from": frm, "supplies": supplies})
    with open(os.path.join(d, "camp.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False); f.write("\n")
    return d


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__); return 0
    cmd, rest = argv[1], argv[2:]
    if cmd == "template" and rest and rest[0] in TEMPLATES:
        print(json.dumps(TEMPLATES[rest[0]], indent=2)); return 0
    if cmd == "check" and rest:
        bad = n = 0
        for path in rest:
            for a in ascents_in(path):
                n += 1; e, w = problems(a)
                for x in e:
                    print(f"{a}: ERROR {x}")
                for x in w:
                    print(f"{a}: warning {x}")
                bad += bool(e)
        print(f"{n} ascents, {n - bad} valid"); return 1 if bad or not n else 0
    if cmd == "show" and len(rest) == 1:
        print(show(rest[0])); return 0
    if cmd == "new-climb" and rest:
        frm = rest[rest.index("--from") + 1] if "--from" in rest else None
        sup = rest[rest.index("--supplies") + 1] if "--supplies" in rest else "none"
        print(new_climb(rest[0], frm, sup)); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
