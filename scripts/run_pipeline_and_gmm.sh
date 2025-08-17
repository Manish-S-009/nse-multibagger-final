#!/usr/bin/env bash
# Usage: bash scripts/run_pipeline_and_gmm.sh data/universe.csv
UNIVERSE=${1:-data/universe.csv}
python3 - <<'PY'
from src.data.fetch_universe import fetch_universe_from_csv
from src.data.fetch_prices import batch_download
from src.data.fetch_fundamentals import fetch_fundamentals_yf
from src.features.featurize import build_features_for_all
from src.models.gmm_wrapper import run_pgmm_via_rpy2
import os, sys
if not os.path.exists(UNIVERSE):
    print('Universe file not found:', UNIVERSE); sys.exit(1)
syms = fetch_universe_from_csv(UNIVERSE)
print('Symbols:', len(syms))
batch_download(syms, years=10, n_jobs=4)
fetch_fundamentals_yf(syms)
build_features_for_all(syms)
# attempt rpy2 GMM
ok = run_pgmm_via_rpy2('outputs/features_for_gmm.csv', 'outputs/pgmm_summary.csv')
if not ok:
    print('rpy2 failed or R not available; attempting Rscript fallback...')
    os.system('Rscript scripts/pgmm_run.R outputs/features_for_gmm.csv outputs/pgmm_summary.csv')
PY
