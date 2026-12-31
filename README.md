[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000393-blue)](https://doi.org/10.82901/nemar.nm000393)

# Intracranial EEG with pupillometry during memory and eye-movement tasks

Stereo-EEG from epilepsy patients undergoing invasive monitoring (Mayo Clinic, Rochester MN, USA) performing a battery
of tasks with simultaneous gaze tracking and pupillometry: free recall (FR),
paired-associate learning (PAL), smooth pursuit (SP) and anti/pro-saccade (AP). This package reconstructs the
mostwiedzy.pl ("Bridge of Data", Gdansk University of Technology) collection "Invasive electrophysiological patient
recordings from the human brain during memory tasks with pupilometry" (records MC_002 ... MC_0024, one patient per record,
16 of its 17 records, license CC BY 4.0; see "License" and "Excluded source records" below) into one BIDS dataset: 16 subjects, 100 runs.

All 16 subjects were recorded at Mayo Clinic (participants.tsv and every `*_ieeg.json` InstitutionName). Wroclaw Medical University appears below only because the mostwiedzy "Ethical papers" field, copied verbatim under "Ethics approval", is identical on every record. The group's Brno (St. Anne's University Hospital) and Wroclaw recordings are a separate dataset, nm000576 (Cimbalnik et al. 2025, EBRAINS), which shares no patients or recordings with this one.

Data descriptor: Cimbalnik J. et al. (2022) Intracranial electrophysiological recordings from the human brain during memory
tasks with pupillometry. Scientific Data 9:6. https://doi.org/10.1038/s41597-021-01099-z (covers sub-003..sub-012).
Analysis code: https://gitlab.com/brainandmindlab/memory_encoding

## Recording (data descriptor)
iEEG at 32 kHz (Neuralynx amplifier) from depth electrodes (AdTech, PMT; 5-10 mm spacing), TTL-annotated task events,
i4tracking eye tracker (Medicton) at up to 150 Hz (gaze coordinates in px, pupil size in px^2), 24-inch screen 1680x1050 px,
viewing distance about 60 cm. Data were de-identified by the authors during conversion to MEF3.

## Conversion
- Source per run: MEF3 session (`*_ieeg.mefd`) plus BIDS sidecars. The source files are not part of this copy;
  participants.tsv gives the source record and DOI per subject.
- `*_ieeg.vhdr/.eeg/.vmrk`: all 32 kHz channels, stored as the original MEF integer codes with resolution = MEF units
  conversion factor (uV) of each channel; lossless (verified on random windows of every run). INT_16 where all codes fit.
- `*_recording-eyetracker_physio.tsv.gz/.json`: the 150 Hz eye-tracker channels (left/right pupil size and gaze, screen
  coordinates), values as decoded from MEF, StartTime 0 = first iEEG sample per the MEF time base.
- `*_scans.tsv` acq_time: year of the recording only, written as YYYY-01-01T00:00:00 (month, day and time of day not kept); no
  other dates.
- **Audio left out:** the microphone channel of the free-recall and paired-associate runs is not part of this copy.
  Event markers of the vocalisations (from the source events.tsv) are kept.
- events/channels/electrodes/coordsystem: from the source records (channels.tsv rows of the excluded audio channels dropped). `SamplingFrequency` and `RecordingDuration` in ieeg.json
  were filled from the MEF data (the source sidecars had -1 and 0). The institution postal field was dropped.
- participants.tsv: source record and DOI per subject; vision aids, interpupillary distance and psychiatric comorbidity from
  Table 1 of the data descriptor (sub-003..sub-012). Age and sex are not released by the source.

## Ethics approval
- mostwiedzy.pl records MC_002 ... MC_0024, field "Ethical papers" (identical on all 17 records), verbatim:
  > IRB 10390.007 (Mayo Clinic), KB 564/2019 (Medical University of Wroclaw)
- Cimbalnik et al. (2022) Sci Data 9:6, Methods, "Ethics declaration" (covers the Mayo Clinic patients), verbatim:
  > Data were collected from patients at Mayo Clinic in accordance with the research protocol approved by the local IRB (15-006530). Informed consent was obtained from each participant and all procedures were performed in accordance with the relevant guidelines and regulations approved by the Mayo Clinic IRB.

## Channel-level notes (from the conversion reports)
- `sub-006_ses-001_task-PAL_run-01`: 64 of 128 channels end early in the source (same start, same sample clock); the run is written up to the shortest channel (67543522 of 68735970 samples), so the last 37.3 s of the longer channels are not included.
- `sub-009_ses-001_task-PAL_run-02`: MEF channel LX_04 contains no samples in the source (listed in the source channels.tsv); not written and dropped from channels.tsv.
- `sub-009_ses-001_task-FR_run-02`: LX_04 ends early in the source (27752788 of 54238324 samples, 867.3 of 1694.9 s, same start); left out of this run (and its channels.tsv) so that all other channels keep their full length.
- `sub-021_ses-001_task-AP_run-01`: channels carry different MEF units conversion factors in the source; each channel keeps its own resolution in the .vhdr (lossless): 0.0122074 uV/code: 2 channels (RC_03, RC_04); 0.0305185 uV/code: 111 channels (RA_01, RA_10, RPO_12, RK_01, RK_02, RK_03, ...); 0.152593 uV/code: 15 channels (RB_04, RB_05, RB_06, RB_07, RB_08, RB_09, ...).
- `sub-021_ses-001_task-SP_run-01`: channels carry different MEF units conversion factors in the source; each channel keeps its own resolution in the .vhdr (lossless): 0.0122074 uV/code: 2 channels (RC_03, RC_04); 0.0305185 uV/code: 111 channels (RA_01, RA_10, RPO_12, RK_01, RK_02, RK_03, ...); 0.152593 uV/code: 15 channels (RB_04, RB_05, RB_06, RB_07, RB_08, RB_09, ...).

## License
This dataset is shared under CC BY 4.0 (`LICENSE`). On 2026-12-21 the License field on the mostwiedzy.pl page of each of
the 16 source records read "CC BY Attribution", with a link to https://creativecommons.org/licenses/by/4.0. DataCite
lists no license for these records. Source record of each subject:

- sub-002: https://doi.org/10.34808/5jn0-ay82
- sub-003: https://doi.org/10.34808/gt4x-vp55
- sub-005: https://doi.org/10.34808/927n-k894
- sub-006: https://doi.org/10.34808/9f64-hj06
- sub-007: https://doi.org/10.34808/swvv-xy65
- sub-008: https://doi.org/10.34808/vwen-sc09
- sub-009: https://doi.org/10.34808/dcb2-f051
- sub-010: https://doi.org/10.34808/3dbw-w139
- sub-011: https://doi.org/10.34808/hf2p-8j17
- sub-012: https://doi.org/10.34808/1f05-ec69
- sub-017: https://doi.org/10.34808/vebc-sp72
- sub-019: https://doi.org/10.34808/jqdt-6g23
- sub-020: https://doi.org/10.34808/dy4m-1k48
- sub-021: https://doi.org/10.34808/yc7d-bc55
- sub-023: https://doi.org/10.34808/dbza-ff02
- sub-024: https://doi.org/10.34808/tnh7-qp05

## Excluded source records
- MC_004_vjt9-vk46 (doi:10.34808/vjt9-vk46): the published ieeg.zip (25.8 GB, S3 ETag 466fb19ffc08bd2d511cff17553dc934-52) is truncated at the source. Its zip64 end-of-central-directory records point exactly 536870912 bytes (one 512 MiB upload part) beyond the end of the file; 70 of its 5436 members lie in the missing block and the archive cannot be opened as a whole. Two independent downloads were byte-identical and match the published ETag, so the damage is in the deposited file, not in our copy. The record (sub-004) is left out; it can be added if the depositors replace the file.

## Saturated channels and events after the end (fixed 17 Oct 2026)

Channels that sit on the 16-bit limit of the Neuralynx export (±1000 µV) for more than 20 % of the data (40 windows of 5 s per run) are now `status=bad` in channels.tsv, with the measured fraction in `status_description`. Values are unchanged.

- `sub-003_ses-001_task-AP_run-01_ieeg.vhdr`: 64 channels
- `sub-003_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-003_ses-001_task-FR_run-02_ieeg.vhdr`: 64 channels
- `sub-003_ses-001_task-SP_run-01_ieeg.vhdr`: 64 channels
- `sub-005_ses-001_task-AP_run-01_ieeg.vhdr`: 1 channels
- `sub-005_ses-001_task-AP_run-02_ieeg.vhdr`: 5 channels
- `sub-005_ses-001_task-AP_run-03_ieeg.vhdr`: 4 channels
- `sub-005_ses-001_task-AP_run-04_ieeg.vhdr`: 3 channels
- `sub-005_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-005_ses-001_task-FR_run-02_ieeg.vhdr`: 5 channels
- `sub-005_ses-001_task-FR_run-03_ieeg.vhdr`: 6 channels
- `sub-005_ses-001_task-FR_run-04_ieeg.vhdr`: 3 channels
- `sub-005_ses-001_task-PAL_run-01_ieeg.vhdr`: 1 channels
- `sub-005_ses-001_task-PAL_run-02_ieeg.vhdr`: 5 channels
- `sub-005_ses-001_task-PAL_run-03_ieeg.vhdr`: 4 channels
- `sub-005_ses-001_task-PAL_run-04_ieeg.vhdr`: 3 channels
- `sub-005_ses-001_task-SP_run-01_ieeg.vhdr`: 1 channels
- `sub-005_ses-001_task-SP_run-02_ieeg.vhdr`: 5 channels
- `sub-005_ses-001_task-SP_run-03_ieeg.vhdr`: 6 channels
- `sub-005_ses-001_task-SP_run-04_ieeg.vhdr`: 3 channels
- `sub-006_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-006_ses-001_task-PAL_run-01_ieeg.vhdr`: 1 channels
- `sub-007_ses-001_task-AP_run-01_ieeg.vhdr`: 1 channels
- `sub-007_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-007_ses-001_task-PAL_run-01_ieeg.vhdr`: 1 channels
- `sub-007_ses-001_task-SP_run-01_ieeg.vhdr`: 1 channels
- `sub-008_ses-001_task-SP_run-01_ieeg.vhdr`: 1 channels
- `sub-009_ses-001_task-PAL_run-01_ieeg.vhdr`: 70 channels
- `sub-010_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-010_ses-001_task-SP_run-01_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-AP_run-01_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-AP_run-02_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-FR_run-01_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-FR_run-02_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-PAL_run-01_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-PAL_run-02_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-SP_run-01_ieeg.vhdr`: 1 channels
- `sub-011_ses-001_task-SP_run-02_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-AP_run-01_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-AP_run-03_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-AP_run-04_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-FR_run-01_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-FR_run-02_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-FR_run-03_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-FR_run-04_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-PAL_run-01_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-PAL_run-02_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-PAL_run-03_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-PAL_run-04_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-SP_run-01_ieeg.vhdr`: 12 channels
- `sub-012_ses-001_task-SP_run-03_ieeg.vhdr`: 1 channels
- `sub-012_ses-001_task-SP_run-04_ieeg.vhdr`: 1 channels
- `sub-017_ses-001_task-AP_run-01_ieeg.vhdr`: 40 channels
- `sub-017_ses-001_task-AP_run-02_ieeg.vhdr`: 45 channels
- `sub-017_ses-001_task-FR_run-01_ieeg.vhdr`: 41 channels
- `sub-017_ses-001_task-FR_run-02_ieeg.vhdr`: 45 channels
- `sub-017_ses-001_task-PAL_run-01_ieeg.vhdr`: 40 channels
- `sub-017_ses-001_task-PAL_run-02_ieeg.vhdr`: 45 channels
- `sub-017_ses-001_task-SP_run-01_ieeg.vhdr`: 40 channels
- `sub-017_ses-001_task-SP_run-02_ieeg.vhdr`: 40 channels
- `sub-017_ses-001_task-SP_run-03_ieeg.vhdr`: 45 channels
- `sub-019_ses-001_task-AP_run-01_ieeg.vhdr`: 4 channels
- `sub-019_ses-001_task-FR_run-01_ieeg.vhdr`: 4 channels
- `sub-019_ses-001_task-PAL_run-01_ieeg.vhdr`: 4 channels
- `sub-019_ses-001_task-SP_run-01_ieeg.vhdr`: 4 channels
- `sub-020_ses-001_task-AP_run-01_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-AP_run-02_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-FR_run-01_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-FR_run-02_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-PAL_run-01_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-PAL_run-02_ieeg.vhdr`: 2 channels
- `sub-020_ses-001_task-SP_run-01_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-AP_run-01_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-AP_run-02_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-AP_run-03_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-FR_run-01_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-FR_run-02_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-FR_run-03_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-PAL_run-01_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-PAL_run-02_ieeg.vhdr`: 4 channels
- `sub-023_ses-001_task-PAL_run-03_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-SP_run-01_ieeg.vhdr`: 6 channels
- `sub-023_ses-001_task-SP_run-02_ieeg.vhdr`: 2 channels
- `sub-023_ses-001_task-SP_run-03_ieeg.vhdr`: 2 channels

Events that start after the end of the data were removed from events.tsv (they cannot be placed in the signal):

- `sub-003_ses-001_task-AP_run-01_events.tsv`: 43 events removed (onsets up to 537.712941 s; data end 469.911 s), 0 durations trimmed
- `sub-006_ses-001_task-PAL_run-01_events.tsv`: 2 events removed (onsets up to 2114.06901 s; data end 2110.735 s), 1 durations trimmed

## Eye-tracker files, coordinates and event rows (Oct 2026)
**Eye-tracker files.** The `*_recording-eyetracker_physio.tsv.gz` files are not on a regular 150 Hz grid: per file, the number
of rows is 7-104 % (median 65 %) of 150 Hz x the iEEG run duration (all 100 files, batch run,
`code/physio_nm000393.py`). The source gives no per-sample time for these rows, so row k is not at
k/150 s, and the gaze and pupil traces cannot be put on the iEEG clock from these files (an external review also found that
the gaze does not follow the cued saccades). In 23 files some values lie at or just below 2147483647, the int32 maximum;
treat them as invalid. Use these files for whole-run summaries only. `SamplingFrequency` 150 is the
nominal rate stated by the source.

**Electrode coordinates.** Rows at exactly (0, 0, 0) mark contacts without a position in the source (sub-003: 4 of 128, sub-005: 7 of 128, sub-006: 1 of 128, sub-007: 41 of 128, sub-008: 5 of 128, sub-009: 11 of 70, sub-010: 3 of 118, sub-011: 27 of 128, sub-012: 15 of 128, sub-017: 20 of 128, sub-021: 44 of 144, sub-023: 9 of 128);
their x/y/z are now n/a. For sub-019, sub-020, sub-021, sub-023, sub-024 the source coordsystem says ACPC (mm), but most contacts lie more than 150 mm
from the origin (sub-019: 134 of 161, max 204 mm, sub-020: 161 of 161, max 268 mm, sub-021: 100 of 100, max 246 mm, sub-023: 119 of 119, max 496 mm, sub-024: 42 of 42, max 207 mm), which is not possible in
ACPC millimetres; their `iEEGCoordinateSystem` is now `Other` (the source text is kept in the description). The frame of
those coordinates is not stated by the source; use them for contact order and grouping only.

**Event rows.** The source events.tsv files repeat many TTL markers: an unlabelled row (`trial_type` n/a) with the same
onset, sample and value as a labelled row. These 13932 exact repeats were removed; the 13687 unlabelled
rows with no labelled twin are kept. sub-012 AP run-04 holds one `wordstart_17` row (value 177, 60 ms after a fixation
marker), a free-recall label in an anti-saccade run; it is kept as in the source.

## Known issues (Nov 2026)
- Three pairs of runs are byte-identical: `sub-012_ses-001_task-FR` run-01 = run-02, `sub-012_ses-001_task-PAL` run-01 =
  run-02 and `sub-017_ses-001_task-SP` run-01 = run-02. In each pair the two `.eeg` files have the same git-annex key
  (SHA256E, the sha256 of the whole file), `_ieeg.json`, `_channels.tsv`, `_events.tsv`, `_recording-eyetracker_physio.json`
  and the `scans.tsv` `acq_time` are identical, and `.vhdr`/`.vmrk` differ only in the file names they reference; only the
  eye-tracker `_physio.tsv.gz` files differ. Count each pair as one iEEG recording when pooling. Both runs are kept as
  converted (the run names come from the source session directories).
- In sub-017, sub-021 and sub-023, the `_10` contact of every shaft with both contacts positioned (9, 7 and 9 shafts, 25
  rows) had exactly the x, y and z of the shaft's `_01` contact in `electrodes.tsv`, while `anatomy_structure` differs in
  23 of these 25 pairs. Two contacts of one shaft cannot share a position, and none of the files read for this check (this
  dataset's `electrodes.tsv`, `coordsystem.json`, README and `code/`) says which row is right, so the x/y/z of the 25 `_10`
  rows are n/a (`code/fix_nm000393.py`); their other columns are as released.
- Receipt for both points: `code/receipts/2026-11-05_duplicate-runs-contact-10.md`.
