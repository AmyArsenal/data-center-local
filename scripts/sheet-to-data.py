#!/usr/bin/env python3
"""Rebuild public/data.json from the "US Local" sheet of the Data Center News Tracker.

Input: the saved results of Claude Docs `readCells` calls on that sheet (any number of
files, each one chunk of rows, row 1 = header). Output: one 16-value array per row,
cells flattened to plain values, which is what public/index.html reads.

Usage: python3 scripts/sheet-to-data.py public/data.json <read1> [<read2> ...]

It refuses to write (exit 1) when the read looks incomplete, so a partial read can never
wipe the site: wrong header, a gap in the row numbers, far fewer rows than now, or many
current actions missing.
"""
import json, re, sys

HEADER = ["Date", "State", "County / locality", "Action type", "Project", "Outcome", "Next date", "MW",
          "Developer", "Body / agency", "Utility", "Source tier", "Source", "Added", "Status", "Market"]
TYPES = {"Rezoning", "Special exception / conditional use", "Land development / site plan",
         "Ordinance / moratorium", "Air permit", "Litigation / appeal", "Other"}
STATUS = {"Pending", "Adopted", "Approved", "Denied", "Banned", "Paused", "In court", "Withdrawn"}
MARKETS = {"PJM", "MISO", "SPP", "ERCOT", "CAISO", "NYISO", "ISO-NE", "Southeast", "West"}


def fail(msg):
    print("REFUSED:", msg)
    sys.exit(1)


def flat(c):
    if isinstance(c, dict):
        if "formula" in c or "spilledFrom" in c:
            return flat(c.get("value"))
        for k in ("date", "markdown", "number"):
            if k in c:
                return c[k]
        if "dateTime" in c:
            return c["dateTime"][:10]
        if "time" in c:
            return c["time"]
        if "user" in c:
            return c.get("name")
        return None
    if isinstance(c, list):
        return ", ".join(str(flat(x)) for x in c)
    return c


def find_rows(o):
    """The readCells answer may be wrapped ({"value": {...}}); find its "rows"."""
    if isinstance(o, dict):
        if isinstance(o.get("rows"), dict) and o.get("sheet") in (None, "US Local"):
            return o["rows"]
        for v in o.values():
            r = find_rows(v)
            if r is not None:
                return r
    return None


def src(r):
    return (re.findall(r"\((https?://[^)\s]+)", str(r[12] or "")) or [""])[0]


def key(r):
    return (r[1], str(r[2] or "").lower()[:40], str(r[4] or "").lower()[:40])


def main():
    if len(sys.argv) < 3:
        fail(__doc__)
    out_path, reads = sys.argv[1], sys.argv[2:]
    rows = {}
    for p in reads:
        text = open(p, encoding="utf-8").read()
        text = text[text.index("{"):] if "{" in text else text
        found = find_rows(json.loads(text))
        if found is None:
            fail(f"no readCells rows in {p}")
        rows.update({int(k): v for k, v in found.items()})

    header = [flat(c) for c in rows.pop(1, [])]
    if header[:16] != HEADER:
        fail(f"header is not the expected 16 columns: {header}")
    last = max(rows) if rows else 1
    missing_nums = [n for n in range(2, last + 1) if n not in rows]
    # readCells leaves out blank rows, so a gap is only suspicious when it is long
    if len(missing_nums) > 25:
        fail(f"{len(missing_nums)} row numbers between 2 and {last} were not read: a chunk is missing?")

    new = []
    for n in sorted(rows):
        r = ([flat(c) for c in rows[n]] + [None] * 16)[:16]
        if all(x in (None, "") for x in r):
            continue
        new.append(r)

    try:
        old = json.load(open(out_path, encoding="utf-8"))
    except FileNotFoundError:
        old = []
    if old and len(new) < 0.9 * len(old):
        fail(f"only {len(new)} rows read, against {len(old)} on the site")
    new_src, new_key = {src(r) for r in new}, {key(r) for r in new}
    lost = [r for r in old if src(r) not in new_src and key(r) not in new_key]
    if len(lost) > 10:
        fail(f"{len(lost)} actions on the site are not in the Sheet, e.g. {lost[0][:3]}")

    old_src = {src(r) for r in old}
    old_key = {key(r) for r in old}
    added = [r for r in new if src(r) not in old_src and key(r) not in old_key]
    updated = [r for r in new if src(r) not in old_src and key(r) in old_key]
    odd = [(r[2], r[3], r[14], r[15]) for r in new if r[3] not in TYPES or r[14] not in STATUS or r[15] not in MARKETS]

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, separators=(",", ":"))
    latest = max(str(r[13] or "") for r in new)
    print(f"rows {len(old)} -> {len(new)}; new {len(added)}, updated {len(updated)}, "
          f"no longer in the Sheet {len(lost)}; latest Added {latest}")
    if odd:
        print(f"note: {len(odd)} rows have a label the site doesn't know (shown as Other/Pending): {odd[:5]}")


if __name__ == "__main__":
    main()
