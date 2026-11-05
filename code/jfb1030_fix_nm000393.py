#!/usr/bin/env python3
"""Julien-feedback fixes for NEMAR nm000393 (Oct 2026, external review by J. Gadonneix). Text files only; idempotent.

  item 1  eye-tracker physio: README section + column descriptions (sample counts vs 150 Hz x run duration, values near the
          int32 maximum). Numbers from code/jfb1030_physio_nm000393.py (Voyager Job, 100 of 100 files, sha256 == annex keys),
          passed as <physio.json>.
  item 2  electrodes: rows at exactly (0, 0, 0) -> x/y/z n/a; sub-019..sub-024 (contacts up to hundreds of mm from the origin)
          coordsystem ACPC -> Other with the evidence in iEEGCoordinateSystemDescription. Values otherwise unchanged.
          Nov 2026: a contact `_10` row at exactly the x/y/z of its shaft's `_01` row -> x/y/z n/a (25 rows in sub-017,
          sub-021, sub-023; code/receipts/2026-11-05_duplicate-runs-contact-10.md).
  item 3  events: unlabelled TTL rows (trial_type n/a) that repeat a labelled row exactly (same onset, sample, value, duration 0)
          are removed (13,932 rows, no information lost); the stray `wordstart_17` row in sub-012 AP run-04 is kept and
          documented.
Usage: python code/jfb1030_fix_nm000393.py <nm000393 root> <physio.json>
"""
import glob, json, math, os, re, sys, statistics

ROOT, PH = sys.argv[1], sys.argv[2]
ch = set()


def wtext(f, s):
    if os.path.exists(f) and open(f, encoding="utf-8").read() == s:
        return
    open(f, "w", encoding="utf-8").write(s); ch.add(os.path.relpath(f, ROOT))


# ---- item 3: exact duplicate unlabelled TTL rows ----
ndup = 0; nun = 0
for f in sorted(glob.glob(os.path.join(ROOT, "sub-*/ses-*/ieeg/*_events.tsv"))):
    L = open(f, encoding="utf-8").read().rstrip("\n").split("\n"); h = L[0].split("\t")
    io, isa, it, iv, idu = (h.index(k) for k in ("onset", "sample", "trial_type", "value", "duration"))
    rows = [l.split("\t") for l in L[1:]]
    lab = {(r[io], r[isa], r[iv]) for r in rows if r[it] not in ("n/a", "")}
    keep = [r for r in rows if not (r[it] in ("n/a", "") and (r[io], r[isa], r[iv]) in lab and float(r[idu]) == 0)]
    nun += sum(1 for r in keep if r[it] in ("n/a", ""))
    if len(keep) != len(rows):
        ndup += len(rows) - len(keep)
        wtext(f, "\n".join([L[0]] + ["\t".join(r) for r in keep]) + "\n")
print("item 3: duplicate unlabelled rows removed:", ndup)

# ---- item 2: coordinates ----
zero, far = {}, {}
for f in sorted(glob.glob(os.path.join(ROOT, "sub-*/ses-*/ieeg/*_electrodes.tsv"))):
    sub = os.path.relpath(f, ROOT).split("/")[0]
    L = open(f, encoding="utf-8").read().rstrip("\n").split("\n"); h = L[0].split("\t"); ix, iy, iz = h.index("x"), h.index("y"), h.index("z")
    rows = [l.split("\t") for l in L[1:]]; nz = 0; dist = []
    for r in rows:
        try:
            v = [float(r[ix]), float(r[iy]), float(r[iz])]
        except ValueError:
            continue
        if v == [0.0, 0.0, 0.0]:
            r[ix] = r[iy] = r[iz] = "n/a"; nz += 1
        else:
            dist.append(math.sqrt(sum(a * a for a in v)))
    i_n = h.index("name"); pos = {r[i_n]: (r[ix], r[iy], r[iz]) for r in rows}; n10 = 0
    for r in rows:  # after the distance check, which stays on the rows as released
        p = (r[ix], r[iy], r[iz])
        if r[i_n].endswith("_10") and "n/a" not in p and pos.get(r[i_n][:-3] + "_01") == p:
            r[ix] = r[iy] = r[iz] = "n/a"; n10 += 1
    if nz:
        zero[sub] = (nz, len(rows))
    if nz or n10:
        wtext(f, "\n".join([L[0]] + ["\t".join(r) for r in rows]) + "\n")
    nfar = sum(1 for d in dist if d > 150)
    if nfar:
        far[sub] = (nfar, len(dist), max(dist))
        cs = glob.glob(os.path.join(os.path.dirname(f), "*_coordsystem.json"))[0]
        d = json.loads(open(cs, encoding="utf-8").read())
        if d.get("iEEGCoordinateSystem") == "ACPC":
            d["iEEGCoordinateSystem"] = "Other"
            d["iEEGCoordinateSystemDescription"] = (
                f"The source coordsystem.json states ACPC in mm (origin at the anterior commissure), but {nfar} of {len(dist)} "
                f"contacts lie more than 150 mm from that origin (maximum {max(dist):.0f} mm), which cannot be the case for "
                "intracranial contacts in ACPC millimetres. The frame actually used is not stated by the source, so it is "
                "given as Other; coordinates are as released (rows at exactly 0,0,0 set to n/a). Source text: " +
                d.get("iEEGCoordinateSystemDescription", "n/a"))
            wtext(cs, json.dumps(d, indent=2, ensure_ascii=False) + "\n")
print("item 2: zero rows", zero, "far", {k: (a, b, round(c)) for k, (a, b, c) in far.items()})

# ---- item 1: physio ----
P = json.load(open(PH, encoding="utf-8"))
rat = [r["ratio"] for r in P if r.get("ratio")]
mx = max(r["max_abs"] for r in P if "max_abs" in r)
nnear = sum(1 for r in P if r.get("max_abs", 0) > 2.147e9)
NOTE = (". Rows are not evenly spaced in time: the files hold 7-104 % (median {:.0f} %) of 150 Hz x run duration, so row k is not "
        "at k/150 s and the gaze/pupil samples cannot be placed on the iEEG clock from this file alone. Values near 2147483647 "
        "(the int32 maximum) are invalid samples. See README, Eye-tracker files.").format(100 * statistics.median(rat))
for f in sorted(glob.glob(os.path.join(ROOT, "sub-*/ses-*/ieeg/*_recording-eyetracker_physio.json"))):
    d = json.loads(open(f, encoding="utf-8").read())
    for c in d.get("Columns", []):
        if c in d and "Description" in d[c] and "not evenly spaced" not in d[c]["Description"]:
            d[c]["Description"] += NOTE
    wtext(f, json.dumps(d, indent=2, ensure_ascii=False) + "\n")

MARK = "## Eye-tracker files, coordinates and event rows (Oct 2026)"
rp = os.path.join(ROOT, "README.md"); r = open(rp, encoding="utf-8").read()
if MARK not in r:
    r = r.rstrip("\n") + f"""

{MARK}
**Eye-tracker files.** The `*_recording-eyetracker_physio.tsv.gz` files are not on a regular 150 Hz grid: per file, the number
of rows is {100 * min(rat):.0f}-{100 * max(rat):.0f} % (median {100 * statistics.median(rat):.0f} %) of 150 Hz x the iEEG run duration (all 100 files, Voyager Job,
`code/jfb1030_physio_nm000393.py`). The source gives no per-sample time for these rows, so row k is not at
k/150 s, and the gaze and pupil traces cannot be put on the iEEG clock from these files (an external review also found that
the gaze does not follow the cued saccades). In {nnear} files some values lie at or just below 2147483647, the int32 maximum;
treat them as invalid. Use these files for whole-run summaries only. `SamplingFrequency` 150 is the
nominal rate stated by the source.

**Electrode coordinates.** Rows at exactly (0, 0, 0) mark contacts without a position in the source ({", ".join(f"{k}: {a} of {b}" for k, (a, b) in zero.items())});
their x/y/z are now n/a. For {", ".join(far)} the source coordsystem says ACPC (mm), but most contacts lie more than 150 mm
from the origin ({", ".join(f"{k}: {a} of {b}, max {c:.0f} mm" for k, (a, b, c) in far.items())}), which is not possible in
ACPC millimetres; their `iEEGCoordinateSystem` is now `Other` (the source text is kept in the description). The frame of
those coordinates is not stated by the source; use them for contact order and grouping only.

**Event rows.** The source events.tsv files repeat many TTL markers: an unlabelled row (`trial_type` n/a) with the same
onset, sample and value as a labelled row. These {ndup} exact repeats were removed; the {nun} unlabelled
rows with no labelled twin are kept. sub-012 AP run-04 holds one `wordstart_17` row (value 177, 60 ms after a fixation
marker), a free-recall label in an anti-saccade run; it is kept as in the source.
"""
    wtext(rp, r)
print("changed files:", len(ch))
