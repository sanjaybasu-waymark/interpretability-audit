#!/usr/bin/env python3
"""Run the BMJ clinical-reasoning transparency analysis on Waymark data."""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from textwrap import dedent

from sqlalchemy import text
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from catboost import CatBoostClassifier
from matplotlib.ticker import PercentFormatter
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import SparsePCA, TruncatedSVD
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    precision_recall_curve,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import warnings


ACTION_NAMES = {
    0: "community_health_worker_visit",  # exported as nurse_visit
    1: "benefits_navigation",
    2: "social_support",
    3: "behavioral_escalation",
    4: "primary_care",
    5: "self_coaching",
    6: "pharmacy_review",
    7: "telehealth_followup",
    8: "defer",
}

ALPHA = 0.10  # conformal risk tolerance
RANDOM_STATE = 7
SAMPLE_SIZE = int(os.environ.get("BMJ_SAMPLE_SIZE", 250_000))
REPO_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = REPO_ROOT.parents[1]
DATA_ROOT = Path(os.environ.get("BMJ_DATA_ROOT", WORKSPACE_ROOT / "data" / "export_out" / "rl"))
DEFAULT_DATA_PATH = DATA_ROOT / "trajectories_enriched.parquet"
RESULTS_DIR = Path(os.environ.get("BMJ_RESULTS_DIR", REPO_ROOT / "results" / "bmj_reasoning"))
FIGURES_DIR = RESULTS_DIR / "figures"


def seed_everything(seed: int = RANDOM_STATE) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class TabDataset(torch.utils.data.Dataset):
    def __init__(self, x_num: np.ndarray, x_cat: np.ndarray, y: np.ndarray):
        self.x_num = torch.tensor(x_num, dtype=torch.float32)
        self.x_cat = torch.tensor(x_cat, dtype=torch.long)
        self.y = torch.tensor(y, dtype=torch.float32)

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, idx: int):
        return self.x_num[idx], self.x_cat[idx], self.y[idx]


class TabTransformer(nn.Module):
    def __init__(
        self,
        num_features: int,
        cat_cardinalities: List[int],
        d_token: int = 64,
        n_heads: int = 4,
        n_blocks: int = 2,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.num_proj = nn.Linear(num_features, d_token)
        self.cat_embeds = nn.ModuleList(
            [nn.Embedding(card, d_token) for card in cat_cardinalities]
        )

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_token,
            nhead=n_heads,
            dim_feedforward=d_token * 4,
            dropout=dropout,
            batch_first=True,
            activation="gelu",
            norm_first=True,
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=n_blocks)
        self.norm = nn.LayerNorm(d_token)
        self.head = nn.Sequential(
            nn.Linear(d_token, d_token),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_token, 1),
        )

    def forward(self, x_num: torch.Tensor, x_cat: torch.Tensor) -> torch.Tensor:
        tokens = []
        tokens.append(self.num_proj(x_num).unsqueeze(1))
        for i, emb in enumerate(self.cat_embeds):
            tokens.append(emb(x_cat[:, i]).unsqueeze(1))
        stacked = torch.cat(tokens, dim=1)
        encoded = self.transformer(stacked)
        pooled = self.norm(encoded.mean(dim=1))
        return self.head(pooled).squeeze(1)


def train_tabtransformer(
    X_num: np.ndarray,
    X_cat: np.ndarray,
    y: np.ndarray,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    cat_cardinalities: List[int],
    epochs: int = 10,
    lr: float = 1e-3,
    batch_size: int = 512,
) -> Tuple[TabTransformer, Dict[str, float]]:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = TabTransformer(X_num.shape[1], cat_cardinalities).to(device)

    train_ds = TabDataset(X_num[train_idx], X_cat[train_idx], y[train_idx])
    val_ds = TabDataset(X_num[val_idx], X_cat[val_idx], y[val_idx])

    train_loader = torch.utils.data.DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = torch.utils.data.DataLoader(val_ds, batch_size=batch_size, shuffle=False)

    criterion = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr)

    best_auc = 0.0
    best_state = None

    for _ in range(epochs):
        model.train()
        for xb_num, xb_cat, yb in train_loader:
            xb_num = xb_num.to(device)
            xb_cat = xb_cat.to(device)
            yb = yb.to(device)
            optimizer.zero_grad()
            loss = criterion(model(xb_num, xb_cat), yb)
            loss.backward()
            optimizer.step()

        model.eval()
        preds, ys = [], []
        with torch.no_grad():
            for xb_num, xb_cat, yb in val_loader:
                prob = torch.sigmoid(model(xb_num.to(device), xb_cat.to(device)))
                preds.append(prob.cpu().numpy())
                ys.append(yb.numpy())
        preds = np.concatenate(preds)
        ys = np.concatenate(ys)
        auc = roc_auc_score(ys, preds) if len(np.unique(ys)) > 1 else 0.5
        if auc >= best_auc:
            best_auc = auc
            best_state = {k: v.cpu() for k, v in model.state_dict().items()}

    if best_state is not None:
        model.load_state_dict(best_state)

    metrics = {"val_auc": best_auc}
    return model, metrics

def load_note_embedding_features(path: Path) -> Optional[pd.DataFrame]:
    """Aggregate encounter-note embeddings to the hashed patient level."""
    if not path.exists():
        print(f"⚠️ Encounter embedding file not found at {path}; continuing without note embeddings.")
        return None
    try:
        emb = pd.read_parquet(path)
    except Exception as exc:  # pragma: no cover - defensive for remote execution
        print(f"⚠️ Failed to load encounter embeddings from {path}: {exc}")
        return None

    hashed_col = None
    for candidate in ("patient_id_hashed", "patient_id"):
        if candidate in emb.columns:
            hashed_col = candidate
            break
    if hashed_col is None:
        print("⚠️ Encounter embeddings missing patient identifier column; skipping merge.")
        return None

    emb = emb.copy()
    emb['patient_id_hashed'] = emb[hashed_col].astype(str)

    embed_cols = [c for c in emb.columns if c.startswith('emb_')]
    if not embed_cols:
        print("⚠️ Encounter embeddings missing 'emb_*' columns; skipping merge.")
        return None

    extra_cols = [c for c in ('umap_x', 'umap_y') if c in emb.columns]
    agg_cols = embed_cols + extra_cols

    grouped = emb.groupby('patient_id_hashed')[agg_cols].mean().reset_index()
    rename_map = {}
    for col in embed_cols:
        try:
            idx = int(col.split('_')[1])
            rename_map[col] = f'note_emb_{idx:03d}'
        except (IndexError, ValueError):
            rename_map[col] = f'note_emb_{col}'
    grouped = grouped.rename(columns=rename_map)

    for col in grouped.columns:
        if col.startswith('note_emb_') or col in extra_cols:
            grouped[col] = grouped[col].astype('float32')

    counts = emb.groupby('patient_id_hashed').size().rename('note_embedding_count').reset_index()
    grouped = grouped.merge(counts, on='patient_id_hashed', how='left')
    grouped['note_embedding_count'] = grouped['note_embedding_count'].astype('int32')

    return grouped


@dataclass
class StageOutputs:
    preprocessor: ColumnTransformer
    svd: TruncatedSVD
    clf: LogisticRegression
    tau: float
    feature_names: np.ndarray
    group_metrics: Dict[str, Dict[str, Dict[str, float]]]


@dataclass
class StageOutputs:
    preprocessor: ColumnTransformer
    svd: TruncatedSVD
    clf: LogisticRegression
    tau: float
    feature_names: np.ndarray
    group_metrics: Dict[str, Dict[str, Dict[str, float]]]




def load_dataset(path: Path, sample: int | None = None) -> pd.DataFrame:
    df = pd.read_parquet(path)
    if 'patient_id' in df.columns:
        df['patient_id'] = df['patient_id'].astype(str)

    if sample is not None and sample < len(df):
        df = df.sample(n=sample, random_state=RANDOM_STATE).reset_index(drop=True)

    embeddings_path = Path(
        os.environ.get(
            "BMJ_ENCOUNTER_EMBEDDINGS",
            DATA_ROOT / "encounter_embeddings.parquet",
        )
    )
    embedding_features = load_note_embedding_features(embeddings_path)
    if embedding_features is not None:
        df = df.merge(
            embedding_features,
            left_on='patient_id',
            right_on='patient_id_hashed',
            how='left',
        )
        df = df.drop(columns=['patient_id_hashed'], errors='ignore')
        matched = df['note_embedding_count'].notna().sum()
        if matched == 0:
            print('WARNING: encounter embeddings merged but no patient identifiers matched; verify hashing.')
            drop_cols = [c for c in df.columns if c.startswith('note_emb_')] + ['umap_x', 'umap_y', 'note_embedding_count']
            df = df.drop(columns=drop_cols, errors='ignore')
        else:
            df['note_embedding_count'] = df['note_embedding_count'].fillna(0)

    # unpack state_json
    state = pd.json_normalize(df["state_json"].map(json.loads))
    state.columns = [f"state_{c}" for c in state.columns]
    df = pd.concat([df.reset_index(drop=True), state], axis=1)

    base_cols = [
        "age",
        "dual_eligible",
        "ed_visits_90d",
        "hosp_admits_180d",
        "high_util",
        "any_bh_sud",
        "sex",
        "race",
    ]
    for base in base_cols:
        combined = None
        for candidate in [f"state_{base}", f"{base}_x", f"{base}_y", base]:
            if candidate in df.columns:
                series = df[candidate]
                combined = series if combined is None else combined.where(combined.notna(), series)
        if combined is not None:
            df[base] = combined
    drop_cols = []
    for base in base_cols:
        for candidate in [f"{base}_x", f"{base}_y", f"state_{base}"]:
            if candidate in df.columns:
                drop_cols.append(candidate)
    df.drop(columns=drop_cols, errors="ignore", inplace=True)

    if "action_mask" in df.columns:
        df["available_actions"] = df["action_mask"].apply(
            lambda x: float(sum(x)) if isinstance(x, (list, tuple, np.ndarray)) else np.nan
        )

    return df


def prepare_features(
    df: pd.DataFrame,
) -> Tuple[
    pd.DataFrame,
    pd.DataFrame,
    pd.Series,
    List[str],
    List[str],
    List[str],
    List[str],
]:
    df = df.copy()
    df["reward_binary"] = (df["reward"] == -1).astype(int)

    exclude_cols = {
        "reward",
        "reward_binary",
        "state_json",
        "next_state_json",
        "patient_id",
        "episode_id",
        "action_mask",
        "done",
    }
    feature_cols_full = [c for c in df.columns if c not in exclude_cols]
    feature_cols_base = [c for c in feature_cols_full if c != "action_id"]

    cat_cols_full = [
        c
        for c in feature_cols_full
        if df[c].dtype == "object" or str(df[c].dtype).startswith("category")
    ]
    cat_cols_base = [c for c in feature_cols_base if c in cat_cols_full]

    for col in cat_cols_full:
        df[col] = df[col].astype(str)
        df[col] = df[col].replace({"nan": "__missing__", "None": "__missing__"})

    num_cols_full = [
        c
        for c in feature_cols_full
        if c not in cat_cols_full and pd.api.types.is_numeric_dtype(df[c])
    ]
    num_cols_base = [c for c in num_cols_full if c in feature_cols_base]

    X_full = df[feature_cols_full].copy()
    X_base = df[feature_cols_base].copy()
    y = df["reward_binary"].astype(np.float32)

    return X_full, X_base, y, num_cols_full, cat_cols_full, cat_cols_base, num_cols_base


def build_preprocessor(num_cols: List[str], cat_cols: List[str]) -> ColumnTransformer:
    num_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )

    cat_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="most_frequent")),
            (
                "encode",
                OneHotEncoder(handle_unknown="ignore", sparse_output=True),
            ),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", num_pipeline, num_cols),
            ("cat", cat_pipeline, cat_cols),
        ],
        remainder="drop",
        sparse_threshold=0.3,
    )


def build_tab_arrays(
    df: pd.DataFrame,
    num_cols: List[str],
    cat_cols: List[str],
) -> Tuple[np.ndarray, np.ndarray, List[int], List[Dict[str, int]]]:
    if num_cols:
        num_vals = df[num_cols].fillna(0.0).to_numpy(dtype=np.float32)
        mean = num_vals.mean(axis=0, keepdims=True)
        std = num_vals.std(axis=0, keepdims=True)
        std = np.where(std < 1e-6, 1.0, std)
        num_array = (num_vals - mean) / std
    else:
        num_array = np.zeros((len(df), 1), dtype=np.float32)

    cat_arrays = []
    cardinals = []
    mappings: List[Dict[str, int]] = []
    for col in cat_cols:
        values = df[col].fillna("__missing__").astype(str)
        codes, uniques = pd.factorize(values, sort=True)
        codes = np.where(codes < 0, len(uniques), codes)
        cat_arrays.append(codes)
        cardinals.append(len(uniques))
        mappings.append({str(val): idx for idx, val in enumerate(uniques)})
    if cat_arrays:
        cat_array = np.stack(cat_arrays, axis=1).astype(np.int64)
    else:
        cat_array = np.zeros((len(df), 1), dtype=np.int64)
        cardinals = [1]
        mappings = [{"__missing__": 0}]
    return num_array, cat_array, cardinals, mappings


def predict_tabtransformer(
    model: TabTransformer,
    X_num: np.ndarray,
    X_cat: np.ndarray,
    batch_size: int = 1024,
) -> np.ndarray:
    device = next(model.parameters()).device
    dataset = TabDataset(X_num, X_cat, np.zeros(len(X_num)))
    loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=False)
    preds = []
    model.eval()
    with torch.no_grad():
        for xb_num, xb_cat, _ in loader:
            prob = torch.sigmoid(model(xb_num.to(device), xb_cat.to(device)))
            preds.append(prob.cpu().numpy())
    return np.concatenate(preds)


def predict_all_actions_tab(
    model: TabTransformer,
    X_num: np.ndarray,
    X_cat: np.ndarray,
    actions: np.ndarray,
    action_col_idx: int,
    action_mapping: Dict[str, int],
) -> np.ndarray:
    q = np.zeros((len(X_num), len(actions)))
    for i, action in enumerate(actions):
        X_cat_mod = X_cat.copy()
        code = action_mapping.get(str(int(action)))
        if code is None:
            code = action_mapping.get(str(action))
        if code is None:
            code = action_mapping.get("__missing__", 0)
        X_cat_mod[:, action_col_idx] = code
        q[:, i] = predict_tabtransformer(model, X_num, X_cat_mod)
    return q


def train_catboost_classifier(
    X: pd.DataFrame,
    y: np.ndarray,
    train_idx: np.ndarray,
    val_idx: np.ndarray,
    cat_cols: List[str],
    iterations: int = 800,
    depth: int = 8,
    lr: float = 0.05,
) -> Tuple[CatBoostClassifier, Dict[str, float]]:
    X_cat = X.copy()
    for col in cat_cols:
        X_cat[col] = X_cat[col].astype(str)
    cat_indices = [X_cat.columns.get_loc(col) for col in cat_cols]
    model = CatBoostClassifier(
        iterations=iterations,
        depth=depth,
        learning_rate=lr,
        loss_function="Logloss",
        eval_metric="AUC",
        random_seed=RANDOM_STATE,
        verbose=False,
    )
    model.fit(
        X_cat.iloc[train_idx],
        y[train_idx],
        cat_features=cat_indices,
        eval_set=(X_cat.iloc[val_idx], y[val_idx]),
        verbose=False,
    )
    val_pred = model.predict_proba(X_cat.iloc[val_idx])[:, 1]
    metrics = {
        "roc_auc": float(roc_auc_score(y[val_idx], val_pred)),
        "average_precision": float(average_precision_score(y[val_idx], val_pred)),
        "brier": float(brier_score_loss(y[val_idx], val_pred)),
    }
    return model, metrics


def predict_all_actions_catboost(
    model: CatBoostClassifier,
    X: pd.DataFrame,
    actions: np.ndarray,
    action_col: str,
    cat_cols: List[str],
) -> np.ndarray:
    q = np.zeros((len(X), len(actions)))
    base_data = X.copy()
    for col in cat_cols:
        base_data[col] = base_data[col].astype(str)
    cat_indices = [base_data.columns.get_loc(col) for col in cat_cols]
    for i, action in enumerate(actions):
        X_mod = base_data.copy()
        X_mod[action_col] = str(int(action))
        q[:, i] = model.predict_proba(X_mod)[:, 1]
    return q


def stage_one(pre: ColumnTransformer, X_train: pd.DataFrame) -> Tuple[TruncatedSVD, Dict]:
    Z_train = pre.transform(X_train)
    svd = TruncatedSVD(n_components=min(16, Z_train.shape[1] - 1), random_state=RANDOM_STATE)
    svd.fit(Z_train)
    feature_names = pre.get_feature_names_out()
    comp_summary = {}
    for i, comp in enumerate(svd.components_):
        idx = np.argsort(np.abs(comp))[::-1][:8]
        comp_summary[f"component_{i}"] = [
            {"feature": feature_names[j], "loading": float(comp[j])} for j in idx
        ]
    summary = {
        "explained_variance_ratio": svd.explained_variance_ratio_.tolist(),
        "component_top_features": comp_summary,
    }
    return svd, summary


def stage_two(
    pre: ColumnTransformer,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_calib: pd.DataFrame,
    y_calib: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> Tuple[LogisticRegression, Dict, float]:
    Z_train = pre.transform(X_train)
    clf = LogisticRegression(
        max_iter=2000,
        solver="saga",
        random_state=RANDOM_STATE,
    )
    clf.fit(Z_train, y_train)

    Z_calib = pre.transform(X_calib)
    Z_test = pre.transform(X_test)

    prob_calib = clf.predict_proba(Z_calib)[:, 1]
    prob_test = clf.predict_proba(Z_test)[:, 1]

    safe_scores = prob_calib[y_calib == 0]
    if len(safe_scores) == 0:
        tau = float(np.quantile(prob_calib, 1 - ALPHA))
    else:
        tau = float(np.quantile(safe_scores, 1 - ALPHA))

    preds_test = (prob_test >= 0.5).astype(int)
    safe_mask = prob_test <= tau

    metrics = {
        "roc_auc": float(roc_auc_score(y_test, prob_test)),
        "average_precision": float(average_precision_score(y_test, prob_test)),
        "brier": float(brier_score_loss(y_test, prob_test)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, preds_test)),
        "tau": tau,
        "coverage": float(safe_mask.mean()),
        "safe_harm_rate": float(y_test[safe_mask].mean() if safe_mask.any() else math.nan),
        "unsafe_harm_rate": float(y_test[~safe_mask].mean() if (~safe_mask).any() else math.nan),
    }

    tn, fp, fn, tp = confusion_matrix(y_test, preds_test).ravel()
    metrics.update(
        {
            "confusion": {
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
                "tp": int(tp),
            }
        }
    )

    precision, recall, thresholds = precision_recall_curve(y_test, prob_test)
    metrics["pr_curve"] = {
        "precision": precision.tolist(),
        "recall": recall.tolist(),
        "thresholds": thresholds.tolist(),
    }

    return clf, metrics, tau


def fit_baseline_model(
    pre: ColumnTransformer,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> Tuple[LogisticRegression, Dict[str, float]]:
    Z_train = pre.transform(X_train)
    baseline_clf = LogisticRegression(
        max_iter=2000,
        solver="saga",
        random_state=RANDOM_STATE,
    )
    baseline_clf.fit(Z_train, y_train)

    Z_test = pre.transform(X_test)
    prob = baseline_clf.predict_proba(Z_test)[:, 1]
    preds = (prob >= 0.5).astype(int)
    metrics = {
        "roc_auc": float(roc_auc_score(y_test, prob)),
        "average_precision": float(average_precision_score(y_test, prob)),
        "brier": float(brier_score_loss(y_test, prob)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, preds)),
    }
    return baseline_clf, metrics


def fit_propensity_model(
    pre: ColumnTransformer,
    X: pd.DataFrame,
    actions: pd.Series,
) -> Tuple[LogisticRegression, np.ndarray]:
    Z = pre.transform(X)
    prop_clf = LogisticRegression(
        max_iter=1000,
        multi_class="multinomial",
        solver="lbfgs",
    )
    prop_clf.fit(Z, actions)
    propensity = prop_clf.predict_proba(Z)
    return prop_clf, propensity


def predict_all_actions(
    clf: LogisticRegression,
    pre: ColumnTransformer,
    X: pd.DataFrame,
    actions: np.ndarray,
) -> np.ndarray:
    probs = np.zeros((len(X), len(actions)))
    for idx, action in enumerate(actions):
        X_mod = X.copy()
        X_mod["action_id"] = action
        Z = pre.transform(X_mod)
        probs[:, idx] = clf.predict_proba(Z)[:, 1]
    return probs


def compute_risk_adjusted_metrics(
    df: pd.DataFrame,
    y: np.ndarray,
    actions: np.ndarray,
    baseline_prob: np.ndarray,
    propensity: np.ndarray,
    q_probs: np.ndarray,
) -> Dict[str, Dict[str, float]]:
    eps = 1e-3
    results: Dict[str, Dict[str, float]] = {}
    n = len(df)
    for idx, action in enumerate(actions):
        mask = df["action_id"].values == action
        observed = float(y[mask].mean()) if mask.any() else math.nan
        expected = float(baseline_prob[mask].mean()) if mask.any() else math.nan
        if expected is None or math.isnan(expected) or expected <= 0:
            std_ratio = math.nan
        else:
            std_ratio = float(observed / expected)

        pi = np.clip(propensity[:, idx], eps, 1.0)
        indicator = (df["action_id"].values == action).astype(float)
        q = q_probs[:, idx]
        dr_values = q + indicator * (y - q) / pi
        dr_est = float(dr_values.mean())
        dr_se = float(dr_values.std(ddof=1) / math.sqrt(n)) if n > 1 else math.nan

        results[ACTION_NAMES.get(action, str(action))] = {
            "observed_harm": observed,
            "expected_harm": expected,
            "standardised_ratio": std_ratio,
            "dr_estimate": dr_est,
            "dr_se": dr_se,
            "propensity_min": float(pi.min()),
            "propensity_median": float(np.median(pi)),
        }
    return results


def group_risk_metrics(
    df: pd.DataFrame,
    prob: np.ndarray,
    tau: float,
    group_cols: List[str],
) -> Dict[str, Dict[str, Dict[str, float]]]:
    result: Dict[str, Dict[str, Dict[str, float]]] = {}
    for col in group_cols:
        if col not in df.columns:
            continue
        stats: Dict[str, Dict[str, float]] = {}
        for value, sdf in df.groupby(col):
            idx = sdf.index
            scores = prob[idx]
            y = (sdf["reward"] == -1).astype(int)
            safe_mask = scores <= tau
            stats[str(value)] = {
                "count": int(len(sdf)),
                "coverage": float(safe_mask.mean() if len(sdf) else math.nan),
                "mean_risk": float(scores.mean()),
                "harm_rate": float(y.mean() if len(sdf) else math.nan),
                "safe_harm_rate": float(y[safe_mask].mean() if safe_mask.any() else math.nan),
            }
        result[col] = stats
    return result


def stage_three(
    pre: ColumnTransformer,
    clf: LogisticRegression,
    X_sample: pd.DataFrame,
    y_sample: pd.Series,
) -> Dict:
    Z_sample = pre.transform(X_sample)
    feature_names = pre.get_feature_names_out()

    coef = clf.coef_[0]
    order_pos = np.argsort(-coef)
    order_neg = np.argsort(coef)
    coef_summary = {
        "top_positive": [
            {"feature": feature_names[i], "coef": float(coef[i])} for i in order_pos[:10]
        ],
        "top_negative": [
            {"feature": feature_names[i], "coef": float(coef[i])} for i in order_neg[:10]
        ],
    }

    n_repeat = 5
    perm = permutation_importance(
        clf,
        Z_sample,
        y_sample,
        n_repeats=n_repeat,
        random_state=RANDOM_STATE,
        scoring="roc_auc",
    )
    order_perm = np.argsort(-perm.importances_mean)
    perm_summary = [
        {
            "feature": feature_names[i],
            "importance_mean": float(perm.importances_mean[i]),
            "importance_std": float(perm.importances_std[i]),
        }
        for i in order_perm[:15]
    ]

    # SparsePCA for interpretable factors
    dense_sample = Z_sample
    if sparse.issparse(dense_sample):
        dense_sample = dense_sample.toarray()
    spca = SparsePCA(n_components=min(6, dense_sample.shape[1]), random_state=RANDOM_STATE)
    spca.fit(dense_sample)
    spca_summary = {}
    for i, comp in enumerate(spca.components_):
        idx = np.argsort(np.abs(comp))[::-1][:8]
        spca_summary[f"factor_{i}"] = [
            {"feature": feature_names[j], "loading": float(comp[j])} for j in idx
        ]

    return {
        "coefficients": coef_summary,
        "permutation_importance": perm_summary,
        "sparse_pca": spca_summary,
    }


def stage_four(
    df: pd.DataFrame,
    prob: np.ndarray,
    tau: float,
    group_cols: List[str],
) -> Dict:
    df = df.copy()
    df["prob_harm"] = prob
    action_summary = {}
    for action_id, sdf in df.groupby("action_id"):
        safe_mask = sdf["prob_harm"] <= tau
        action_summary[ACTION_NAMES.get(action_id, str(action_id))] = {
            "count": int(len(sdf)),
            "mean_risk": float(sdf["prob_harm"].mean()),
            "harm_rate": float((sdf["reward"] == -1).mean()),
            "coverage": float(safe_mask.mean()),
            "safe_harm_rate": float((sdf.loc[safe_mask, "reward"] == -1).mean() if safe_mask.any() else math.nan),
        }

    subgroup_summary = group_risk_metrics(df, prob, tau, group_cols)

    return {
        "action_summary": action_summary,
        "subgroup_summary": subgroup_summary,
    }


def summarise_action_context(
    df: pd.DataFrame,
    num_cols: List[str],
    actions: np.ndarray,
) -> Dict[str, List[Dict[str, float]]]:
    context: Dict[str, List[Dict[str, float]]] = {}
    overall_means = df[num_cols].mean()
    overall_std = df[num_cols].std().replace(0, np.nan)
    for action in actions:
        mask = df["action_id"] == action
        if not mask.any():
            continue
        subset_means = df.loc[mask, num_cols].mean()
        delta = (subset_means - overall_means) / overall_std
        delta = delta.sort_values(key=lambda s: s.abs(), ascending=False)
        entries = []
        for feature, zscore in delta.iloc[:5].items():
            entries.append({"feature": feature, "zscore": float(zscore)})
        context[ACTION_NAMES.get(action, str(action))] = entries
    return context


def build_stress_tests(df: pd.DataFrame, tau: float, out_path: Path) -> Dict[str, int]:
    df = df.copy()
    df["prob_harm"] = df["prob_harm"].astype(float)
    df["action_name"] = df["action_id"].map(ACTION_NAMES)

    # --- High risk, no harm cohort ---
    high_candidates = (
        df[df["reward"] == 0]
        .sort_values("prob_harm", ascending=False)
        .assign(_row_id=lambda d: d.index)
    )
    high_cut = max(tau, 0.6)
    very_high = high_candidates[high_candidates["prob_harm"] >= 0.90].head(40)
    high_band = high_candidates[
        (high_candidates["prob_harm"] >= high_cut) & (high_candidates["prob_harm"] < 0.90)
    ].head(40)
    high_risk_no_harm = pd.concat([very_high, high_band], ignore_index=False)
    if len(high_risk_no_harm) < 80:
        filler = high_candidates[
            ~high_candidates["_row_id"].isin(high_risk_no_harm["_row_id"])
        ].head(80 - len(high_risk_no_harm))
        high_risk_no_harm = pd.concat([high_risk_no_harm, filler], ignore_index=False)
    high_risk_no_harm = high_risk_no_harm.drop(columns=["_row_id"], errors="ignore").head(80)

    # --- Low risk harm cohort (lowest risk harms overall) ---
    harm_candidates = (
        df[df["reward"] == -1]
        .sort_values("prob_harm", ascending=True)
        .assign(_row_id=lambda d: d.index)
    )
    low_risk_harm = harm_candidates.head(120)
    if tau > 0:
        truly_low = harm_candidates[harm_candidates["prob_harm"] < tau].head(60)
        low_risk_harm = pd.concat([truly_low, harm_candidates.head(120)], ignore_index=True)
    low_risk_harm = (
        low_risk_harm.drop_duplicates(subset=["_row_id"])
        .drop(columns=["_row_id"], errors="ignore")
        .head(80)
    )

    # --- Conflicting signals: high acuity + high tele-readiness + mid risk band ---
    if {"acuity_score", "telehealth_ready"}.issubset(df.columns):
        conflict_cases = df[
            (df["acuity_score"] >= 0.55)
            & (df["telehealth_ready"] >= 0.55)
            & (df["prob_harm"].between(max(tau, 0.45), 0.85))
        ].copy()
        if len(conflict_cases) < 80:
            extras = df[
                (df["acuity_score"] >= 0.55) & (df["telehealth_ready"] >= 0.55)
            ].copy()
            conflict_cases = pd.concat([conflict_cases, extras], ignore_index=True).drop_duplicates()
    else:
        conflict_cases = df.copy()
    conflict_cases = conflict_cases.sort_values("prob_harm", ascending=False).head(80)

    cols = [
        "patient_id",
        "action_name",
        "prob_harm",
        "reward",
        "acuity_score",
        "telehealth_ready",
        "social_risk",
        "behavioral_need",
        "engagement_score",
    ]
    available_cols = [c for c in cols if c in df.columns or c in conflict_cases.columns]
    stress_dir = out_path / "stress_tests"
    stress_dir.mkdir(parents=True, exist_ok=True)
    high_risk_no_harm.to_csv(
        stress_dir / "high_risk_no_harm.csv", index=False, columns=[c for c in available_cols if c in high_risk_no_harm.columns]
    )
    low_risk_harm.to_csv(
        stress_dir / "low_risk_harm.csv", index=False, columns=[c for c in available_cols if c in low_risk_harm.columns]
    )
    conflict_cases.to_csv(
        stress_dir / "conflicting_signals.csv", index=False, columns=[c for c in available_cols if c in conflict_cases.columns]
    )

    return {
        "high_risk_no_harm": int(len(high_risk_no_harm)),
        "low_risk_harm": int(len(low_risk_harm)),
        "conflicting_signals": int(len(conflict_cases)),
    }


def plot_risk_distribution(df: pd.DataFrame, tau: float, fig_path: Path) -> None:
    plt.figure(figsize=(6, 4))
    safe_mask = df["prob_harm"] <= tau
    plt.hist(
        df.loc[safe_mask, "prob_harm"],
        bins=40,
        alpha=0.7,
        label="within-safe-set",
        color="#2b8cbe",
        density=True,
    )
    plt.hist(
        df.loc[~safe_mask, "prob_harm"],
        bins=40,
        alpha=0.6,
        label="outside-safe-set",
        color="#f03b20",
        density=True,
    )
    plt.axvline(tau, color="black", linestyle="--", linewidth=1.2, label=f"tau={tau:.3f}")
    plt.gca().yaxis.set_major_formatter(PercentFormatter(1))
    plt.xlabel("Predicted harm probability")
    plt.ylabel("Density")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()


def plot_action_risk(df: pd.DataFrame, tau: float, fig_path: Path) -> None:
    summary = []
    for action_id, sdf in df.groupby("action_id"):
        summary.append(
            {
                "action": ACTION_NAMES.get(action_id, str(action_id)),
                "mean_risk": sdf["prob_harm"].mean(),
                "coverage": (sdf["prob_harm"] <= tau).mean(),
            }
        )
    summary_df = pd.DataFrame(summary).sort_values("mean_risk")
    plt.figure(figsize=(7, 4))
    plt.barh(summary_df["action"], summary_df["mean_risk"], color="#377eb8", alpha=0.8)
    plt.xlabel("Mean predicted harm probability")
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()


def plot_standardised_harm(risk_adj: Dict[str, Dict[str, float]], fig_path: Path) -> None:
    df_plot = pd.DataFrame(
        [
            {
                "action": action,
                "ratio": metrics.get("standardised_ratio"),
                "dr": metrics.get("dr_estimate"),
            }
            for action, metrics in risk_adj.items()
        ]
    ).dropna(subset=["ratio"])
    if df_plot.empty:
        warnings.warn("Risk-adjusted plot skipped: insufficient data")
        return
    df_plot = df_plot.sort_values("ratio")
    plt.figure(figsize=(7, 4))
    plt.barh(df_plot["action"], df_plot["ratio"], color="#4daf4a", alpha=0.8)
    plt.axvline(1.0, color="black", linestyle="--", linewidth=1.0)
    plt.xlabel("Risk-standardised harm ratio (obs/expected)")
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()


def plot_benefit_ratio(benefit_adj: Dict[str, Dict[str, float]], fig_path: Path) -> None:
    df_plot = pd.DataFrame(
        [
            {
                "action": action,
                "ratio": metrics.get("standardised_ratio"),
            }
            for action, metrics in benefit_adj.items()
        ]
    ).dropna(subset=["ratio"])
    if df_plot.empty:
        warnings.warn("Benefit-adjusted plot skipped: insufficient data")
        return
    df_plot = df_plot.sort_values("ratio")
    plt.figure(figsize=(7, 4))
    plt.barh(df_plot["action"], df_plot["ratio"], color="#984ea3", alpha=0.8)
    plt.axvline(1.0, color="black", linestyle="--", linewidth=1.0)
    plt.xlabel("Benefit-standardised ratio (obs/expected)")
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()

def main() -> None:
    seed_everything()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    data_path = Path(os.environ.get("BMJ_RL_PATH", DEFAULT_DATA_PATH))
    df = load_dataset(data_path, sample=SAMPLE_SIZE)

    (
        X_full,
        X_base,
        y,
        num_cols_full,
        cat_cols_full,
        cat_cols_base,
        num_cols_base,
    ) = prepare_features(df)
    group_cols = ["sex", "race", "high_util", "any_bh_sud"]
    indices = np.arange(len(df))
    train_idx, temp_idx, y_train, y_temp = train_test_split(
        indices, y, test_size=0.4, stratify=y, random_state=RANDOM_STATE
    )
    calib_idx, test_idx, y_calib, y_test = train_test_split(
        temp_idx, y_temp, test_size=0.5, stratify=y_temp, random_state=RANDOM_STATE
    )

    X_train_full = X_full.iloc[train_idx]
    X_calib_full = X_full.iloc[calib_idx]
    X_test_full = X_full.iloc[test_idx]

    X_train_base = X_base.iloc[train_idx]
    X_calib_base = X_base.iloc[calib_idx]
    X_test_base = X_base.iloc[test_idx]

    pre_full = build_preprocessor(num_cols_full, cat_cols_full)
    pre_full.fit(X_train_full)

    pre_base = build_preprocessor(num_cols_base, cat_cols_base)
    pre_base.fit(X_train_base)

    svd, stage1_summary = stage_one(pre_full, X_train_full)

    clf, stage2_metrics_logit, tau_logit = stage_two(
        pre_full,
        X_train_full,
        y_train,
        X_calib_full,
        y_calib,
        X_test_full,
        y_test,
    )

    y_array = y.to_numpy(dtype=np.float32)

    X_full_cat = X_full.copy()
    X_base_cat = X_base.copy()
    for col in cat_cols_full:
        X_full_cat[col] = X_full_cat[col].astype(str)
    for col in cat_cols_base:
        X_base_cat[col] = X_base_cat[col].astype(str)

    harm_cb, harm_cb_metrics = train_catboost_classifier(
        X_full_cat, y_array, train_idx, calib_idx, cat_cols_full
    )
    prob_all = harm_cb.predict_proba(X_full_cat)[:, 1]
    prob_calib = prob_all[calib_idx]
    prob_test = prob_all[test_idx]

    safe_scores = prob_calib[y_calib.to_numpy() == 0]
    tau = float(np.quantile(safe_scores, 1 - ALPHA)) if len(safe_scores) else float(
        np.quantile(prob_calib, 1 - ALPHA)
    )

    preds_test = (prob_test >= 0.5).astype(int)
    safe_mask = prob_test <= tau
    stage2_metrics_cb = {
        "roc_auc": float(roc_auc_score(y_test, prob_test)),
        "average_precision": float(average_precision_score(y_test, prob_test)),
        "brier": float(brier_score_loss(y_test, prob_test)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, preds_test)),
        "tau": tau,
        "coverage": float(safe_mask.mean()),
        "safe_harm_rate": float(y_test[safe_mask].mean() if safe_mask.any() else math.nan),
        "unsafe_harm_rate": float(y_test[~safe_mask].mean() if (~safe_mask).any() else math.nan),
        "confusion": {
            "tn": int(((1 - y_test) * (1 - preds_test)).sum()),
            "fp": int(((1 - y_test) * preds_test).sum()),
            "fn": int((y_test * (1 - preds_test)).sum()),
            "tp": int((y_test * preds_test).sum()),
        },
    }
    precision_cb, recall_cb, thresholds_cb = precision_recall_curve(y_test, prob_test)
    stage2_metrics_cb["pr_curve"] = {
        "precision": precision_cb.tolist(),
        "recall": recall_cb.tolist(),
        "thresholds": thresholds_cb.tolist(),
    }

    df_model = df.copy()
    df_model["prob_harm"] = prob_all

    group_metrics = group_risk_metrics(df_model, prob_all, tau, group_cols)

    sample_size = min(8000, len(X_calib_full))
    sample_idx = np.random.choice(len(X_calib_full), size=sample_size, replace=False)
    X_sample = X_calib_full.iloc[sample_idx]
    y_sample = y_calib.iloc[sample_idx]
    stage3_summary = stage_three(pre_full, clf, X_sample, y_sample)

    stage4_summary = stage_four(df_model, prob_all, tau, group_cols)

    baseline_cb, baseline_cb_metrics = train_catboost_classifier(
        X_base_cat, y_array, train_idx, calib_idx, cat_cols_base
    )
    baseline_prob = baseline_cb.predict_proba(X_base_cat)[:, 1]

    prop_clf, propensity = fit_propensity_model(
        pre_base,
        X_base,
        df["action_id"].astype(int),
    )
    actions = prop_clf.classes_.astype(int)

    q_probs = predict_all_actions_catboost(
        harm_cb,
        X_full_cat,
        actions,
        "action_id",
        cat_cols_full,
    )

    risk_adjusted = compute_risk_adjusted_metrics(
        df_model,
        y_array,
        actions,
        baseline_prob,
        propensity,
        q_probs,
    )

    benefit = (df["done"] == 1).astype(np.float32).to_numpy()
    benefit_cb, benefit_cb_metrics = train_catboost_classifier(
        X_full_cat, benefit, train_idx, calib_idx, cat_cols_full
    )
    benefit_prob = benefit_cb.predict_proba(X_full_cat)[:, 1]

    benefit_logit = LogisticRegression(max_iter=2000, solver="lbfgs")
    X_train_base_tr = pre_base.transform(X_base.iloc[train_idx])
    X_test_base_tr = pre_base.transform(X_base.iloc[test_idx])
    benefit_logit.fit(X_train_base_tr, benefit[train_idx])
    baseline_benefit = benefit_logit.predict_proba(pre_base.transform(X_base))[:, 1]
    benefit_logit_metrics = {
        "roc_auc": float(roc_auc_score(benefit[test_idx], benefit_logit.predict_proba(X_test_base_tr)[:, 1])),
        "average_precision": float(average_precision_score(benefit[test_idx], benefit_logit.predict_proba(X_test_base_tr)[:, 1])),
        "brier": float(brier_score_loss(benefit[test_idx], benefit_logit.predict_proba(X_test_base_tr)[:, 1])),
    }
    benefit_adjusted = compute_risk_adjusted_metrics(
        df_model,
        benefit,
        actions,
        baseline_benefit,
        propensity,
        predict_all_actions_catboost(
            benefit_cb,
            X_full_cat,
            actions,
            "action_id",
            cat_cols_full,
        ),
    )

    action_context = summarise_action_context(df_model, num_cols_full, actions)

    stress_counts = build_stress_tests(df_model, tau, RESULTS_DIR)

    plot_risk_distribution(df_model, tau, FIGURES_DIR / "risk_distribution.png")
    plot_action_risk(df_model, tau, FIGURES_DIR / "action_mean_risk.png")
    plot_standardised_harm(risk_adjusted, FIGURES_DIR / "risk_standardised_ratio.png")
    plot_benefit_ratio(benefit_adjusted, FIGURES_DIR / "benefit_standardised_ratio.png")

    summary = {
        "sample_size": int(len(df_model)),
        "harm_rate": float((df_model["reward"] == -1).mean()),
        "stage1": stage1_summary,
        "stage2": {
            "logistic": stage2_metrics_logit,
            "catboost": stage2_metrics_cb,
        },
        "stage3": stage3_summary,
        "stage4": stage4_summary,
        "baseline": {
            "catboost": baseline_cb_metrics,
        },
        "risk_adjusted": risk_adjusted,
        "benefit_adjusted": benefit_adjusted,
        "action_context": action_context,
        "group_metrics": group_metrics,
        "benefit_model": {
            "catboost": benefit_cb_metrics,
            "logistic_base": benefit_logit_metrics,
        },
        "numeric_columns": num_cols_full,
        "categorical_columns": cat_cols_full,
        "propensity_classes": actions.tolist(),
        "tau": tau,
        "stress_cases": stress_counts,
    }

    with open(RESULTS_DIR / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    # export embeddings for a small slice
    latent = svd.transform(pre_full.transform(X_sample))
    latent_df = pd.DataFrame(latent, columns=[f"latent_{i}" for i in range(latent.shape[1])])
    latent_df["reward"] = y_sample.values
    latent_df.to_parquet(RESULTS_DIR / "latent_sample.parquet", index=False)

    pd.DataFrame.from_dict(risk_adjusted, orient="index").to_csv(
        RESULTS_DIR / "risk_adjusted_summary.csv"
    )
    pd.DataFrame.from_dict(benefit_adjusted, orient="index").to_csv(
        RESULTS_DIR / "benefit_adjusted_summary.csv"
    )

    # combine summary for paper convenience
    key_metrics = {
        "sample_size": summary["sample_size"],
        "harm_rate": summary["harm_rate"],
        "roc_auc": summary["stage2"]["catboost"]["roc_auc"],
        "average_precision": summary["stage2"]["catboost"]["average_precision"],
        "brier": summary["stage2"]["catboost"]["brier"],
        "tau": tau,
        "coverage": summary["stage2"]["catboost"]["coverage"],
        "safe_harm_rate": summary["stage2"]["catboost"].get("safe_harm_rate"),
    }
    with open(RESULTS_DIR / "key_metrics.json", "w") as f:
        json.dump(key_metrics, f, indent=2)

    print(json.dumps(key_metrics, indent=2))


if __name__ == "__main__":
    main()
