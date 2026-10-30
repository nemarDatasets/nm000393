#!/usr/bin/env bash
# S5-G1 nm000393: fetch the 100 eye-tracker physio files (nemar dataset get, read-only) and measure sample counts / saturation.
set -uo pipefail
R=/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005; H=$R/harness; G=$R/work/jfb1030/S5/work/G1/nm000393
source $H/laneM_env.sh >/dev/null 2>&1; laneM_setup_home >/dev/null 2>&1
export PATH="/home/bpinto/bin:/home/bpinto/bin/bun/bin:$PATH"
C=/work/c; rm -rf $C; git clone -q https://github.com/nemarDatasets/nm000393.git $C || { echo CLONE_FAIL; exit 2; }
cd $C; git log --oneline -1
mapfile -t F < <(git ls-files '*_recording-eyetracker_physio.tsv.gz')
echo "physio files ${#F[@]}"
timeout 2400 $NEMAR dataset get -j 4 "${F[@]}" > $G/get.log 2>&1; echo "get rc=$?"; tail -3 $G/get.log
$R/env/bin/python $G/physio393.py $C > $G/physio393.json; echo "py rc=$?"
