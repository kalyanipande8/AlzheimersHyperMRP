"""Training pipeline: preprocess OASIS, build similarity graph, train hyperbolic embeddings, train classifier."""
import os
import argparse
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from src.preprocess_oasis import main as preprocess_main, build_baseline_table, load_oasis
from src.models.hyperbolic_embedding import train_embeddings


def build_feature_matrix(baseline_df):
    # choose numeric features and simple encoding for sex
    df = baseline_df.copy()
    df['sex_m'] = (df['sex'] == 'M').astype(int)
    feats = df[['age', 'educ', 'ses', 'mmse', 'etiv', 'nwbv', 'asf', 'sex_m']].fillna(0)
    return feats.values, df['progressed'].values, df['subject_id'].values


def build_similarity_graph(features, subject_ids, topk=5):
    # cosine similarity -> edges connecting top-k most similar for each node
    from sklearn.metrics.pairwise import cosine_similarity
    sim = cosine_similarity(features)
    n = sim.shape[0]
    edges = []
    for i in range(n):
        inds = np.argsort(-sim[i])  # descending
        cnt = 0
        for j in inds[1:]:
            edges.append((i, int(j), float(sim[i, j])))
            cnt += 1
            if cnt >= topk:
                break
    edges_df = pd.DataFrame(edges, columns=['source', 'target', 'weight'])
    return edges_df


def train_pipeline(oasis_csv, out_dir='models', epochs=200, emb_dim=8):
    os.makedirs(out_dir, exist_ok=True)
    print('Preprocessing OASIS...')
    df_raw = load_oasis(oasis_csv)
    baseline = build_baseline_table(df_raw)
    feats, y, subj_ids = build_feature_matrix(baseline)

    print('Building similarity graph...')
    edges = build_similarity_graph(feats, subj_ids, topk=5)

    print('Training hyperbolic embeddings (small)...')
    emb = train_embeddings(edges, n_nodes=feats.shape[0], epochs=epochs, dim=emb_dim)

    # combine embeddings with features and train classifier
    X = np.hstack([feats, emb])
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    # simple stratified split
    from sklearn.model_selection import train_test_split
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=0, stratify=y)

    clf = LogisticRegression(max_iter=2000)
    clf.fit(Xtr, ytr)
    preds = clf.predict(Xte)
    probs = clf.predict_proba(Xte)[:, 1]
    acc = accuracy_score(yte, preds)
    try:
        auc = roc_auc_score(yte, probs)
    except Exception:
        auc = float('nan')

    print(f'Classifier accuracy: {acc:.3f} AUC: {auc:.3f}')

    # save artifacts
    np.save(os.path.join(out_dir, 'embeddings.npy'), emb)
    pd.DataFrame({'subject_id': subj_ids}).to_csv(os.path.join(out_dir, 'subjects.csv'), index=False)
    import joblib
    joblib.dump({'scaler': scaler, 'clf': clf}, os.path.join(out_dir, 'classifier.joblib'))
    print('Saved models to', out_dir)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--oasis-csv', type=str, default='oasis dataset/oasis_longitudinal.csv')
    parser.add_argument('--out-dir', type=str, default='models')
    parser.add_argument('--epochs', type=int, default=200)
    parser.add_argument('--emb-dim', type=int, default=8)
    args = parser.parse_args()
    train_pipeline(args.oasis_csv, out_dir=args.out_dir, epochs=args.epochs, emb_dim=args.emb_dim)
