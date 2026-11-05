# Receipt: three byte-identical run pairs; contact _10 rows at their shaft's _01 position

**Claim**: sub-012 FR run-01/run-02, sub-012 PAL run-01/run-02 and sub-017 SP run-01/run-02 are byte-identical; in
sub-017, sub-021 and sub-023 the `_10` row of every shaft with `_01` and `_10` both positioned (25 rows) has exactly the
`_01` row's x, y, z. The branch sets x/y/z of exactly these 25 rows to n/a and documents both points in the README.

**PR**: nemarDatasets/nm000393, branch `fix/duplicate-runs-contact-10`; receipt run on the change commit
046b32d4bc207d9ee4d6edf1bab31d1dbb74715c.

## Source
- NEMAR nm000393 `origin/main` 226b5bcec3dc35335a2aabc63c5968c3ad840047 (full copy with annexed content):
  - the git-annex pointers of all 100 `sub-*/ses-*/ieeg/*_ieeg.eeg` (keys only);
  - the content of the 6 `.eeg` and 6 `.vhdr` of the three pairs, each with sha256 = its git-annex key (table below);
  - git-tracked: the pairs' `_ieeg.json`, `_channels.tsv`, `_events.tsv`, `_recording-eyetracker_physio.json`, `.vmrk`,
    the `scans.tsv` of sub-012 and sub-017, the annex keys of the pairs' `_recording-eyetracker_physio.tsv.gz`, and all 16
    `*_electrodes.tsv` with their `*_coordsystem.json`.
- Text files are read from git at `origin/main` (`git show`) and at the branch head. No signal value is read.
- Per `code/b2osf_ieeg073_convert.py`, `electrodes.tsv` is copied from the source records; on main,
  `code/jfb1030_fix_nm000393.py` has set rows at exactly (0, 0, 0) to n/a. The OSF/mostwiedzy source records themselves
  were not read: which of the two rows of a pair is right is not stated in any file read here.

## Method
- (1) `.eeg` files grouped by git-annex key (SHA256E, the sha256 of the whole file). For each file of a shared key:
  sha256 of the content and size, compared with the key. Sidecars compared by git blob id. `.vmrk` and `.vhdr` compared
  after replacing the run label (`_run-01_`/`_run-02_`) in the file names they reference.
- (2) Rule, as added to item 2 of `code/jfb1030_fix_nm000393.py` and reimplemented here (`rule_rows`): a row named
  `<shaft>_10` whose x, y, z (none n/a) equal those of the `<shaft>_01` row, compared as written. The rule is applied to all
  16 `electrodes.tsv` at `origin/main`. Each file is then compared cell by cell with the branch head: same header, same
  rows in the same order. The changed cells must be exactly x/y/z of the rule rows, now n/a.
  - Main has already gone through the script's (0, 0, 0) step, so this also shows what a re-run of the edited script
    changes on main.
  - The new step runs after the script's distance check, so the coordsystem descriptions it writes are unchanged.
- (3) Every file in `git diff --name-only origin/main..HEAD` (code/receipts/ excluded) is accounted for: README added
  lines only; CHANGES one new entry; dataset_description.json only `Version` added; electrodes.tsv by (2).

## Result
```
python 3.12.15
data root HEAD (origin/main): 226b5bcec3dc35335a2aabc63c5968c3ad840047
branch checkout HEAD: 046b32d4bc207d9ee4d6edf1bab31d1dbb74715c
```

## (1) .eeg git-annex keys
100 .eeg files, 97 distinct keys, 3 keys held by more than one file

| file | bytes | sha256 | = git-annex key |
|---|---:|---|---|
| sub-012_ses-001_task-FR_run-01_ieeg.eeg | 30657718784 | 3408fdec68c3a53448aebdf6c1bc3f65384857590f53a792ad94f2b77401e848 | True |
| sub-012_ses-001_task-FR_run-02_ieeg.eeg | 30657718784 | 3408fdec68c3a53448aebdf6c1bc3f65384857590f53a792ad94f2b77401e848 | True |
| sub-012_ses-001_task-PAL_run-01_ieeg.eeg | 29952573440 | 0bee0a6729245bef2511e3bdc3bd6febffa0939e5ec726d64f3dd5374656ed99 | True |
| sub-012_ses-001_task-PAL_run-02_ieeg.eeg | 29952573440 | 0bee0a6729245bef2511e3bdc3bd6febffa0939e5ec726d64f3dd5374656ed99 | True |
| sub-017_ses-001_task-SP_run-01_ieeg.eeg | 2386169344 | 230fd1b32d8b6740d69bbaf3828cc7bf28481822c3f16f0ecae0bc210e65cc85 | True |
| sub-017_ses-001_task-SP_run-02_ieeg.eeg | 2386169344 | 230fd1b32d8b6740d69bbaf3828cc7bf28481822c3f16f0ecae0bc210e65cc85 | True |

| pair | _ieeg.json | _channels.tsv | _events.tsv | _recording-eyetracker_physio.json | .vmrk | .vhdr | scans.tsv acq_time | _recording-eyetracker_physio.tsv.gz annex key |
|---|---|---|---|---|---|---|---|---|
| sub-012_ses-001_task-FR_run-01 = run-02 | identical | identical | identical | identical | identical except run label | identical except run label (sha256 = annex key) | identical | different |
| sub-012_ses-001_task-PAL_run-01 = run-02 | identical | identical | identical | identical | identical except run label | identical except run label (sha256 = annex key) | identical | different |
| sub-017_ses-001_task-SP_run-01 = run-02 | identical | identical | identical | identical | identical except run label | identical except run label (sha256 = annex key) | identical | different |

bytes in the second copies: 62996461568

## (2) electrodes.tsv: rule (contact _10 at exactly its shaft's _01 x, y, z) vs branch
| file | iEEGCoordinateSystem | shafts with _01 and _10 positioned | _10 rows at _01 position | shafts | anatomy_structure differs | cells changed on branch | changed cells = x/y/z of those rows, now n/a |
|---|---|---:|---:|---|---:|---:|---|
| sub-002_ses-001_space-APC_electrodes.tsv | ACPC | 3 | 0 | - | 0 | 0 | True |
| sub-003_ses-001_space-APC_electrodes.tsv | ACPC | 8 | 0 | - | 0 | 0 | True |
| sub-005_ses-001_space-APC_electrodes.tsv | ACPC | 9 | 0 | - | 0 | 0 | True |
| sub-006_ses-001_space-APC_electrodes.tsv | ACPC | 10 | 0 | - | 0 | 0 | True |
| sub-007_ses-001_space-APC_electrodes.tsv | ACPC | 6 | 0 | - | 0 | 0 | True |
| sub-008_ses-001_space-APC_electrodes.tsv | ACPC | 8 | 0 | - | 0 | 0 | True |
| sub-009_ses-001_space-APC_electrodes.tsv | ACPC | 4 | 0 | - | 0 | 0 | True |
| sub-010_ses-001_space-APC_electrodes.tsv | ACPC | 8 | 0 | - | 0 | 0 | True |
| sub-011_ses-001_space-APC_electrodes.tsv | ACPC | 7 | 0 | - | 0 | 0 | True |
| sub-012_ses-001_space-APC_electrodes.tsv | ACPC | 7 | 0 | - | 0 | 0 | True |
| sub-017_ses-001_space-APC_electrodes.tsv | ACPC | 9 | 9 | RAB, RV, LAB, RO, RX, RY, RN, RLA, RLP | 8 | 27 | True |
| sub-019_ses-001_space-APC_electrodes.tsv | Other | 11 | 0 | - | 0 | 0 | True |
| sub-020_ses-001_space-APC_electrodes.tsv | Other | 11 | 0 | - | 0 | 0 | True |
| sub-021_ses-001_space-APC_electrodes.tsv | Other | 7 | 7 | RA, RK, RV, RO, RAO, RMO, RPO | 7 | 21 | True |
| sub-023_ses-001_space-APC_electrodes.tsv | Other | 9 | 9 | LA, LZ, LK, LV, LB, LC, LO, LX, LY | 8 | 27 | True |
| sub-024_ses-001_space-APC_electrodes.tsv | Other | 1 | 0 | - | 0 | 0 | True |

rule rows: 25 in 3 files

## (3) files changed on the branch (git diff --name-only, code/receipts/ excluded)
| file | lines added / removed | check | result |
|---|---|---|---|
| CHANGES | 6 / 0 | new file, one entry 1.0.0 2026-11-05 | True |
| README.md | 14 / 0 | added lines only | True |
| code/jfb1030_fix_nm000393.py | 10 / 1 | rule of (2) added to item 2 (reimplemented in rule_rows above) | True |
| dataset_description.json | 1 / 0 | only Version added (absent on main), 1.0.0 | True |
| sub-017/ses-001/ieeg/sub-017_ses-001_space-APC_electrodes.tsv | 9 / 9 | cell-level diff in (2) | True |
| sub-021/ses-001/ieeg/sub-021_ses-001_space-APC_electrodes.tsv | 7 / 7 | cell-level diff in (2) | True |
| sub-023/ses-001/ieeg/sub-023_ses-001_space-APC_electrodes.tsv | 9 / 9 | cell-level diff in (2) | True |

7 files changed; rule files not changed on the branch: 0

## Coverage
100 of 100 `.eeg` keys; 6 of 6 paired `.eeg` and 6 of 6 paired `.vhdr` hashed (sha256 = annex key); 3 of 3 pairs, all
sidecars listed; 16 of 16 `electrodes.tsv`, every row; 7 of 7 files changed on the branch.

## Reproduce
`uv run --no-project --python 3.12 python code/receipts/2026-11-05_duplicate-runs-contact-10.py <nm000393 root at origin/main, annexed content present> <checkout of this branch>`
(Slurm job 14603277, 2026-11-05, python 3.12.15, standard library only; root = full NEMAR copy at 226b5bc,
checkout = 046b32d.)
