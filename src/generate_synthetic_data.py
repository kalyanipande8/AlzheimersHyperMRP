#!/usr/bin/env python3
"""Generate synthetic neuroimaging, omics, and clinical data for prototyping.

Produces a folder structure under the chosen output directory:

- clinical.csv
- omics/genes_expression.csv
- imaging/sub-<id>_T1.nii.gz
- graph/patient_edges.csv

This is intentionally simple and lightweight for quick experiments.
"""
import os
import argparse
import numpy as np
import pandas as pd
import nibabel as nib
from datetime import datetime, timedelta


def make_clinical(n_subjects, seed=0):
    rng = np.random.RandomState(seed)
    rows = []
    for i in range(1, n_subjects + 1):
        subj = f"sub-{i:04d}"
        age = int(rng.normal(72, 7))
        sex = rng.choice(["M", "F"])
        # diagnosis skewed: more CN/MCI than AD
        diagnosis = rng.choice(["CN", "MCI", "AD"], p=[0.5, 0.35, 0.15])
        n_visits = rng.choice([1, 2, 3], p=[0.4, 0.4, 0.2])
        base_date = datetime(2010, 1, 1) + timedelta(days=int(rng.randint(0, 365 * 5)))
        for v in range(n_visits):
            visit_date = base_date + timedelta(days=365 * v)
            # MMSE: cognitive score, lower for AD
            mmse_mean = 29 if diagnosis == "CN" else (26 if diagnosis == "MCI" else 20)
            mmse = max(0, min(30, int(rng.normal(mmse_mean, 2))))
            csf_amy = float(rng.normal(600 if diagnosis == "CN" else 400, 50))
            csf_tau = float(rng.normal(250 if diagnosis == "CN" else 400, 30))
            rows.append({
                "subject_id": subj,
                "visit_id": f"v{v+1}",
                "visit_date": visit_date.strftime("%Y-%m-%d"),
                "age": age + v,
                "sex": sex,
                "diagnosis": diagnosis,
                "mmse": mmse,
                "csf_amyloid": round(csf_amy, 2),
                "csf_tau": round(csf_tau, 2),
            })
    return pd.DataFrame(rows)


def make_omics(n_subjects, n_genes=100, seed=0):
    rng = np.random.RandomState(seed + 1)
    gene_names = [f"G{g:04d}" for g in range(1, n_genes + 1)]
    subj_ids = [f"sub-{i:04d}" for i in range(1, n_subjects + 1)]
    # simulate expression matrix genes x subjects
    expr = rng.normal(loc=0.0, scale=1.0, size=(n_genes, n_subjects))
    # add small diagnosis-driven shifts for first few genes (biomarkers)
    for g in range(5):
        expr[g] += np.linspace(-1.5, 1.5, n_subjects)
    df = pd.DataFrame(expr, index=gene_names, columns=subj_ids)
    return df


def make_imaging(n_subjects, shape=(64, 64, 64), seed=0, out_dir="data/generated/imaging"):
    rng = np.random.RandomState(seed + 2)
    os.makedirs(out_dir, exist_ok=True)
    subj_files = []
    for i in range(1, n_subjects + 1):
        subj = f"sub-{i:04d}"
        # baseline volume: smooth gaussian noise
        vol = rng.normal(loc=1000, scale=50, size=shape).astype(np.float32)
        # simulate atrophy/lesion pattern for a subset
        if i % 7 == 0:
            # create a low-intensity cube to mimic atrophy
            x0 = shape[0] // 4
            y0 = shape[1] // 4
            z0 = shape[2] // 4
            vol[x0 : x0 + 10, y0 : y0 + 12, z0 : z0 + 8] -= 200
        affine = np.eye(4)
        nii = nib.Nifti1Image(vol, affine)
        fname = os.path.join(out_dir, f"{subj}_T1.nii.gz")
        nib.save(nii, fname)
        subj_files.append(fname)
    return subj_files


def make_graph(n_subjects, seed=0):
    rng = np.random.RandomState(seed + 3)
    edges = []
    subj_ids = [f"sub-{i:04d}" for i in range(1, n_subjects + 1)]
    # for simplicity, connect nearest neighbors in index with random extra edges
    for i in range(n_subjects - 1):
        edges.append((subj_ids[i], subj_ids[i + 1], round(float(rng.rand()), 3)))
    for _ in range(int(n_subjects * 0.5)):
        a = rng.randint(0, n_subjects)
        b = rng.randint(0, n_subjects)
        if a != b:
            edges.append((subj_ids[a], subj_ids[b], round(float(rng.rand()), 3)))
    return pd.DataFrame(edges, columns=["source", "target", "weight"])


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic AD-like dataset")
    parser.add_argument("--n-subjects", type=int, default=200)
    parser.add_argument("--out-dir", type=str, default="data/generated")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    # clinical
    clinical = make_clinical(args.n_subjects, seed=args.seed)
    clinical.to_csv(os.path.join(args.out_dir, "clinical.csv"), index=False)
    print(f"Wrote clinical.csv ({len(clinical)} rows)")

    # omics
    omics_dir = os.path.join(args.out_dir, "omics")
    os.makedirs(omics_dir, exist_ok=True)
    omics = make_omics(args.n_subjects, n_genes=200, seed=args.seed)
    omics.to_csv(os.path.join(omics_dir, "genes_expression.csv"))
    print(f"Wrote omics/genes_expression.csv ({omics.shape[0]} genes x {omics.shape[1]} subjects)")

    # imaging
    imaging_dir = os.path.join(args.out_dir, "imaging")
    subj_files = make_imaging(args.n_subjects, seed=args.seed, out_dir=imaging_dir)
    print(f"Wrote {len(subj_files)} NIfTI files to {imaging_dir}")

    # graph
    graph_dir = os.path.join(args.out_dir, "graph")
    os.makedirs(graph_dir, exist_ok=True)
    edges = make_graph(args.n_subjects, seed=args.seed)
    edges.to_csv(os.path.join(graph_dir, "patient_edges.csv"), index=False)
    print(f"Wrote graph/patient_edges.csv ({len(edges)} edges)")


if __name__ == "__main__":
    main()
