"""Exact BrainVision writer for integer-coded signals (no float scaling/truncation path).

find_quantum(x, q0): coarsest q0/2**j (j<=12) such that x/q is integral everywhere -> (q, codes) or (None, None).
write_bv_codes(folder, fname_base, codes[chan x time], names, sfreq, resolution_uV): INT_16 if it fits, else INT_32.
"""
import numpy as np


def find_quantum(x, q0, jmax=12):
    for j in range(jmax + 1):
        q = q0 / (2 ** j)
        k = x / q
        ki = np.rint(k)
        if np.array_equal(ki, k):
            return q, ki
    return None, None


def write_bv_codes(folder, fname_base, codes, names, sfreq, resolution_uV):
    m = float(np.max(np.abs(codes))) if codes.size else 0.0
    if m <= 32767:
        fmt, dt = "INT_16", "<i2"
    elif m <= 2 ** 31 - 1:
        fmt, dt = "INT_32", "<i4"
    else:
        raise ValueError("codes exceed INT_32")
    np.ascontiguousarray(codes.T).astype(dt).tofile(f"{folder}/{fname_base}.eeg")  # multiplexed: time-major
    chl = "\n".join(f"Ch{i + 1}={n.replace(',', chr(92) + '1')},,{resolution_uV!r},\u00b5V" for i, n in enumerate(names))
    with open(f"{folder}/{fname_base}.vhdr", "w", encoding="utf-8") as f:
        f.write("Brain Vision Data Exchange Header File Version 1.0\n"
                "; Written by b2osf_bv.py: integer codes x resolution reproduce the source values exactly\n\n"
                f"[Common Infos]\nCodepage=UTF-8\nDataFile={fname_base}.eeg\nMarkerFile={fname_base}.vmrk\nDataFormat=BINARY\n"
                f"DataOrientation=MULTIPLEXED\nNumberOfChannels={len(names)}\nSamplingInterval={1e6 / sfreq!r}\n\n"
                f"[Binary Infos]\nBinaryFormat={fmt}\n\n[Channel Infos]\n"
                "; Each entry: Ch<Channel number>=<Name>,<Reference channel name>,<Resolution in \"Unit\">,<Unit>\n" + chl + "\n")
    with open(f"{folder}/{fname_base}.vmrk", "w", encoding="utf-8") as f:
        f.write("Brain Vision Data Exchange Marker File Version 1.0\n\n[Common Infos]\nCodepage=UTF-8\n"
                f"DataFile={fname_base}.eeg\n\n[Marker Infos]\n; Each entry: Mk<Marker number>=<Type>,<Description>,<Position in data points>,<Size in data points>,<Channel number (0 = marker is related to all channels)>\n"
                "Mk1=New Segment,,1,1,0\n")
    return fmt
