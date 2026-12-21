import sys, os, glob, gzip, json, hashlib, re
import numpy as np
C = sys.argv[1]; out = []
for f in sorted(glob.glob(C + "/sub-*/ses-*/ieeg/*_recording-eyetracker_physio.tsv.gz")):
    r = {"file": os.path.relpath(f, C)}
    try:
        key = os.path.basename(os.readlink(f)) if os.path.islink(f) else None
        b = open(f, "rb").read(); r["sha_ok"] = (key is None) or (hashlib.sha256(b).hexdigest() in key)
        a = np.genfromtxt(gzip.open(f, "rt"), delimiter="\t", missing_values="n/a", filling_values=np.nan); a = a.reshape(len(a), -1)
        js = json.load(open(f.replace(".tsv.gz", ".json")))
        ij = json.load(open(re.sub(r"_recording-eyetracker_physio\.tsv\.gz$", "_ieeg.json", f)))
        dur = float(ij.get("RecordingDuration") or 0); fs = float(js["SamplingFrequency"])
        r.update(rows=int(a.shape[0]), cols=int(a.shape[1]), dur_s=dur, expected=fs * dur,
                 ratio=(a.shape[0] / (fs * dur)) if dur else None,
                 n_int32max=int(np.sum(a == 2147483647)), n_int32min=int(np.sum(a == -2147483648)),
                 n_nan=int(np.isnan(a).sum()), rows_all_nan=int(np.all(np.isnan(a), axis=1).sum()), max_abs=float(np.nanmax(np.abs(a))), frac_sat_any_row=float(np.mean(np.any(np.abs(a) >= 2147483647, axis=1))))
    except Exception as e:
        r["error"] = repr(e)
    out.append(r)
json.dump(out, sys.stdout, indent=0)
