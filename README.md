# nse-multibagger — Final GitHub-ready
This repository implements the full pipeline and includes:
- Rich feature engineering (TEV, EV/EBITDA, investment dummy, asset & ebitda growth proxies)
- Python-to-R System-GMM wrapper using **rpy2** (calls `plm::pgmm`) for exact replication of thesis methodology
- An R script fallback `scripts/pgmm_run.R` that can be run directly if rpy2 is unavailable
- GitHub Actions workflows to run: Python pipeline and R GMM (both via direct Rscript and via rpy2 in Python)
- Single-shot `scripts/run_pipeline_and_gmm.sh` to run everything locally (Python -> features -> rpy2 GMM or Rscript fallback)

## No API keys required
- The pipeline uses `yfinance` for prices and fundamentals; it works without API keys.
- Optionally, you can supply `FMP_API_KEY` (FinancialModelingPrep) via GitHub Secrets to enrich fundamentals, but it is not required.

## Quick start (create and push GitHub repo)
```bash
# after unzipping locally
git init
git add .
git commit -m "Initial commit - nse-multibagger final"
gh repo create <USERNAME>/<REPO> --public --source=. --remote=origin --push
# OR push manually:
# git remote add origin https://github.com/<USERNAME>/<REPO>.git
# git branch -M main
# git push -u origin main
```

## How to run locally (Linux/macOS)
1. Create env (recommended conda for R + rpy2):
```bash
conda create -n nse-mbagger python=3.11 r-base r-essentials -y
conda activate nse-mbagger
pip install -r requirements.txt
# install rpy2 using pip (ensure R is installed and reachable)
pip install rpy2
```
2. Put your universe CSV at `data/universe.csv` (column `SYMBOL`, no `.NS` suffix).
3. Run the pipeline:
```bash
bash scripts/run_pipeline_and_gmm.sh data/universe.csv
```
This will run Python downloads + feature builder and then attempt to run the GMM via the rpy2 wrapper. If rpy2 or R is not available, it falls back to running the R script via `Rscript` if R is installed.

## GitHub Actions
- The workflows install R on the runner and run the R GMM step to reproduce thesis System-GMM.
- No secrets are required for basic operation (unless you want FMP enrichment).
