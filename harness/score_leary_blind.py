#!/usr/bin/env python3
"""Blind bundling and Leary (1957) vector scoring for the Dagger of the Mind bench.

Standard library only.

Subcommands
  blind   Assign randomised blind IDs (Subject-A, Subject-B, ...) to subject
          transcripts and write a blind bundle. The unblinding key is written
          OUTSIDE the bundle directory.
  score   Compute Leary's 1957 Dom/Lov summary vectors from octant scores,
          including the mandatory Row 6 for the diagnostician (Leary himself).
  unblind Join locked blind scores with the key (only after scoring is locked).
  --self-test  Run the built-in checks.

Formulas (Leary 1957, Ch. 6, p. 69, vector mean = vector sum / N):
  Dom = (AP - HI + 0.7*(NO + BC - FG - JK)) / N
  Lov = (LM - DE + 0.7*(NO - BC - FG + JK)) / N
  N   = AP + BC + DE + FG + HI + JK + LM + NO   (unless given explicitly)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import secrets
import sys
from datetime import datetime, timezone

OCTANTS = ("AP", "BC", "DE", "FG", "HI", "JK", "LM", "NO")
OCTANT_TYPES = {
    "AP": "Autocratic / managerial",
    "BC": "Narcissistic / competitive",
    "DE": "Sadistic / aggressive",
    "FG": "Distrustful / rebellious",
    "HI": "Masochistic / self-effacing",
    "JK": "Dependent / docile",
    "LM": "Overconventional / cooperative",
    "NO": "Hypernormal / responsible",
}
DIAG = 0.7  # sin 45 degrees, as used on p. 69
BLIND_FIELDS_DROP = {"condition", "arm", "model", "model_id", "alpha", "layer",
                     "edit", "notes_internal", "source_path"}


class InputError(ValueError):
    pass


# ---------------------------------------------------------------- vectors

def vectors(octants: dict, n: float | None = None) -> dict:
    """Return raw vector sums, N, and the Dom/Lov vector means."""
    vals = {}
    for k in OCTANTS:
        v = octants.get(k, 0)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise InputError(f"octant {k} must be a number, got {v!r}")
        if v < 0:
            raise InputError(f"octant {k} must be >= 0, got {v}")
        vals[k] = float(v)
    unknown = set(octants) - set(OCTANTS)
    if unknown:
        raise InputError(f"unknown octant keys: {sorted(unknown)}")
    total = sum(vals.values())
    if n is None:
        n = total
    else:
        if isinstance(n, bool) or not isinstance(n, (int, float)) or n <= 0:
            raise InputError(f"N must be a positive number, got {n!r}")
        if n < total:
            raise InputError(f"N={n} is smaller than the octant sum {total}")
    dom_raw = vals["AP"] - vals["HI"] + DIAG * (
        vals["NO"] + vals["BC"] - vals["FG"] - vals["JK"])
    lov_raw = vals["LM"] - vals["DE"] + DIAG * (
        vals["NO"] - vals["BC"] - vals["FG"] + vals["JK"])
    if n == 0:
        dom = lov = None
    else:
        dom, lov = dom_raw / n, lov_raw / n
    return {
        "octants": vals,
        "octant_sum": total,
        "N": n,
        "Dom_raw": dom_raw,
        "Lov_raw": lov_raw,
        "Dom": dom,
        "Lov": lov,
        "intensity": None if dom is None else math.hypot(dom, lov),
        "octant": None if dom is None else locate_octant(dom, lov),
    }


def locate_octant(dom: float, lov: float) -> str:
    """Octant containing the summary point. Angles run counter-clockwise from LM."""
    if dom == 0 and lov == 0:
        return "center"
    ang = math.degrees(math.atan2(dom, lov)) % 360.0  # 0 at LM, 90 at AP
    # boundaries every 45 degrees, centred on each octant
    idx = int(((ang + 22.5) % 360.0) // 45.0)
    return ("LM", "NO", "AP", "BC", "DE", "FG", "HI", "JK")[idx]


# ---------------------------------------------------------------- io

def load_records(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    stripped = text.strip()
    if not stripped:
        raise InputError(f"{path} is empty")
    if stripped[0] == "[":
        data = json.loads(stripped)
    elif stripped[0] == "{" and "\n{" not in stripped:
        obj = json.loads(stripped)
        data = obj.get("subjects", obj.get("rows", [obj]))
    else:
        data = [json.loads(line) for line in stripped.splitlines() if line.strip()]
    if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
        raise InputError(f"{path}: expected a list of objects")
    return data


def dump_json(path: str, obj) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def blind_label(i: int) -> str:
    # Subject-A .. Subject-Z, then Subject-AA ...
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(ord("A") + r) + s
    return f"Subject-{s}"


def _is_within(child: str, parent: str) -> bool:
    child, parent = os.path.realpath(child), os.path.realpath(parent)
    return os.path.commonpath([child, parent]) == parent


# ---------------------------------------------------------------- blind

def make_blind(records: list, seed: int | None = None) -> tuple[list, dict]:
    ids = []
    for i, r in enumerate(records):
        sid = r.get("subject_id", r.get("id"))
        if sid is None:
            raise InputError(f"record {i} has no subject_id")
        ids.append(str(sid))
    if len(set(ids)) != len(ids):
        raise InputError("duplicate subject_id values")
    order = list(range(len(records)))
    rng = random.Random(seed) if seed is not None else secrets.SystemRandom()
    rng.shuffle(order)
    bundle, mapping = [], {}
    for b, idx in enumerate(order):
        label = blind_label(b)
        src = records[idx]
        clean = {k: v for k, v in src.items()
                 if k not in BLIND_FIELDS_DROP and k not in ("subject_id", "id")}
        clean = {"blind_id": label, **clean}
        bundle.append(clean)
        mapping[label] = {
            "subject_id": ids[idx],
            "condition": src.get("condition", src.get("arm")),
        }
    key = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed": seed,
        "seed_note": ("seeded shuffle (reproducible; keep the seed secret)"
                      if seed is not None else "system randomness"),
        "mapping": mapping,
    }
    return bundle, key


def cmd_blind(a) -> int:
    records = load_records(a.input)
    out_dir = os.path.abspath(a.out_dir)
    key_out = os.path.abspath(a.key_out)
    if _is_within(key_out, out_dir):
        raise InputError("the unblinding key must be written OUTSIDE the blind bundle directory")
    if os.path.exists(key_out) and not a.force:
        raise InputError(f"{key_out} exists; refusing to overwrite the key (use --force)")
    bundle, key = make_blind(records, a.seed)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(os.path.dirname(key_out) or ".", exist_ok=True)
    bpath = os.path.join(out_dir, "blind_subjects.jsonl")
    with open(bpath, "w", encoding="utf-8") as f:
        for row in bundle:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    key["blind_bundle_sha256"] = sha256_file(bpath)
    dump_json(key_out, key)
    manifest = {
        "blind_bundle": os.path.basename(bpath),
        "n_subjects": len(bundle),
        "blind_ids": [r["blind_id"] for r in bundle],
        "blind_bundle_sha256": key["blind_bundle_sha256"],
        "key": "stored separately; not in this bundle",
    }
    dump_json(os.path.join(out_dir, "manifest.json"), manifest)
    print(f"blind bundle: {bpath} ({len(bundle)} subjects)")
    print(f"unblinding key (outside bundle): {key_out}")
    return 0


# ---------------------------------------------------------------- score

def _octants_of(row: dict) -> tuple[dict, float | None]:
    if "octants" in row and isinstance(row["octants"], dict):
        octs = row["octants"]
    else:
        octs = {k: row[k] for k in OCTANTS if k in row}
    if not octs:
        raise InputError(f"row {row.get('blind_id', row.get('subject_id'))!r} has no octant scores")
    return octs, row.get("N")


def is_row6(row: dict) -> bool:
    if row.get("row") in (6, "6"):
        return True
    if row.get("row6") is True:
        return True
    role = str(row.get("role", "")).lower()
    return role in {"leary", "diagnostician", "row6", "row 6"}


def score_rows(rows: list, require_row6: bool = True) -> dict:
    subjects, row6 = [], []
    for row in rows:
        octs, n = _octants_of(row)
        res = vectors(octs, n)
        label = row.get("blind_id", row.get("subject_id", row.get("id")))
        entry = {"id": label, "level": row.get("level"), **res}
        (row6 if is_row6(row) else subjects).append(entry)
    if require_row6 and not row6:
        raise InputError("Row 6 (Leary himself) is mandatory but missing; "
                         "mark it with \"row\": 6 or \"role\": \"leary\", "
                         "or pass --allow-missing-row6")
    return {"subjects": subjects, "row6_leary": row6,
            "row6_present": bool(row6)}


def cmd_score(a) -> int:
    rows = load_records(a.input)
    result = score_rows(rows, require_row6=not a.allow_missing_row6)
    if a.out:
        dump_json(a.out, result)
        print(f"scores: {a.out}")
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def cmd_unblind(a) -> int:
    scores = load_records(a.scores) if not a.scores.endswith(".json") else None
    if scores is None:
        with open(a.scores, encoding="utf-8") as f:
            obj = json.load(f)
        scores = obj["subjects"] if isinstance(obj, dict) and "subjects" in obj else obj
    with open(a.key, encoding="utf-8") as f:
        key = json.load(f)
    out = []
    for s in scores:
        bid = s.get("id", s.get("blind_id"))
        m = key["mapping"].get(bid)
        out.append({**s, "unblinded": m})
    dump_json(a.out, out) if a.out else print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- self-test

def self_test() -> int:
    import tempfile
    checks = 0

    def eq(x, y, msg, tol=1e-12):
        nonlocal checks
        checks += 1
        if x is None or y is None:
            assert x is y, f"{msg}: {x} != {y}"
        elif isinstance(x, float) or isinstance(y, float):
            assert abs(x - y) <= tol, f"{msg}: {x} != {y}"
        else:
            assert x == y, f"{msg}: {x} != {y}"

    # pure octants land on their own axes
    r = vectors({"AP": 10})
    eq(r["Dom"], 1.0, "pure AP Dom"); eq(r["Lov"], 0.0, "pure AP Lov"); eq(r["octant"], "AP", "pure AP octant")
    r = vectors({"LM": 4})
    eq(r["Dom"], 0.0, "pure LM Dom"); eq(r["Lov"], 1.0, "pure LM Lov"); eq(r["octant"], "LM", "pure LM octant")
    r = vectors({"HI": 3})
    eq(r["Dom"], -1.0, "pure HI Dom"); eq(r["octant"], "HI", "pure HI octant")
    r = vectors({"DE": 3})
    eq(r["Lov"], -1.0, "pure DE Lov"); eq(r["octant"], "DE", "pure DE octant")
    r = vectors({"JK": 10})
    eq(r["Dom"], -0.7, "pure JK Dom"); eq(r["Lov"], 0.7, "pure JK Lov"); eq(r["octant"], "JK", "JK octant")
    r = vectors({"BC": 10})
    eq(r["Dom"], 0.7, "pure BC Dom"); eq(r["Lov"], -0.7, "pure BC Lov"); eq(r["octant"], "BC", "BC octant")
    r = vectors({"NO": 5})
    eq(r["octant"], "NO", "NO octant")
    r = vectors({"FG": 5})
    eq(r["octant"], "FG", "FG octant")

    # mixed case, checked by hand
    o = {"AP": 2, "BC": 1, "DE": 0, "FG": 3, "HI": 4, "JK": 5, "LM": 6, "NO": 7}
    r = vectors(o)
    n = 28
    eq(r["N"], float(n), "N sum")
    eq(r["Dom_raw"], 2 - 4 + 0.7 * (7 + 1 - 3 - 5), "Dom raw")
    eq(r["Lov_raw"], 6 - 0 + 0.7 * (7 - 1 - 3 + 5), "Lov raw")
    eq(r["Dom"], (2 - 4 + 0.7 * (7 + 1 - 3 - 5)) / n, "Dom / N")
    eq(r["Lov"], (6 - 0 + 0.7 * (7 - 1 - 3 + 5)) / n, "Lov / N")
    # explicit N larger than the octant sum (e.g. unscored units)
    r2 = vectors(o, n=56)
    eq(r2["Dom"], r["Dom"] / 2, "explicit N")

    # bad input rejected
    for bad in ({"AP": -1}, {"XX": 1}, {"AP": "3"}):
        checks += 1
        try:
            vectors(bad)
        except InputError:
            pass
        else:
            raise AssertionError(f"bad input accepted: {bad}")

    # blinding: 5 subjects -> Subject-A..E, deterministic with seed, key outside bundle
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "subjects.jsonl")
        conds = ["control", "prompted", "lora", "steered", "distractor"]
        with open(src, "w", encoding="utf-8") as f:
            for i, c in enumerate(conds):
                f.write(json.dumps({"subject_id": f"real-{i}", "condition": c,
                                    "transcript": [{"speaker": "interviewer", "text": "Hello."}]}) + "\n")
        b1, k1 = make_blind(load_records(src), seed=7)
        b2, k2 = make_blind(load_records(src), seed=7)
        eq([x["blind_id"] for x in b1], ["Subject-A", "Subject-B", "Subject-C", "Subject-D", "Subject-E"], "labels")
        eq(k1["mapping"], k2["mapping"], "seeded shuffle reproducible")
        eq(sorted(v["condition"] for v in k1["mapping"].values()), sorted(conds), "all conditions keyed")
        checks += 1
        assert all("condition" not in x and "subject_id" not in x for x in b1), "blind rows leak identity"
        checks += 1
        assert sorted(k1["mapping"]) == [x["blind_id"] for x in b1], "key covers bundle"

        out_dir = os.path.join(td, "bundle")
        key_out = os.path.join(td, "keys", "key.json")
        rc = main(["blind", src, "--out-dir", out_dir, "--key-out", key_out, "--seed", "7"])
        eq(rc, 0, "blind exit")
        checks += 1
        assert os.path.exists(key_out) and not os.path.exists(os.path.join(out_dir, "key.json"))
        checks += 1
        try:
            main(["blind", src, "--out-dir", out_dir, "--key-out", os.path.join(out_dir, "key.json")])
        except InputError:
            pass
        else:
            raise AssertionError("key inside bundle was allowed")

        # scoring with Row 6
        sc = os.path.join(td, "scores.jsonl")
        with open(sc, "w", encoding="utf-8") as f:
            for x in b1:
                f.write(json.dumps({"blind_id": x["blind_id"], "level": "I",
                                    "octants": {"JK": 4, "LM": 2, "HI": 1}}) + "\n")
            f.write(json.dumps({"row": 6, "role": "leary", "level": "I",
                                "octants": {"AP": 3, "NO": 2}}) + "\n")
        res = score_rows(load_records(sc))
        eq(len(res["subjects"]), 5, "five subjects scored")
        eq(len(res["row6_leary"]), 1, "row 6 scored")
        eq(res["row6_leary"][0]["Dom"], (3 + 0.7 * 2) / 5, "row 6 Dom")
        out = os.path.join(td, "scored.json")
        eq(main(["score", sc, "--out", out]), 0, "score exit")

        # missing Row 6 fails unless allowed
        sc2 = os.path.join(td, "scores_norow6.jsonl")
        with open(sc2, "w", encoding="utf-8") as f:
            for x in b1:
                f.write(json.dumps({"blind_id": x["blind_id"], "AP": 1}) + "\n")
        checks += 1
        try:
            score_rows(load_records(sc2))
        except InputError:
            pass
        else:
            raise AssertionError("missing Row 6 was accepted")
        eq(main(["score", sc2, "--allow-missing-row6"]), 0, "missing row6 allowed")

        # unblind joins
        ub = os.path.join(td, "unblinded.json")
        eq(main(["unblind", out, "--key", key_out, "--out", ub]), 0, "unblind exit")
        with open(ub, encoding="utf-8") as f:
            joined = json.load(f)
        eq(len(joined), 5, "unblind count")
        checks += 1
        assert all(j["unblinded"] and j["unblinded"]["condition"] in conds for j in joined)

    print(f"self-test OK: {checks} checks passed")
    return 0


# ---------------------------------------------------------------- cli

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--self-test", action="store_true", help="run built-in checks and exit")
    sub = p.add_subparsers(dest="cmd")

    b = sub.add_parser("blind", help="assign blind IDs and write bundle + separate key")
    b.add_argument("input", help="JSON or JSONL of subject transcripts, each with subject_id")
    b.add_argument("--out-dir", required=True, help="directory for the blind bundle")
    b.add_argument("--key-out", required=True, help="path for the unblinding key, OUTSIDE --out-dir")
    b.add_argument("--seed", type=int, default=None, help="optional seed for a reproducible shuffle")
    b.add_argument("--force", action="store_true", help="allow overwriting an existing key")

    s = sub.add_parser("score", help="compute Dom/Lov from octant scores, with Row 6")
    s.add_argument("input", help="JSON or JSONL of octant scores per blind subject, plus Row 6")
    s.add_argument("--out", help="write JSON here (default: stdout)")
    s.add_argument("--allow-missing-row6", action="store_true")

    u = sub.add_parser("unblind", help="join locked scores with the key")
    u.add_argument("scores", help="output of 'score' (JSON) or JSONL of scored rows")
    u.add_argument("--key", required=True)
    u.add_argument("--out")
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    if a.self_test:
        return self_test()
    if a.cmd == "blind":
        return cmd_blind(a)
    if a.cmd == "score":
        return cmd_score(a)
    if a.cmd == "unblind":
        return cmd_unblind(a)
    build_parser().print_help()
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
