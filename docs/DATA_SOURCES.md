# DATA SOURCES — Synthetic / Kaggle-driven workflows

This document explains how to obtain or create *synthetic* datasets suitable for developing models for Alzheimer’s progression. The approach below shows how to:

- generate a realistic-looking synthetic dataset locally (clinical + multi-omics + small MRI volumes);
- find and download Kaggle-hosted synthetic datasets using the Kaggle CLI; and
- optionally publish your generated dataset to Kaggle for sharing/testing.

1) Use the provided generator (recommended)
- The repository includes `src/generate_synthetic_data.py` which creates:
  - `clinical.csv`: demographic and longitudinal clinical scores
  - `omics/`: gene-expression-like matrix (`genes x subjects`) in CSV
  - `imaging/`: small 3D NIfTI volumes per subject (`sub-<id>_T1.nii.gz`)
  - `graph/`: patient similarity edges CSV for hyperbolic embeddings
- Advantages: fully local, no DUAs, customizable to your model input sizes.

2) Find synthetic datasets on Kaggle
- Install Kaggle CLI:
  - `pip install kaggle`
  - Place your `kaggle.json` in `~/.kaggle/kaggle.json` and set permissions `chmod 600 ~/.kaggle/kaggle.json`.
- Search on Kaggle (web or CLI) with queries like `synthetic healthcare`, `synthetic genomics`, `synthetic MRI`, or `simulated patient data`.
- Example CLI commands:
  - `kaggle datasets list -s "synthetic" --file-type csv`  # search by keyword
  - `kaggle datasets download -d <owner>/<dataset-name> -p data/kaggle --unzip`
- Note: I cannot enumerate specific Kaggle dataset slugs here since availability changes; use the search tips above.

3) Publish your generated dataset to Kaggle (optional)
- Create a dataset metadata file (`dataset-metadata.json`) or use `kaggle datasets create -p path/to/dataset`.
- Helpful for sharing reproducible synthetic benchmarks with collaborators.

4) Recommended synthetic dataset design (to match ADNI-like structure)
- Subjects: n (e.g., 500–2000 for training). Keep reproducible seed.
- Clinical table columns: `subject_id, sex, age_at_baseline, diagnosis (CN/MCI/AD), visit_id, visit_date, mmse, csf_amyloid, csf_tau`.
- Omics matrix: genes (rows) x subjects (columns) or vice versa; include a small set of known marker genes to emulate biomarkers.
- Imaging: 3D volumes in NIfTI, small voxel grid (64^3 or 96^3) for speed. Encode simulated atrophy by reducing intensity/value in specific ROI cubes depending on diagnosis.

5) Harmonization & labeling tips
- If planning to combine multiple Kaggle synthetic datasets, ensure column names and units align.
- Add a metadata `manifest.csv` listing which files belong to which subject and visit.

6) Security, licensing, and ethics
- Synthetic datasets avoid PHI but still consider licensing when publishing to Kaggle. Choose an appropriate license (e.g., CC-BY 4.0).

If you want, I will:
- Generate a sample dataset now (specify `--n-subjects`), or
- Search Kaggle for synthetic datasets and return candidate dataset slugs for you to download (requires web lookup; I can guide CLI search commands you can run locally).
