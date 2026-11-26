# Absolute paths in `code/` (close-out, 3 Nov 2026)

The conversion scripts were run on Voyager (SDSC) inside Kubernetes Jobs and keep the paths of that environment. They are listed here instead of being edited, so the scripts stay exactly as run (one exception, 2026-11-26: the tool directory, previously a personal home path on Voyager, is now written as `$HOME/bin` in the script and in this table). To re-run a script, replace each path with the location named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/b2osf_ieeg073_convert.py` | 25 | `/work/pylib` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/b2osf_ieeg073_convert.py` | 32 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/work/IEEG073` | campaign work directory on Voyager (source download / build output); replace with your own working directory |
| `code/b2osf_ieeg073_finalize.py` | 11 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` | campaign root on Voyager (`$R`/`W`); replace with your own working directory |
| `code/b2osf_ieeg073_finalize.py` | 12 | `/work/IEEG073` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/b2osf_ieeg073_finalize.py` | 67 | `harness/b2osf_ieeg073_convert.py` | shipped here as `code/b2osf_ieeg073_convert.py` |
| `code/fixups_ieeg073_finalize.py` | 13 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` | campaign root on Voyager (`$R`/`W`); replace with your own working directory |
| `code/fixups_ieeg073_finalize.py` | 14 | `/work/IEEG073` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/fixups_ieeg073_finalize.py` | 74 | `harness/b2osf_ieeg073_convert.py` | shipped here as `code/b2osf_ieeg073_convert.py` |
| `code/jfb1030_physio_nm000393.sh` | 4 | `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` | campaign root on Voyager (`$R`/`W`); replace with your own working directory |
| `code/jfb1030_physio_nm000393.sh` | 4 | `/work/jfb1030/S5/work/G1/nm000393` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
| `code/jfb1030_physio_nm000393.sh` | 6 | `$HOME/bin` | tool install directory on Voyager (binaries such as deno/bids-validator); use your own installation |
| `code/jfb1030_physio_nm000393.sh` | 6 | `$HOME/bin/bun/bin` | tool install directory on Voyager (binaries such as deno/bids-validator); use your own installation |
| `code/jfb1030_physio_nm000393.sh` | 7 | `/work/c` | scratch directory inside the Kubernetes Job (emptyDir); any temporary directory works |
