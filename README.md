
# Alzheimer’s Disease Progression Analysis — Hyperbolic MRP

Concise project repository for prototyping patient progression models using
hyperbolic embeddings, neuroimaging, and (optionally) omics/clinical data.

This repo contains tools to:
- Generate synthetic Kaggle-style datasets for rapid prototyping (`src/generate_synthetic_data.py`).
- Preprocess the OASIS longitudinal CSV into a baseline table and derive progression labels (`src/preprocess_oasis.py`).
- Build a patient similarity graph and train simple Poincaré (hyperbolic) embeddings (`src/models/hyperbolic_embedding.py`).
- Train a baseline classifier that uses embeddings + clinical features to predict progression (`src/train.py`).

Project status: prototype — scripts are included for an end-to-end baseline workflow.

Quick start (local)
1. Create & activate a Python virtual environment and install requirements:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. (Optional) Generate synthetic data for development:

```bash
python src/generate_synthetic_data.py --n-subjects 500 --out-dir data/generated
```

3. Preprocess the OASIS CSV (if you have it placed in `"oasis dataset/oasis_longitudinal.csv"`):

```bash
python -m src.preprocess_oasis
# writes: data/processed/oasis_baseline.csv
```

4. Run a quick end-to-end training run (sanity check):

```bash
python src/train.py --oasis-csv "oasis dataset/oasis_longitudinal.csv" --out-dir models/sanity --epochs 20 --emb-dim 8
```

5. Results and artifacts:
- Embeddings: `models/<run>/embeddings.npy`
- Subjects list: `models/<run>/subjects.csv`
- Classifier + scaler: `models/<run>/classifier.joblib`

Repository layout
- `src/` — Python modules and scripts
	- `generate_synthetic_data.py` — create synthetic clinical/omics/imaging/graph data
	- `data_loader.py` — simple loaders for generated data
	- `preprocess_oasis.py` — OASIS-specific preprocessing to baseline table
	- `models/hyperbolic_embedding.py` — Poincaré embedding implementation (prototype)
	- `train.py` — end-to-end training pipeline
- `data/` — data (keep OASIS in `oasis dataset/` for now)
- `docs/` — notes and data-source guidance
- `models/` — trained models and artifacts (generated during runs)

Design notes and assumptions
- The hyperbolic embedding implementation is a compact prototype (margin-ranking negative sampling). For production or improved accuracy, consider using specialized libraries such as `geoopt` or `geomstats` and more advanced negative sampling / optimizers.
- The `progressed` label marks subjects who were `Nondemented` at baseline and later recorded `Converted` or `Demented` on any visit. Baseline-demented subjects are excluded from progression-positive labeling.

How to create a GitHub repository and push (one-time)
1. Ensure `git` and optionally `gh` (GitHub CLI) are installed and configured.

```bash
git init
git add .
git commit -m "Initial project scaffold: hyperbolic MRP for AD progression"

# Create remote repo using GitHub CLI (interactive):
# gh repo create <owner>/<repo-name> --public --source=. --remote=origin

# OR create a remote repo on github.com and then:
# git remote add origin git@github.com:<owner>/<repo>.git
# git push -u origin main
```

Contributing and next steps
- Add imaging-derived features (FreeSurfer outputs or voxel features) into `data/processed/` and extend `train.py` to read them.
- Replace the prototype Poincaré trainer with `geoopt` or `geomstats` for improved geometry-aware optimization.
- Add model selection, cross-validation, and a reproducible experiment runner (e.g., Hydra or MLflow).

License
- This repository is released under the MIT license (see `LICENSE`).

Contact
- Maintainer: [Your Name] — replace in repo metadata.

