#!/usr/bin/env bash
set -euo pipefail
cd /work
export W=/work OUT=/results/workload PATH=/work/python/bin:$PATH
bash /evidence/scripts/service.sh /work/t_base /work/t_patched python3 /local/workload.py
