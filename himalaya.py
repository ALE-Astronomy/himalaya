#!/usr/bin/env python3
"""The Himalaya format: one format for the seed of a hill-climbing RSI problem. A seed says what a program must do, how a
result is verified, how the reward is designed and why there is a hill to climb. Whatever produced it (a census of
competitions, an improvised idea, a paper, a research topic), it lands in the same folder layout, so one builder can turn
any seed into a task. The specification is FORMAT.md beside this file; this tool checks and renders seeds and has no
dependency beyond the standard library.

  python3 himalaya.py template             an empty himalaya.json with every known key
  python3 himalaya.py check PATH...        a seed folder, or any folder holding seed folders; exit 0 = all valid
  python3 himalaya.py render PATH...       writes HIMALAYA.md beside each himalaya.json (the text a builder reads)
  python3 himalaya.py list PATH...         one line per seed: id, kind, margin, metric, name

As a module: problems(folder) -> (errors, warnings); render(doc) -> text; put(folder, doc); clean(obj).
"""
import json, os, re, sys

VERSION = "1"
SEED, TEXT = "himalaya.json", "HIMALAYA.md"
ID = re.compile(r"^[a-z0-9][a-z0-9._-]{1,79}$")

# block -> {key: type}; a key named in NEED must be present and non-empty. Any other key or block is allowed anywhere.
S, N, L, B, I = "text", "number", "list", "bool", "int"
KNOWN = {
    "": {"himalaya": S, "id": S, "name": S, "field": S, "kind": S, "years": S, "labels": L},
    "problem": {"task": S, "description": S, "protocol": S, "inputs": S, "outputs": S, "deliverable": S, "compute": S},
    "verify": {"design": S, "truth": S, "repeatable": S, "cost": S, "case_unit": S, "n_cases": (I, S)},
    "reward": {"design": S, "metric": S, "objective": S, "kind": S, "bound": S, "ceiling": S, "direction": S, "components": (S, L)},
    "room": {"why": S, "margin": S, "best_known": S, "ladder": L, "noise": S, "measured": B},
    "data": {"description": S, "access": S, "licence": S, "size": S, "gb": N, "urls": L},
    "private": {},
    "origin": {"mechanism": S, "set": S, "made_by": S, "made_at": S, "parents": L, "catalogue_id": S},
}
NEED = {"": ("himalaya", "id", "name"), "problem": ("task",), "verify": ("design",), "reward": ("design",), "room": ("why",)}
# suggested values: another value is a warning, never an error
SUGGEST = {
    ("reward", "kind"): ("forecast", "optimization", "reconstruction", "compression", "control-sim", "labels", "solve-count", "time", "other"),
    ("reward", "bound"): ("bounded", "none", "unclear", "uncomputable"),
    ("reward", "direction"): ("higher", "lower"),
    ("room", "margin"): ("open", "large", "moderate", "small", "none", "unknown"),
    ("data", "access"): ("open", "own", "login", "rules", "request", "none", "unknown"),
}
CLOSED = ("private", "origin")                    # never leave; everything else in a seed is open
INSIDE_FILE = ".himalaya-inside"                  # one regular expression per line, in the seed folder or any folder above it
INSIDE_ALWAYS = [r"/Users/[A-Za-z0-9_.-]+", r"/home/[A-Za-z0-9_.-]+"]


def inside(d):
    """What must stay inside for the seed in folder d: absolute home paths always, plus every pattern of the
    .himalaya-inside files found from the seed folder upward (vendor names, account names, a customer's name: each
    project lists its own)."""
    pats = list(INSIDE_ALWAYS); d = os.path.abspath(d)
    while True:
        f = os.path.join(d, INSIDE_FILE)
        if os.path.exists(f):
            pats += [l.strip() for l in open(f, encoding="utf-8") if l.strip() and not l.startswith("#")]
        up = os.path.dirname(d)
        if up == d:
            break
        d = up
    return re.compile("|".join(f"(?:{p})" for p in pats), re.I)


def is_type(v, t):
    if isinstance(t, tuple):
        return any(is_type(v, x) for x in t)
    return {S: isinstance(v, str), N: isinstance(v, (int, float)) and not isinstance(v, bool), L: isinstance(v, list),
            B: isinstance(v, bool), I: isinstance(v, int) and not isinstance(v, bool)}[t]


def problems(d):
    """(errors, warnings) of one seed folder."""
    err, warn = [], []
    p = os.path.join(d, SEED)
    if not os.path.exists(p):
        return [f"no {SEED} in {d}"], []
    try:
        doc = json.load(open(p, encoding="utf-8"))
    except ValueError as e:
        return [f"{SEED} is not JSON: {e}"], []
    if not isinstance(doc, dict):
        return [f"{SEED} must hold one object"], []
    for block, keys in KNOWN.items():
        b = doc if block == "" else doc.get(block)
        if block and b is None:
            if block in NEED:
                err.append(f"missing block {block}")
            continue
        if not isinstance(b, dict):
            err.append(f"{block} must be an object"); continue
        for k in NEED.get(block, ()):
            if not str(b.get(k) or "").strip():
                err.append(f"missing {block + '.' if block else ''}{k}")
        for k, t in keys.items():
            if k in b and b[k] is not None and not is_type(b[k], t):
                err.append(f"{block + '.' if block else ''}{k} must be {t if isinstance(t, str) else ' or '.join(t)}")
            sug = SUGGEST.get((block, k))
            if sug and isinstance(b.get(k), str) and b[k] not in sug:
                warn.append(f"{block}.{k} = {b[k]!r} is not one of the usual values {', '.join(sug)}")
    if str(doc.get("himalaya")) != VERSION:
        err.append(f"himalaya must be \"{VERSION}\" (the format version)")
    if not ID.match(str(doc.get("id") or "")):
        err.append("id: lower-case letters, digits, dot, dash, underscore; 2 to 80 characters")
    elif doc["id"] != os.path.basename(os.path.normpath(d)):
        err.append(f"id {doc['id']!r} is not the folder's name")
    try:
        rx = inside(d)
    except re.error as e:
        return err + [f"a {INSIDE_FILE} file holds a bad pattern: {e}"], warn
    for k, v in doc.items():
        if k in CLOSED:
            continue
        m = rx.search(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        if m:
            err.append(f"{k} names something that must stay inside ({m.group(0)!r}): move it to private")
    md = os.path.join(d, TEXT)
    if not os.path.exists(md):
        warn.append(f"no {TEXT} (run render)")
    elif open(md, encoding="utf-8").read() != render(doc):
        err.append(f"{TEXT} differs from {SEED} (it is generated: run render, never edit it)")
    return err, warn


def txt(v):
    if isinstance(v, str):
        return v.strip()
    if isinstance(v, list) and all(isinstance(x, (str, int, float)) for x in v):
        return "; ".join(str(x) for x in v)
    return json.dumps(v, ensure_ascii=False, indent=1)


TITLES = {
    "problem": ("The problem", (("task", "Task"), ("description", "Description"), ("protocol", "How the program is run and asked"),
                                ("inputs", "Inputs"), ("outputs", "Outputs"), ("deliverable", "Deliverable"), ("compute", "Compute"))),
    "verify": ("The verifier", (("design", "Design"), ("truth", "Where the truth comes from"), ("repeatable", "Repeatable"),
                                ("cost", "Cost of one verification"), ("case_unit", "One case"), ("n_cases", "Cases"))),
    "reward": ("The reward", (("design", "Design"), ("metric", "Metric"), ("objective", "Objective"), ("kind", "Kind"),
                              ("bound", "Bound"), ("ceiling", "Ceiling"), ("direction", "Direction"), ("components", "Components"))),
    "room": ("The hill", (("why", "Why there is room to climb"), ("margin", "Margin"), ("best_known", "Best known"),
                          ("ladder", "Ladder"), ("noise", "Noise"), ("measured", "Measured"))),
    "data": ("Data", (("description", "What it is"), ("access", "Access"), ("licence", "Licence"), ("size", "Size"), ("gb", "GB"),
                      ("urls", "Links"))),
}


def lines(k, v):
    s = txt(v)
    return [f"**{k}.** {s}", ""] if "\n" not in s else [f"**{k}.**", "", "```json", s, "```", ""]


def render(doc):
    """HIMALAYA.md: the whole seed as text, in a fixed order. Keys the format does not know come last in their block;
    blocks it does not know come after the known ones; private and origin come last."""
    out = [f"# {doc.get('name')}", "",
           f"Himalaya seed `{doc.get('id')}` (format {doc.get('himalaya')})"
           + "".join(f" · {k}: {txt(doc[k])}" for k in ("field", "kind", "years", "labels") if doc.get(k)), "",
           "A seed is a proposal. Numbers in it are estimates unless `room.measured` is true; whoever builds the task may change "
           "the verifier's details and the reward scale wherever the data or the scoring does not work as written.", ""]
    for block in ("problem", "verify", "reward", "room", "data"):
        b = doc.get(block)
        if not isinstance(b, dict) or not b:
            continue
        title, keys = TITLES[block]
        out += [f"## {title}", ""]
        done = set()
        for k, label in keys:
            if b.get(k) not in (None, "", []):
                out += [f"**{label}.** {txt(b[k])}", ""]; done.add(k)
        for k, v in b.items():
            if k not in done and v not in (None, "", []):
                out += lines(k, v)
    for k, v in doc.items():                        # blocks and keys the format does not know
        if k in KNOWN or k in KNOWN[""] or v in (None, "", [], {}):
            continue
        out += [f"## {k}", ""]
        if isinstance(v, dict):
            for kk, vv in v.items():
                if vv not in (None, "", []):
                    out += lines(kk, vv)
        else:
            out += [txt(v), ""]
    for block, title in (("private", "Private (never copy into a task or anything that leaves)"), ("origin", "Origin (private)")):
        b = doc.get(block) or {}
        if b:
            out += [f"## {title}", ""]
            for k, v in b.items():
                if v not in (None, "", []):
                    out += lines(k, v)
    return "\n".join(out).rstrip() + "\n"


def seeds_in(path):
    path = os.path.abspath(path)
    if os.path.exists(os.path.join(path, SEED)):
        return [path]
    out = []
    for r, ds, fs in os.walk(path):
        if SEED in fs:
            out.append(r); ds[:] = []
    return sorted(out)


def put(d, doc):
    """Write a seed folder: himalaya.json and the HIMALAYA.md it renders to."""
    os.makedirs(d, exist_ok=True)
    for name, text in ((SEED, json.dumps(doc, ensure_ascii=False, indent=1) + "\n"), (TEXT, render(doc))):
        with open(os.path.join(d, name + ".tmp"), "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(os.path.join(d, name + ".tmp"), os.path.join(d, name))


def clean(o):
    """Drop empty values so a seed holds only what is known."""
    if isinstance(o, dict):
        return {k: v for k, v in ((k, clean(v)) for k, v in o.items()) if v not in (None, "", [], {})}
    return o


def template():
    doc = {}
    for block, keys in KNOWN.items():
        tgt = doc if block == "" else doc.setdefault(block, {})
        for k, t in keys.items():
            star = " (required)" if k in NEED.get(block, ()) else ""
            sug = SUGGEST.get((block, k))
            tgt[k] = (f"<{t if isinstance(t, str) else ' or '.join(t)}{star}" + (": " + " | ".join(sug) if sug else "") + ">")
    doc["himalaya"] = VERSION
    doc["private"] = {"<any key>": "<anything the builder needs and nobody outside may see: data plan, sources, risks, notes>"}
    print(json.dumps(doc, indent=1))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "template":
        template()
    elif a[0] in ("check", "render", "list"):
        dirs = [d for p in a[1:] for d in seeds_in(p)]
        if not dirs:
            sys.exit(f"no seed folder (a folder with {SEED}) under " + " ".join(a[1:]))
        bad = 0
        for d in dirs:
            if a[0] == "render":
                put(d, json.load(open(os.path.join(d, SEED), encoding="utf-8")))
            elif a[0] == "check":
                err, warn = problems(d)
                bad += bool(err)
                for x in err:
                    print(f"{os.path.basename(d)}: ERROR {x}")
                for x in warn:
                    print(f"{os.path.basename(d)}: warning {x}")
            else:
                doc = json.load(open(os.path.join(d, SEED), encoding="utf-8"))
                print("\t".join(str(x) for x in (doc.get("id"), doc.get("kind"), (doc.get("room") or {}).get("margin"),
                                                 (doc.get("reward") or {}).get("metric"), doc.get("name"))))
        if a[0] == "check":
            print(f"{len(dirs)} seeds, {len(dirs) - bad} valid")
            sys.exit(1 if bad else 0)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
