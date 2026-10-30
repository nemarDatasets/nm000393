#!/usr/bin/env python3
"""IEEG073 Kucewicz/Cimbalnik memory tasks + pupillometry (mostwiedzy MC_00xx, CC BY): one MC record -> BIDS subject.

usage: b2osf_ieeg073_convert.py <MC_dir_name>   e.g. MC_002_5jn0-ay82
Source: per record ieeg/ (BIDS-like: *_ieeg.mefd MEF3 sessions, channels/events/electrodes/coordsystem, ieeg.json).
MEF3 is decrypted with the password the data authors publish in their analysis code
(gitlab.com/brainandmindlab/memory_encoding, mef_pwd). The decrypted metadata carry real recording timestamps
(recording_time_offset, GMT offset), the site name and a numeric subject id; MEF files are therefore NOT republished.
Output: work/IEEG073/bids/sub-XXX/ses-YYY/ieeg/ with per run
  * *_ieeg.vhdr/.vmrk/.eeg : all 32 kHz channels (SEEG etc.) as INT_32 MEF integer codes x per-channel ufact (lossless),
  * *_recording-pupil_physio.tsv.gz + .json : the 150 Hz eye-tracker channels (px, px2) with their own time base,
  * events/channels/electrodes/coordsystem from the source, untouched except BIDS-required fixes recorded in the report.
Recording date: scans.tsv acq_time = year-month-01 + time of day (campaign rule); nothing else from the MEF headers.
"""
import csv
import datetime as dt
import gzip
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, "/work/pylib")
from pymef.mef_session import MefSession  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b2osf_bv import write_bv_codes  # noqa: E402

PW = os.environ.get("MEF_PASSWORD", "")  # published by the data authors (gitlab.com/brainandmindlab/memory_encoding, mef_pwd); not repeated in this shipped copy
W = "/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/IEEG073"
mc = sys.argv[1]
X = f"{W}/extract/{mc}/ieeg"
rep = {"mc": mc, "runs": {}}


def tsv(p):
    return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))


for sess in sorted(f for f in os.listdir(X) if f.endswith(".mefd")):
    stem = sess[:-len("_ieeg.mefd")]  # sub-002_ses-001_task-SP_run-01
    sub, ses = stem.split("_")[0], stem.split("_")[1]
    od = f"{W}/bids/{sub}/{ses}/ieeg"
    os.makedirs(od, exist_ok=True)
    ms = MefSession(f"{X}/{sess}", PW)
    bi_all = ms.read_ts_channel_basic_info()
    # IEEG073 SHEPHERD 2026-10-07: a MEF channel with zero samples (e.g. MC_009 PAL_run-02 'LX_04': fsamp 0, nsamp 0)
    # holds no data; it is skipped (recorded in the report) instead of crashing the eye-tracker read with [0, 0].
    empty = [c for c in bi_all if int(np.ravel(c["nsamp"])[0]) == 0]
    if empty:
        rep.setdefault("empty_channels_skipped", {})[stem] = [(c["name"], float(np.ravel(c["fsamp"])[0])) for c in empty]
    bi = [c for c in bi_all if int(np.ravel(c["nsamp"])[0]) > 0]
    chans = {c["name"]: c for c in bi}
    src_ch = tsv(f"{X}/{stem}_channels.tsv")
    fsof = lambda c: float(np.ravel(c["fsamp"])[0])  # noqa: E731
    # participant speech audio (44.1 kHz microphone channel in FR/PAL runs) is NOT republished: it is identifying voice,
    # not pitch-shifted, and the source exposes it only inside password-protected MEF files (password only in code).
    audio = [c for c in bi if fsof(c) > 40000 or any(s in c["name"].upper() for s in ("AUDIO", "MIC", "VOICE", "SOUND"))]
    an = {c["name"] for c in audio}
    fast = [c for c in bi if fsof(c) > 1000 and c["name"] not in an]
    slow = [c for c in bi if fsof(c) <= 1000 and c["name"] not in an]
    rep.setdefault("excluded_audio", {})[stem] = [(c["name"], fsof(c)) for c in audio]
    fsf = sorted(set(float(np.ravel(c["fsamp"])[0]) for c in fast))
    assert len(fsf) == 1, fsf
    fs = fsf[0]
    # order fast channels as in the source channels.tsv
    order = [r["name"] for r in src_ch if r["name"] in {c["name"] for c in fast}]
    nsamp = sorted(set(int(np.ravel(chans[n]["nsamp"])[0]) for n in order))
    # IEEG073 SHEPHERD 2026-10-07: channels of one run can end early (same start time, same 32 kHz block clock, fewer
    # blocks; checked on the MEF TOC of MC_006 PAL_run-01 and MC_009 FR_run-02). Writing min(nsamp) for all channels
    # throws away the tail of every other channel. If only a small minority (<= 2 channels or <= 5 %) ends early, those
    # channels are left out of this run instead (reported); otherwise the run is truncated to the shortest channel
    # (sample-aligned, reported).
    lens = {nm: int(np.ravel(chans[nm]["nsamp"])[0]) for nm in order}
    nmax = max(lens.values())
    short = [nm for nm in order if lens[nm] < nmax]
    if short and len(short) <= max(2, int(0.05 * len(order))):
        rep.setdefault("short_channels_excluded", {})[stem] = {nm: {"nsamp": lens[nm], "run_nsamp": nmax, "fs": fsof(chans[nm])} for nm in short}
        order = [nm for nm in order if lens[nm] == nmax]
    elif short:
        rep.setdefault("truncated_to_shortest", {})[stem] = {"written_nsamp": min(lens.values()), "longest_nsamp": nmax,
                                                            "n_channels_shorter": len(short), "n_channels": len(order)}
    n = min(lens[nm] for nm in order)
    # IEEG073 MIXRES 2026-10-07: channels of one run can carry different MEF units conversion factors (MC_0021: 0.0122,
    # 0.0305 and 0.1526 uV per code, i.e. different amplifier input ranges). BrainVision has a resolution per channel, so
    # each channel keeps its own ufact (codes stay the stored integers: lossless). Mixed runs are reported.
    ufs = {nm: float(np.ravel(chans[nm]["ufact"])[0]) for nm in order}
    res = sorted(set(ufs.values()))
    if len(res) > 1:
        grp = {}
        for nm in order:
            grp.setdefault(repr(ufs[nm]), []).append(nm)
        rep.setdefault("mixed_resolution", {})[stem] = grp
    uf = res[0]
    # pymef returns the stored integer codes (as float); physical value = code * ufact (uV). Stream in 10 s chunks.
    base = f"{od}/{stem}_ieeg"
    step = int(fs * 10)
    mx = 0.0
    kmin, kmax = 0.0, 0.0
    tmp = base + ".eeg.part"
    with open(tmp, "wb") as fh:
        for a0 in range(0, n, step):
            b0 = min(n, a0 + step)
            blk = np.vstack([np.asarray(ms.read_ts_channels_sample(nm, [a0, b0]), dtype=np.float64) for nm in order])
            if np.isnan(blk).any():
                raise SystemExit(f"{stem}: NaN (discontinuity) in samples {a0}-{b0}; needs explicit handling")
            k = np.rint(blk)
            if not np.array_equal(k, blk):
                raise SystemExit(f"{stem}: non-integer codes returned by pymef in samples {a0}-{b0}")
            mx = max(mx, float(np.max(np.abs(k))))
            kmin, kmax = min(kmin, float(k.min())), max(kmax, float(k.max()))
            if mx > 2 ** 31 - 1:
                raise SystemExit("codes exceed INT_32")
            np.ascontiguousarray(k.T).astype("<i4").tofile(fh)
    os.replace(tmp, base + ".eeg")
    binfmt = "INT_32"
    if kmin >= -32768 and kmax <= 32767:
        # every code fits INT_16: rewrite losslessly at half the size
        src32 = np.memmap(base + ".eeg", dtype="<i4", mode="r")
        with open(base + ".eeg16.part", "wb") as fh:
            for a0 in range(0, src32.size, 1 << 26):
                fh.write(src32[a0:a0 + (1 << 26)].astype("<i2").tobytes())
        del src32
        os.replace(base + ".eeg16.part", base + ".eeg")
        binfmt = "INT_16"
    chl = "\n".join(f"Ch{i + 1}={nm},,{ufs[nm]!r},\u00b5V" for i, nm in enumerate(order))
    with open(base + ".vhdr", "w", encoding="utf-8") as f:
        f.write("Brain Vision Data Exchange Header File Version 1.0\n; Written by b2osf_ieeg073_convert.py: integer MEF3 codes x resolution (MEF ufact) = source uV\n\n"
                f"[Common Infos]\nCodepage=UTF-8\nDataFile={stem}_ieeg.eeg\nMarkerFile={stem}_ieeg.vmrk\nDataFormat=BINARY\nDataOrientation=MULTIPLEXED\n"
                f"NumberOfChannels={len(order)}\nSamplingInterval={1e6 / fs!r}\n\n[Binary Infos]\nBinaryFormat={binfmt}\n\n[Channel Infos]\n"
                "; Each entry: Ch<Channel number>=<Name>,<Reference channel name>,<Resolution in \"Unit\">,<Unit>\n" + chl + "\n")
    with open(base + ".vmrk", "w", encoding="utf-8") as f:
        f.write(f"Brain Vision Data Exchange Marker File Version 1.0\n\n[Common Infos]\nCodepage=UTF-8\nDataFile={stem}_ieeg.eeg\n\n[Marker Infos]\nMk1=New Segment,,1,1,0\n")
    fmt, ures = binfmt, (res if len(res) > 1 else [uf])
    # round-trip spot check: 3 random 1 s windows, all channels
    rng = np.random.default_rng(0)
    mm = np.memmap(base + ".eeg", dtype="<i2" if binfmt == "INT_16" else "<i4", mode="r").reshape(-1, len(order))
    rt_ok = mm.shape[0] == n
    for a0 in rng.integers(0, max(1, n - int(fs)), 3):
        a0 = int(a0)
        src = np.vstack([np.asarray(ms.read_ts_channels_sample(nm, [a0, a0 + int(fs)]), dtype=np.float64) for nm in order])
        rt_ok &= bool(np.array_equal(mm[a0:a0 + int(fs)].T.astype(np.float64), src))
    # physiological 150 Hz eye-tracker channels
    phys = {}
    if slow:
        fss = sorted(set(float(np.ravel(c["fsamp"])[0]) for c in slow))
        for fsl in fss:
            grp = [c for c in slow if float(np.ravel(c["fsamp"])[0]) == fsl]
            m = min(int(np.ravel(c["nsamp"])[0]) for c in grp)
            cols = {c["name"]: np.asarray(ms.read_ts_channels_sample(c["name"], [0, m]), dtype=np.float64) for c in grp}
            pth = f"{od}/{stem}_recording-eyetracker_physio.tsv.gz"
            lines = ("\t".join("n/a" if np.isnan(cols[k][i]) else repr(float(cols[k][i])) for k in cols) + "\n" for i in range(m))
            with open(pth, "wb") as raw_fh, gzip.GzipFile(filename="", mode="wb", fileobj=raw_fh, mtime=0) as fh:
                for ln in lines:
                    fh.write(ln.encode())
            json.dump({"SamplingFrequency": fsl, "StartTime": 0.0, "Columns": list(cols),
                       **{k: {"Units": str(np.ravel(chans[k].get("unit", [b""]))[0].decode() if isinstance(np.ravel(chans[k].get("unit", [b""]))[0], bytes) else str(np.ravel(chans[k].get("unit", [""]))[0])),
                              "Description": "Eye tracker channel (i4tracking, Medicton) stored in the source MEF session"} for k in cols}},
                      open(f"{od}/{stem}_recording-eyetracker_physio.json", "w"), indent=2)
            phys[fsl] = {"channels": list(cols), "n": m}
    # sidecars from source
    for suf in ("events.tsv", "ieeg.json"):
        shutil.copy2(f"{X}/{stem}_{suf}", f"{od}/{stem}_{suf}")
    with open(f"{od}/{stem}_channels.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        keys = [k for k in src_ch[0].keys() if k != "index"]
        w.writerow(keys)
        for r in src_ch:
            if r["name"] in order:
                r = dict(r)
                r["sampling_frequency"] = repr(fs)
                w.writerow([r[k] for k in keys])
    for f in os.listdir(X):
        if f.startswith(f"{sub}_{ses}_space-") and not os.path.exists(f"{od}/{f}"):
            shutil.copy2(f"{X}/{f}", f"{od}/{f}")
    j = json.load(open(f"{od}/{stem}_ieeg.json"))
    j["SamplingFrequency"] = fs
    j["RecordingDuration"] = n / fs
    j.pop("InstitutionAddress", None)
    json.dump(j, open(f"{od}/{stem}_ieeg.json", "w"), indent=2)
    # start time -> year-month-01 (rule); keep time of day
    t0 = int(np.ravel(fast[0]["start_time"])[0])
    s3 = ms.session_md["time_series_channels"][order[0]]["section_3"]
    rto = int(np.ravel(s3["recording_time_offset"])[0])
    gmt = int(np.ravel(s3["GMT_offset"])[0])
    real = dt.datetime.fromtimestamp((t0 + rto) / 1e6, dt.timezone.utc) + dt.timedelta(seconds=gmt)
    acq = real.replace(day=1).strftime("%Y-%m-%dT%H:%M:%S")
    scans_p = f"{W}/bids/{sub}/{ses}/{sub}_{ses}_scans.tsv"
    rows = [l.rstrip("\n").split("\t") for l in open(scans_p)][1:] if os.path.exists(scans_p) else []
    rows = [r for r in rows if r[0] != f"ieeg/{stem}_ieeg.vhdr"] + [[f"ieeg/{stem}_ieeg.vhdr", acq]]
    with open(scans_p, "w") as f:
        f.write("filename\tacq_time\n" + "".join(f"{a}\t{b}\n" for a, b in sorted(rows)))
    rep["runs"][stem] = {"fs": fs, "n_fast_channels": len(order), "n_samples": n, "nsamp_set": nsamp, "resolution_uV": ures[0] if len(ures) == 1 else ures, "bv_format": fmt, "max_abs_code": mx, "roundtrip_3windows_exact": bool(rt_ok),
                         "physio": phys, "acq_time_published": acq, "mef_channels_total": len(bi_all)}
    print(stem, rep["runs"][stem], flush=True)
    ms.close() if hasattr(ms, "close") else None
os.makedirs(f"{W}/convert_reports", exist_ok=True)
json.dump(rep, open(f"{W}/convert_reports/{mc}.json", "w"), indent=1, default=str)
print("CONVERT DONE", mc)
