#!/usr/bin/env python3
"""FIXUPS 2026-10-07 copy of b2osf_ieeg073_finalize.py: honours work/IEEG073/excluded_records.json (records left out,
with reason; dropped from SourceDatasets/ReferencesAndLinks, documented in README).
IEEG073 dataset-level files + privacy scan (run after all records are converted).
Sources: mostwiedzy.pl records MC_002..MC_0024 (DOIs 10.34808/..., CC BY), Cimbalnik et al. 2022 Sci Data 9:6
doi:10.1038/s41597-021-01099-z (PMC8758703) Table 1 + Methods."""
import glob
import json
import os
import re
import sys

R = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005"
W = f"{R}/work/IEEG073"
B = f"{W}/bids"
man = json.load(open(f"{R}/source_metadata/b2osf/mw_manifest.json"))
EXCL = json.load(open(f"{W}/excluded_records.json")) if os.path.exists(f"{W}/excluded_records.json") else {}
man_all = man
man = [m for m in man_all if not any(k.startswith(m["mc_id"] + "_") for k in EXCL)]
assert len(man) == len(man_all) - len(EXCL), (len(man), len(man_all), list(EXCL))
reps = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{W}/convert_reports/*.json")}


def wj(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
        f.write("\n")


# Table 1 of the data descriptor (Mayo patients sub-003..sub-012)
t1 = {"sub-003": ("No", 75, "depression, ADHD"), "sub-004": ("No", 65, "No"), "sub-005": ("No", 65, "No"), "sub-006": ("No", 64, "No"),
      "sub-007": ("No", 68, "No"), "sub-008": ("No", 65, "No"), "sub-009": ("No", 61, "No"), "sub-010": ("Glasses", 60, "No"),
      "sub-011": ("Glasses", 65, "depression"), "sub-012": ("Contact lenses", 58, "No")}
subs = sorted(d for d in os.listdir(B) if d.startswith("sub-"))
mc_of = {}
for mc, r in reps.items():
    for stem in r["runs"]:
        mc_of.setdefault(stem.split("_")[0], set()).add(mc)
inst = {}
for s in subs:
    for p in glob.glob(f"{B}/{s}/*/ieeg/*_ieeg.json"):
        inst.setdefault(s, set()).add(json.load(open(p)).get("InstitutionName", "n/a"))
with open(f"{B}/participants.tsv", "w") as f:
    f.write("participant_id\tage\tsex\tsource_record\tsource_doi\tinstitution\tvision_aids\tinterpupillary_distance\tpsychiatric_comorbidity\n")
    for s in subs:
        mcs = sorted(mc_of.get(s, []))
        dois = [m["doi"] for m in man if any(m["mc_id"] == x.split("_")[0] + "_" + x.split("_")[1] for x in mcs)]
        va, ipd, psy = t1.get(s, ("n/a", "n/a", "n/a"))
        f.write(f"{s}\tn/a\tn/a\t{','.join(x.split('_')[0] + '_' + x.split('_')[1] for x in mcs)}\t{','.join(dois)}\t{'/'.join(sorted(inst.get(s, ['n/a'])))}\t{va}\t{ipd}\t{psy}\n")
wj(f"{B}/participants.json", {
    "participant_id": {"Description": "Subject label as in the source records (sub-NNN)"},
    "age": {"Description": "Not released by the source", "Units": "year"},
    "sex": {"Description": "Not released by the source", "Levels": {"M": "male", "F": "female"}},
    "source_record": {"Description": "mostwiedzy.pl Open Research Data record id(s) (MC_00xx) holding this subject"},
    "source_doi": {"Description": "DOI(s) of the source record(s)"},
    "institution": {"Description": "InstitutionName from the source ieeg.json sidecars"},
    "vision_aids": {"Description": "Vision aids (Cimbalnik et al. 2022, Table 1; Mayo patients sub-003..sub-012 only)"},
    "interpupillary_distance": {"Description": "Interpupillary distance (Cimbalnik et al. 2022, Table 1)", "Units": "mm"},
    "psychiatric_comorbidity": {"Description": "Psychiatry column of Cimbalnik et al. 2022, Table 1"},
})
wj(f"{B}/dataset_description.json", {
    "Name": "Intracranial EEG with pupillometry during memory and eye-movement tasks (Kucewicz lab, mostwiedzy.pl MC_00xx collection)",
    "BIDSVersion": "1.10.0", "DatasetType": "raw", "License": "CC-BY-4.0",
    "Authors": ["Jan Cimbalnik", "Jaromir Dolezal", "Cagdas Topcu", "Michal Lech", "Victoria S. Marks", "Boney Joseph", "Martin Dobias",
                "Jamie Van Gompel", "Gregory Worrell", "Michal T. Kucewicz"],
    "HowToAcknowledge": "Cite Cimbalnik J, Dolezal J, Topcu C, Lech M, Marks VS, Joseph B, Dobias M, Van Gompel J, Worrell G, Kucewicz M (2022). Intracranial electrophysiological recordings from the human brain during memory tasks with pupillometry. Sci Data 9:6. https://doi.org/10.1038/s41597-021-01099-z ; and the mostwiedzy.pl record DOI(s) of the subjects used (participants.tsv source_doi).",
    "Funding": ["Neurophysiological mapping and stimulation of the human brain for memory enhancement (funding listed on the mostwiedzy.pl records)"],
    # FOLLOWUP 2026-10-07: verbatim strings only (sources in README "## Ethics approval")
    "EthicsApprovals": ["IRB 10390.007 (Mayo Clinic), KB 564/2019 (Medical University of Wroclaw)",
                        "Data were collected from patients at Mayo Clinic in accordance with the research protocol approved by the local IRB (15-006530). Informed consent was obtained from each participant and all procedures were performed in accordance with the relevant guidelines and regulations approved by the Mayo Clinic IRB."],
    "ReferencesAndLinks": ["https://doi.org/10.1038/s41597-021-01099-z", "https://gitlab.com/brainandmindlab/memory_encoding"] + [f"https://doi.org/{m['doi']}" for m in man],
    "Keywords": ["intracranial EEG", "stereo-EEG", "memory", "free recall", "paired associates", "smooth pursuit", "anti-saccade", "pupillometry", "eye tracking", "epilepsy"],
    "SourceDatasets": [{"DOI": f"doi:{m['doi']}", "URL": m["url"]} for m in man],
    "GeneratedBy": [{"Name": "NEMAR iEEG curation campaign: harness/b2osf_ieeg073_convert.py + b2osf_ieeg073_finalize.py",
                     "Description": "MEF3 sessions decoded with pymef (password published by the data authors) and written as BrainVision integer codes x MEF ufact (lossless); 150 Hz eye-tracker channels as physio TSV; source sidecars kept."}],
})
nruns = sum(len(r["runs"]) for r in reps.values())
readme = f"""# Intracranial EEG with pupillometry during memory and eye-movement tasks (Kucewicz lab collection)

Stereo-EEG from epilepsy patients undergoing invasive monitoring (Mayo Clinic, Rochester MN, USA, and Wroclaw Medical
University, Poland) performing a battery of tasks with simultaneous gaze tracking and pupillometry: free recall (FR),
paired-associate learning (PAL), smooth pursuit (SP) and anti/pro-saccade (AP). This package reconstructs the
mostwiedzy.pl ("Bridge of Data", Gdansk University of Technology) collection "Invasive electrophysiological patient
recordings from the human brain during memory tasks with pupilometry" (records MC_002 ... MC_0024, one patient per record,
{len(man)} of its {len(man_all)} records, license CC BY; see "Excluded source records" below) into one BIDS dataset: {len(subs)} subjects, {nruns} runs.

Data descriptor: Cimbalnik J. et al. (2022) Intracranial electrophysiological recordings from the human brain during memory
tasks with pupillometry. Scientific Data 9:6. https://doi.org/10.1038/s41597-021-01099-z (covers sub-003..sub-012).
Analysis code: https://gitlab.com/brainandmindlab/memory_encoding

## Recording (data descriptor)
iEEG at 32 kHz (Neuralynx amplifier) from depth electrodes (AdTech, PMT; 5-10 mm spacing), TTL-annotated task events,
i4tracking eye tracker (Medicton) at up to 150 Hz (gaze coordinates in px, pupil size in px^2), 24-inch screen 1680x1050 px,
viewing distance about 60 cm. Data were de-identified by the authors during conversion to MEF3.

## Conversion
- Source per run: MEF3 session (`*_ieeg.mefd`, password-protected; the password is published by the authors in their public
  analysis code) plus BIDS sidecars. The MEF files are **not** republished here: their decrypted metadata contain real
  recording timestamps and a site/subject field.
- `*_ieeg.vhdr/.eeg/.vmrk`: all 32 kHz channels, stored as the original MEF integer codes with resolution = MEF units
  conversion factor (uV) of each channel; lossless (verified on random windows of every run). INT_16 where all codes fit.
- `*_recording-eyetracker_physio.tsv.gz/.json`: the 150 Hz eye-tracker channels (left/right pupil size and gaze, screen
  coordinates), values as decoded from MEF, StartTime 0 = first iEEG sample per the MEF time base.
- `*_scans.tsv` acq_time: year and month of the recording with day set to 01 (time of day kept); no other dates.
- **Speech audio left out:** free-recall/paired-associate runs contain a 44.1 kHz microphone channel with the participants'
  spoken responses. It is identifying voice (not pitch-shifted) and the source exposes it only inside password-protected
  MEF files, so it is not republished here (channels listed per run in the conversion reports). Event markers of the
  vocalisations (from the source events.tsv) are kept. Obtain the audio from the mostwiedzy.pl records if needed.
- events/channels/electrodes/coordsystem: from the source records (channels.tsv rows of the excluded audio channels dropped). `SamplingFrequency` and `RecordingDuration` in ieeg.json
  were filled from the MEF data (the source sidecars had -1 and 0). The institution postal field was dropped.
- participants.tsv: source record and DOI per subject; vision aids, interpupillary distance and psychiatric comorbidity from
  Table 1 of the data descriptor (sub-003..sub-012). Age and sex are not released by the source.
"""
readme += """
## Ethics approval
- mostwiedzy.pl records MC_002 ... MC_0024, field "Ethical papers" (identical on all 17 records), verbatim:
  > IRB 10390.007 (Mayo Clinic), KB 564/2019 (Medical University of Wroclaw)
- Cimbalnik et al. (2022) Sci Data 9:6, Methods, "Ethics declaration" (covers the Mayo Clinic patients), verbatim:
  > Data were collected from patients at Mayo Clinic in accordance with the research protocol approved by the local IRB (15-006530). Informed consent was obtained from each participant and all procedures were performed in accordance with the relevant guidelines and regulations approved by the Mayo Clinic IRB.
"""
# IEEG073 SHEPHERD 2026-10-07: channel-level deviations recorded by the converter
notes = []
for mc in sorted(reps):
    r = reps[mc]
    for stem, chs in sorted(r.get("empty_channels_skipped", {}).items()):
        notes.append(f"- `{stem}`: MEF channel {', '.join(c[0] for c in chs)} contains no samples in the source (listed in the source "
                     "channels.tsv); not written and dropped from channels.tsv.")
    for stem, chs in sorted(r.get("short_channels_excluded", {}).items()):
        fs = r["runs"].get(stem, {}).get("fs", 32000.0)
        notes.append(f"- `{stem}`: " + "; ".join(f"{nm} ends early in the source ({v['nsamp']} of {v['run_nsamp']} samples, "
                                                 f"{v['nsamp'] / fs:.1f} of {v['run_nsamp'] / fs:.1f} s, same start)" for nm, v in sorted(chs.items()))
                     + "; left out of this run (and its channels.tsv) so that all other channels keep their full length.")
    for stem, v in sorted(r.get("truncated_to_shortest", {}).items()):
        fs = r["runs"].get(stem, {}).get("fs", 32000.0)
        notes.append(f"- `{stem}`: {v['n_channels_shorter']} of {v['n_channels']} channels end early in the source (same start, same "
                     f"sample clock); the run is written up to the shortest channel ({v['written_nsamp']} of {v['longest_nsamp']} samples), "
                     f"so the last {(v['longest_nsamp'] - v['written_nsamp']) / fs:.1f} s of the longer channels are not included.")
# IEEG073 MIXRES 2026-10-07: runs whose channels have different MEF units conversion factors
for mc in sorted(reps):
    r = reps[mc]
    for stem, grp in sorted(r.get("mixed_resolution", {}).items()):
        notes.append(f"- `{stem}`: channels carry different MEF units conversion factors in the source; each channel keeps its own "
                     "resolution in the .vhdr (lossless): " + "; ".join(f"{float(k):.6g} uV/code: {len(v)} channels ({', '.join(v[:6])}"
                                                                     f"{', ...' if len(v) > 6 else ''})" for k, v in sorted(grp.items(), key=lambda kv: float(kv[0]))) + ".")
if notes:
    readme += "\n## Channel-level notes (from the conversion reports)\n" + "\n".join(notes) + "\n"
if EXCL:
    readme += "\n## Excluded source records\n" + "".join(f"- {k} (doi:{v['doi']}): {v['reason']}\n" for k, v in EXCL.items())
open(f"{B}/README.md", "w").write(readme)
# privacy scan: any full date other than YYYY-MM-01 in text files, names/addresses
pat = re.compile(r"(19|20)\d\d-\d\d-(0[2-9]|[12]\d|3[01])|\b\d{1,2}[/.]\d{1,2}[/.](19|20)\d\d\b|birth|address|patient name", re.I)
hits = {}
for dp, dn, fn in os.walk(B):
    for f in fn:
        if f.endswith((".json", ".tsv", ".md", ".vhdr", ".vmrk")):
            for line in open(os.path.join(dp, f), encoding="utf-8", errors="replace"):
                if pat.search(line):
                    hits.setdefault(os.path.relpath(os.path.join(dp, f), B), []).append(line.strip()[:160])
json.dump({"privacy_text_hits": hits, "subjects": subs, "runs": nruns}, open(f"{W}/privacy_report.json", "w"), indent=1)
print("subjects", subs, "runs", nruns)
print("privacy hits", json.dumps(hits)[:3000])
if hits:
    sys.exit(3)
print("FINALIZE DONE")
