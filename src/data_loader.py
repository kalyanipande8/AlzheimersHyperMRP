"""Simple loaders for the generated synthetic dataset.

Functions:
- load_clinical(path)
- load_omics(path)
- load_nifti(filepath)
"""
import os
import pandas as pd
import nibabel as nib


def load_clinical(path):
    """Load clinical CSV and return a DataFrame."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return pd.read_csv(path)


def load_omics(path):
    """Load omics CSV (genes x subjects) and return DataFrame."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return pd.read_csv(path, index_col=0)


def load_nifti(filepath):
    """Load a NIfTI file and return the image data as numpy array and affine."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(filepath)
    nii = nib.load(filepath)
    return nii.get_fdata(), nii.affine


def list_imaging_files(imaging_dir):
    files = []
    for fname in sorted(os.listdir(imaging_dir)):
        if fname.endswith('.nii') or fname.endswith('.nii.gz'):
            files.append(os.path.join(imaging_dir, fname))
    return files


if __name__ == "__main__":
    # quick demo when run as script
    base = os.path.join('data', 'generated')
    clinical_path = os.path.join(base, 'clinical.csv')
    omics_path = os.path.join(base, 'omics', 'genes_expression.csv')
    imaging_dir = os.path.join(base, 'imaging')
    if os.path.exists(clinical_path):
        print('Clinical rows:', len(load_clinical(clinical_path)))
    if os.path.exists(omics_path):
        print('Omics shape:', load_omics(omics_path).shape)
    if os.path.exists(imaging_dir):
        print('Imaging files:', len(list_imaging_files(imaging_dir)))
