"""Preprocess OASIS longitudinal CSV to baseline table and progression labels.

Produces `data/processed/oasis_baseline.csv` with one row per subject and a
binary `progressed` label indicating whether subject progressed to Demented/Converted
in any later visit (1) vs remained Nondemented (0).
"""
import os
import pandas as pd


def load_oasis(csv_path):
    df = pd.read_csv(csv_path)
    return df


def build_baseline_table(df):
    # normalize column names
    df = df.rename(columns={
        'Subject ID': 'subject_id',
        'Group': 'group',
        'Visit': 'visit',
        'M/F': 'sex',
        'Age': 'age',
        'EDUC': 'educ',
        'SES': 'ses',
        'MMSE': 'mmse',
        'eTIV': 'etiv',
        'nWBV': 'nwbv',
        'ASF': 'asf'
    })

    # identify baseline rows (smallest 'visit' per subject)
    baseline = df.sort_values('visit').groupby('subject_id', as_index=False).first()

    # progression label: if any later visit has group == 'Demented' or 'Converted'
    progressed = []
    groups = df[['subject_id', 'group']].copy()
    for sid in baseline['subject_id']:
        subj_groups = groups.loc[groups['subject_id'] == sid, 'group'].unique()
        # if any later group indicates dementia/converted (and baseline isn't already demented)
        if any(g in ['Demented', 'Converted'] for g in subj_groups) and 'Nondemented' in subj_groups:
            progressed.append(1)
        else:
            # if baseline is Demented -> not counted as progression
            progressed.append(0)

    baseline = baseline.copy()
    baseline['progressed'] = progressed

    # keep core features
    keep = ['subject_id', 'sex', 'age', 'educ', 'ses', 'mmse', 'etiv', 'nwbv', 'asf', 'group', 'progressed']
    for k in keep:
        if k not in baseline.columns:
            baseline[k] = pd.NA

    return baseline[keep]


def save_baseline(baseline_df, out_dir='data/processed'):
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'oasis_baseline.csv')
    baseline_df.to_csv(out_path, index=False)
    return out_path


def main(csv_path='oasis dataset/oasis_longitudinal.csv'):
    df = load_oasis(csv_path)
    baseline = build_baseline_table(df)
    out = save_baseline(baseline)
    print(f'Wrote processed baseline table: {out} ({len(baseline)} subjects)')


if __name__ == '__main__':
    main()
