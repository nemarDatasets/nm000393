# Paths in `code/`

The conversion scripts were run on Voyager (SDSC) inside Kubernetes Jobs. The machine-specific absolute paths in them were
replaced by placeholders on 2026-12-21 (NEMAR admin edit; earlier, on 2026-11-26, the tool directory was written as
`$HOME/bin`). To re-run a script, replace each placeholder with the location named in the last column.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/b2osf_ieeg073_convert.py` | 25 | `<PYLIB_DIR>` | Python module directory inside the Kubernetes Job (holds `b2osf_bv.py`, shipped in `code/`); use this `code/` folder |
| `code/b2osf_ieeg073_convert.py` | 32 | `<WORK_ROOT>/work/IEEG073` | campaign work directory on Voyager (source download / build output); replace with your own working directory |
| `code/b2osf_ieeg073_finalize.py` | 11 | `<WORK_ROOT>` | campaign root on Voyager (`R`); replace with your own working directory |
| `code/b2osf_ieeg073_finalize.py` | 12 | `{R}/work/IEEG073` | campaign work directory (`W`) under `<WORK_ROOT>` |
| `code/b2osf_ieeg073_finalize.py` | 67 | `harness/b2osf_ieeg073_convert.py` | shipped here as `code/b2osf_ieeg073_convert.py` |
| `code/fixups_ieeg073_finalize.py` | 13 | `<WORK_ROOT>` | campaign root on Voyager (`R`); replace with your own working directory |
| `code/fixups_ieeg073_finalize.py` | 14 | `{R}/work/IEEG073` | campaign work directory (`W`) under `<WORK_ROOT>` |
| `code/fixups_ieeg073_finalize.py` | 74 | `harness/b2osf_ieeg073_convert.py` | shipped here as `code/b2osf_ieeg073_convert.py` |
| `code/jfb1030_physio_nm000393.sh` | 4 | `<WORK_ROOT>` | campaign root on Voyager (`$R`); replace with your own working directory |
| `code/jfb1030_physio_nm000393.sh` | 4 | `<JOB_DIR>` | job output directory (`$G`); any working directory works |
| `code/jfb1030_physio_nm000393.sh` | 6 | `$HOME/bin` | tool install directory on Voyager (binaries such as deno/bids-validator); use your own installation |
| `code/jfb1030_physio_nm000393.sh` | 6 | `$HOME/bin/bun/bin` | tool install directory on Voyager (binaries such as deno/bids-validator); use your own installation |
| `code/jfb1030_physio_nm000393.sh` | 7 | `<CLONE_DIR>` | scratch directory inside the Kubernetes Job (emptyDir) for the dataset clone; any temporary directory works |
