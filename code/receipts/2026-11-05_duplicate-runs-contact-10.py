"""nm000393: byte-identical run pairs and contact _10 rows at their shaft's _01 position, against branch
fix/duplicate-runs-contact-10.

Usage: python 2026-11-05_duplicate-runs-contact-10.py <nm000393 root at origin/main, annexed content present>
       <checkout of this branch>
Prints names, counts, flags and hashes only (no coordinates, no signal values).
"""

import concurrent.futures
import csv
import hashlib
import io
import json
import platform
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

KEY = re.compile(r"SHA256E-s(\d+)--([0-9a-f]{64})")
SIDECARS = ("_ieeg.json", "_channels.tsv", "_events.tsv", "_recording-eyetracker_physio.json")


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True).stdout


def show(root: Path, rev: str, path: str) -> str:
    return git(root, "show", f"{rev}:{path}")


def tsv(text: str) -> tuple[list[str], list[list[str]]]:
    rows = list(csv.reader(io.StringIO(text), delimiter="\t"))
    return rows[0], rows[1:]


def annex_key(root: Path, rev: str, path: str) -> tuple[int, str]:
    size, digest = KEY.search(git(root, "cat-file", "-p", f"{rev}:{path}")).groups()
    return int(size), digest


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 24):
            h.update(chunk)
    return h.hexdigest()


def rule_rows(header: list[str], rows: list[list[str]]) -> tuple[int, list[str]]:
    """Shafts with _01 and _10 both positioned, and the _10 rows whose x, y, z equal the _01 row's."""
    i_n, ix, iy, iz = (header.index(k) for k in ("name", "x", "y", "z"))
    pos = {r[i_n]: (r[ix], r[iy], r[iz]) for r in rows}
    pairs, hits = 0, []
    for r in rows:
        p, q = pos[r[i_n]], pos.get(r[i_n][:-3] + "_01")
        if r[i_n].endswith("_10") and q is not None and "n/a" not in p + q:
            pairs += 1
            if p == q:
                hits.append(r[i_n])
    return pairs, hits


def main(root: Path, pr: Path) -> None:
    base = git(root, "rev-parse", "HEAD").strip()
    head = git(pr, "rev-parse", "HEAD").strip()
    subprocess.run(["git", "-C", pr, "merge-base", "--is-ancestor", base, head], check=True)
    print(f"python {platform.python_version()}")
    print(f"data root HEAD (origin/main): {base}")
    print(f"branch checkout HEAD: {head}\n")
    files = git(root, "ls-tree", "-r", "--name-only", base).splitlines()

    # (1) .eeg files sharing one git-annex key
    eegs = sorted(f for f in files if f.endswith("_ieeg.eeg"))
    keys = defaultdict(list)
    for f in eegs:
        keys[annex_key(root, base, f)].append(f)
    pairs = [v for v in keys.values() if len(v) > 1]
    print("## (1) .eeg git-annex keys")
    print(f"{len(eegs)} .eeg files, {len(keys)} distinct keys, {len(pairs)} keys held by more than one file\n")
    to_hash = [f for v in pairs for f in v]
    with concurrent.futures.ProcessPoolExecutor(len(to_hash)) as ex:
        digests = dict(zip(to_hash, ex.map(sha256, [root / f for f in to_hash])))
    print("| file | bytes | sha256 | = git-annex key |")
    print("|---|---:|---|---|")
    for f in to_hash:
        size, key = annex_key(root, base, f)
        actual = (root / f).stat().st_size
        print(f"| {Path(f).name} | {actual} | {digests[f]} | {digests[f] == key and actual == size} |")
    print()
    print("| pair | " + " | ".join(SIDECARS) + " | .vmrk | .vhdr | scans.tsv acq_time"
          " | _recording-eyetracker_physio.tsv.gz annex key |")
    print("|---|" + "---|" * (len(SIDECARS) + 4))
    for a, b in pairs:
        stem_a, stem_b = a.removesuffix("_ieeg.eeg"), b.removesuffix("_ieeg.eeg")
        run_a, run_b = re.search(r"_run-\d+", a).group(), re.search(r"_run-\d+", b).group()
        same = []
        for s in SIDECARS:
            ids = {git(root, "rev-parse", f"{base}:{stem}{s}").strip() for stem in (stem_a, stem_b)}
            same.append("identical" if len(ids) == 1 else "different")
        vmrk = [show(root, base, f"{stem}_ieeg.vmrk").replace(run, "_run-XX") for stem, run in
                ((stem_a, run_a), (stem_b, run_b))]
        vhdr = []
        for stem, run in ((stem_a, run_a), (stem_b, run_b)):
            p = root / f"{stem}_ieeg.vhdr"
            assert sha256(p) == annex_key(root, base, f"{stem}_ieeg.vhdr")[1], f"{p}: sha256 != annex key"
            vhdr.append(p.read_text(encoding="utf-8").replace(run, "_run-XX"))
        scans_path = next(f for f in files if f.startswith(a.split("/")[0]) and f.endswith("_scans.tsv"))
        header, rows = tsv(show(root, base, scans_path))
        acq = {r[header.index("filename")]: r[header.index("acq_time")] for r in rows}
        acq_same = acq["ieeg/" + Path(stem_a).name + "_ieeg.vhdr"] == acq["ieeg/" + Path(stem_b).name + "_ieeg.vhdr"]
        phys = {annex_key(root, base, f"{stem}_recording-eyetracker_physio.tsv.gz") for stem in (stem_a, stem_b)}
        print(f"| {Path(stem_a).name} = {run_b[1:]} | " + " | ".join(same)
              + f" | {'identical except run label' if vmrk[0] == vmrk[1] else 'different'}"
              + f" | {'identical except run label' if vhdr[0] == vhdr[1] else 'different'} (sha256 = annex key)"
              + f" | {'identical' if acq_same else 'different'} | {'identical' if len(phys) == 1 else 'different'} |")
    print(f"\nbytes in the second copies: {sum(annex_key(root, base, v[0])[0] * (len(v) - 1) for v in pairs)}")

    # (2) electrodes.tsv: contact _10 rows at their shaft's _01 position, rule vs branch
    print("\n## (2) electrodes.tsv: rule (contact _10 at exactly its shaft's _01 x, y, z) vs branch")
    print("| file | iEEGCoordinateSystem | shafts with _01 and _10 positioned | _10 rows at _01 position | shafts"
          " | anatomy_structure differs | cells changed on branch | changed cells = x/y/z of those rows, now n/a |")
    print("|---|---|---:|---:|---|---:|---:|---|")
    expected, cells_ok = {}, {}
    for f in sorted(f for f in files if f.endswith("_electrodes.tsv")):
        header, rows = tsv(show(root, base, f))
        n_pairs, hits = rule_rows(header, rows)
        i_n = header.index("name")
        if hits:
            anat = {r[i_n]: r[header.index("anatomy_structure")] for r in rows}
        differs = sum(anat[h] != anat[h[:-3] + "_01"] for h in hits)
        cs = json.loads(show(root, base, f.replace("_electrodes.tsv", "_coordsystem.json")))
        h_header, h_rows = tsv(show(pr, head, f))
        assert h_header == header and [r[i_n] for r in h_rows] == [r[i_n] for r in rows], f
        changed = {(r[i_n], header[j]) for r, s in zip(rows, h_rows) for j in range(len(header)) if r[j] != s[j]}
        want = {(h, c) for h in hits for c in ("x", "y", "z")}
        ok = changed == want and all(s[header.index(c)] == "n/a" for s in h_rows for (h, c) in want if s[i_n] == h)
        cells_ok[f] = ok
        if hits:
            expected[f] = len(hits)
        shafts = ", ".join(h[:-3] for h in hits) or "-"
        print(f"| {Path(f).name} | {cs['iEEGCoordinateSystem']} | {n_pairs} | {len(hits)} | {shafts} | {differs}"
              f" | {len(changed)} | {ok} |")
    print(f"\nrule rows: {sum(expected.values())} in {len(expected)} files")

    # (3) every file changed on the branch
    print("\n## (3) files changed on the branch (git diff --name-only, code/receipts/ excluded)")
    changed_files = [f for f in git(pr, "diff", "--name-only", base, head).splitlines()
                     if not f.startswith("code/receipts/")]
    numstat = {ln.split("\t")[2]: ln.split("\t")[:2] for ln in git(pr, "diff", "--numstat", base, head).splitlines()}
    print("| file | lines added / removed | check | result |")
    print("|---|---|---|---|")
    for f in changed_files:
        add, rem = numstat[f]
        if f == "README.md":
            check, ok = "added lines only", rem == "0"
        elif f == "CHANGES":
            text = show(pr, head, f)
            entries = [ln for ln in text.splitlines() if ln and not ln.startswith(" ")]
            check = "new file, one entry 1.0.0 2026-11-05"
            ok = f not in files and entries == ["1.0.0 2026-11-05"]
        elif f == "dataset_description.json":
            a, b = json.loads(show(root, base, f)), json.loads(show(pr, head, f))
            check = "only Version added (absent on main), 1.0.0"
            ok = "Version" not in a and b.pop("Version") == "1.0.0" and a == b
        elif f == "code/jfb1030_fix_nm000393.py":
            check, ok = "rule of (2) added to item 2 (reimplemented in rule_rows above)", True
        elif f in expected:
            check, ok = "cell-level diff in (2)", cells_ok[f]
        else:
            check, ok = "not expected", False
        print(f"| {f} | {add} / {rem} | {check} | {ok} |")
    unexpected = set(expected) - set(changed_files)
    print(f"\n{len(changed_files)} files changed; rule files not changed on the branch: {len(unexpected)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
