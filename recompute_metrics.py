import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer

REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_ROOT = REPO_ROOT.parents[1] / "data" / "export_out" / "rl"
DATA_ROOT = Path(os.environ.get("BMJ_DATA_ROOT", DEFAULT_DATA_ROOT))
DATA_PATH = DATA_ROOT / "trajectories_enriched.parquet"
RESULTS_DIR = REPO_ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

SAMPLE_SIZE = 250_000
RANDOM_STATE = 7
SAFE_ALPHA = 0.10

ACTION_NAMES = {
    0: "Community health worker visit",
    1: "Benefits navigation",
    2: "Social support navigation",
    3: "Behavioural escalation",
    4: "Primary care escalation",
    5: "Self-directed coaching",
    6: "Pharmacy review",
    7: "Telehealth follow-up",
    8: "Defer",
}


def load_sample():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"trajectories_enriched.parquet not found at {DATA_PATH}. "
            "Set BMJ_DATA_ROOT to the directory containing the parquet exports."
        )
    df = pd.read_parquet(DATA_PATH)
    if len(df) > SAMPLE_SIZE:
        df = df.sample(SAMPLE_SIZE, random_state=RANDOM_STATE)
    df["reward_binary"] = (df["reward"] == -1).astype(int)
    return df


def build_pipeline(feature_cols, categorical_cols):
    numeric_cols = [c for c in feature_cols if c not in categorical_cols]
    numeric_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("encode", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocess = ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_cols),
            ("cat", categorical_pipeline, categorical_cols),
        ]
    )
    clf = LogisticRegression(
        max_iter=2000,
        solver="saga",
        n_jobs=-1,
        verbose=0,
        C=0.5,
    )
    return Pipeline([
        ("pre", preprocess),
        ("clf", clf),
    ])


def draw_horizontal_bar(filename, labels, values, xlabel, color="#377eb8", ref_line=None):
    width, height = 900, 450
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    margin_left, margin_top = 180, 40
    bar_height = 40
    spacing = 35
    max_val = max(values) * 1.05
    for i, (label, val) in enumerate(zip(labels, values)):
        top = margin_top + i * (bar_height + spacing)
        bottom = top + bar_height
        start = margin_left
        end = margin_left + int((width - margin_left - 60) * (val / max_val))
        draw.rectangle([(start, top), (end, bottom)], fill=color)
        draw.rectangle([(start, top), (start + width - margin_left - 60, bottom)], outline="black", width=1)
        draw.text((20, top + bar_height / 4), label, fill="black", font=font)
        draw.text((end + 5, top + bar_height / 4), f"{val:.3f}", fill="black", font=font)
    draw.line((margin_left, height - 40, width - 40, height - 40), fill="black", width=1)
    draw.text((width/2 - 60, height - 30), xlabel, fill="black", font=font)
    if ref_line is not None:
        x = margin_left + int((width - margin_left - 60) * (ref_line / max_val))
        draw.line((x, margin_top - 10, x, height - 60), fill="red", width=2)
    img.save(filename)


def draw_stacked_bar(filename, cohorts, proportions, colors, labels):
    width, height = 900, 450
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    margin_left, margin_top = 200, 40
    bar_height = 50
    spacing = 40
    for i, cohort in enumerate(cohorts):
        top = margin_top + i * (bar_height + spacing)
        left = margin_left
        draw.text((20, top + bar_height / 3), cohort, fill="black", font=font)
        for prop, color in zip(proportions[i], colors):
            width_seg = int((width - margin_left - 80) * prop)
            draw.rectangle([(left, top), (left + width_seg, top + bar_height)], fill=color)
            draw.rectangle([(left, top), (left + width_seg, top + bar_height)], outline="black", width=1)
            draw.text((left + 5, top + bar_height / 3), f"{prop*100:.1f}%", fill="black", font=font)
            left += width_seg
        draw.rectangle([(margin_left, top), (margin_left + width - margin_left - 80, top + bar_height)], outline="black", width=1)
    legend_top = margin_top + len(cohorts) * (bar_height + spacing) + 10
    for idx, (label, color) in enumerate(zip(labels, colors)):
        draw.rectangle([(margin_left, legend_top + idx * 25), (margin_left + 20, legend_top + idx * 25 + 20)], fill=color)
        draw.rectangle([(margin_left, legend_top + idx * 25), (margin_left + 20, legend_top + idx * 25 + 20)], outline="black")
        draw.text((margin_left + 30, legend_top + idx * 25), label, fill="black", font=font)
    img.save(filename)


def draw_distribution(filename, safe_probs, unsafe_probs):
    bins = np.linspace(0, 1, 41)
    safe_hist, _ = np.histogram(safe_probs, bins=bins)
    unsafe_hist, _ = np.histogram(unsafe_probs, bins=bins)
    safe_hist = safe_hist / safe_hist.sum()
    unsafe_hist = unsafe_hist / unsafe_hist.sum()
    width, height = 900, 450
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    margin_left, margin_bottom = 80, 60
    margin_top = 40
    plot_width = width - margin_left - 40
    plot_height = height - margin_top - margin_bottom
    max_val = max(max(safe_hist), max(unsafe_hist)) * 1.2
    for hist, color in [(safe_hist, "#2b8cbe"), (unsafe_hist, "#f03b20")]:
        points = []
        for i in range(len(hist)):
            x = margin_left + plot_width * (bins[i] / 1.0)
            y = margin_top + plot_height * (1 - hist[i] / max_val)
            points.append((x, y))
        points.append((margin_left + plot_width, margin_top + plot_height))
        points.insert(0, (margin_left, margin_top + plot_height))
        draw.polygon(points, fill=color + "55")
    draw.rectangle([(margin_left, margin_top), (margin_left + plot_width, margin_top + plot_height)], outline="black")
    draw.text((width/2 - 80, height - 30), "Predicted harm probability", fill="black", font=font)
    draw.text((15, height/2), "Density", fill="black", font=font)
    # legend
    draw.rectangle([(width - 200, margin_top + 20), (width - 180, margin_top + 40)], fill="#2b8cbe")
    draw.rectangle([(width - 200, margin_top + 50), (width - 180, margin_top + 70)], fill="#f03b20")
    draw.text((width - 170, margin_top + 22), "Safe set", fill="black", font=font)
    draw.text((width - 170, margin_top + 52), "Unsafe set", fill="black", font=font)
    img.save(filename)


def main():
    df = load_sample()
    exclude_cols = {
        "reward",
        "reward_binary",
        "state_json",
        "next_state_json",
        "patient_id",
        "episode_id",
        "action_mask",
        "done",
        "internal_id",
        "source_system",
    }
    feature_cols = [c for c in df.columns if c not in exclude_cols]
    categorical_cols = [c for c in feature_cols if df[c].dtype == "object" or str(df[c].dtype).startswith("category")]
    base_feature_cols = [c for c in feature_cols if c != "action_id"]
    base_categorical_cols = [c for c in categorical_cols if c != "action_id"]

    X = df[feature_cols]
    y = df["reward_binary"].to_numpy()

    train_idx, temp_idx, y_train, y_temp = train_test_split(
        np.arange(len(df)), y, test_size=0.4, stratify=y, random_state=RANDOM_STATE
    )
    calib_idx, test_idx, y_calib, y_test = train_test_split(
        temp_idx, y[temp_idx], test_size=0.5, stratify=y[temp_idx], random_state=RANDOM_STATE
    )

    pipe_full = build_pipeline(feature_cols, categorical_cols)
    pipe_full.fit(X.iloc[train_idx], y_train)

    pred_test = pipe_full.predict_proba(X.iloc[test_idx])[:, 1]
    pred_calib = pipe_full.predict_proba(X.iloc[calib_idx])[:, 1]

    auc = roc_auc_score(y_test, pred_test)
    ap = average_precision_score(y_test, pred_test)
    brier = brier_score_loss(y_test, pred_test)

    safe_scores = pred_calib[y_calib == 0]
    tau = float(np.quantile(safe_scores, 1 - SAFE_ALPHA))
    safe_mask = pred_test <= tau
    coverage = safe_mask.mean()
    safe_harm_rate = y_test[safe_mask].mean() if safe_mask.any() else float("nan")
    unsafe_harm_rate = y_test[~safe_mask].mean() if (~safe_mask).any() else float("nan")

    metrics = {
        "roc_auc": float(auc),
        "average_precision": float(ap),
        "brier": float(brier),
        "tau": tau,
        "coverage": float(coverage),
        "safe_harm_rate": float(safe_harm_rate),
        "unsafe_harm_rate": float(unsafe_harm_rate),
    }

    with open(RESULTS_DIR / "summary_recomputed.json", "w") as f:
        json.dump(metrics, f, indent=2)

    feature_names = pipe_full.named_steps["pre"].get_feature_names_out()
    coefs = pipe_full.named_steps["clf"].coef_[0]
    coef_df = pd.DataFrame({"feature": feature_names, "coefficient": coefs})
    coef_df = coef_df.sort_values("coefficient", key=lambda s: s.abs(), ascending=False)
    coef_df.head(25).to_csv(RESULTS_DIR / "top_coefficients.csv", index=False)

    # Baseline model without action identifier
    pipe_base = build_pipeline(base_feature_cols, base_categorical_cols)
    pipe_base.fit(X.iloc[train_idx], y_train)
    baseline_pred = pipe_base.predict_proba(X.iloc[test_idx])[:, 1]

    # Action-level summaries
    action_names = df["action_id"].map(ACTION_NAMES)
    test_actions = action_names.iloc[test_idx]
    df_actions = pd.DataFrame(
        {
            "action": test_actions,
            "observed_harm": y_test,
            "predicted_harm": pred_test,
            "baseline_expected": baseline_pred,
        }
    )
    action_summary = df_actions.groupby("action").agg(
        observed_rate=("observed_harm", "mean"),
        predicted_rate=("predicted_harm", "mean"),
        baseline_expected=("baseline_expected", "mean"),
        count=("observed_harm", "size"),
    )
    action_summary["obs_exp_ratio"] = action_summary["observed_rate"] / action_summary["baseline_expected"].clip(lower=1e-6)
    action_summary.to_csv(RESULTS_DIR / "action_summary_recomputed.csv")

    global_probs = pipe_full.predict_proba(X)[:, 1]
    safe_global = (global_probs <= tau).sum()
    unsafe_global = len(X) - safe_global
    global_harm = y
    safe_mask_global = global_probs <= tau
    global_metrics = {
        "episodes": int(len(X)),
        "safe_episodes": int(safe_global),
        "unsafe_episodes": int(unsafe_global),
        "safe_rate": float(safe_global / len(X)),
        "safe_harm_rate": float(global_harm[safe_mask_global].mean()),
        "unsafe_harm_rate": float(global_harm[~safe_mask_global].mean()),
        "mean_pred_safe": float(global_probs[safe_mask_global].mean()),
        "mean_pred_unsafe": float(global_probs[~safe_mask_global].mean()),
    }
    with open(RESULTS_DIR / "global_safe_summary.json", "w") as f:
        json.dump(global_metrics, f, indent=2)

    # Figures
    draw_horizontal_bar(
        FIGURES_DIR / "figure2_mean_predicted_harm.png",
        list(action_summary.index),
        list(action_summary["predicted_rate"]),
        "Mean predicted harm probability",
        color="#377eb8",
    )
    draw_horizontal_bar(
        FIGURES_DIR / "figure3_obs_expected_ratio.png",
        list(action_summary.index),
        list(action_summary["obs_exp_ratio"]),
        "Observed / expected harm ratio",
        color="#4daf4a",
        ref_line=1.0,
    )

    # Figure 1: consensus outcomes by cohort
    consensus_path = Path(__file__).resolve().parent / "reviewer_packet_v2" / "reviewer_results_v2" / "stress_test_annotations_consensus_round2.csv"
    consensus = pd.read_csv(consensus_path)
    cohort_order = ["conflicting_signals", "high_risk_no_harm", "low_risk_harm"]
    cohort_labels = ["Conflicting signals", "High-risk no harm", "Low-risk harm"]
    proportions = []
    colors = ["#377eb8", "#ffbf00", "#f03b20"]
    labels = ["Fit", "Needs context", "Unsafe"]
    for cohort in cohort_order:
        subset = consensus[consensus["case_type"] == cohort]
        total = len(subset)
        fit = (subset["consensus_fit"].str.lower() == "yes").mean()
        unsure = (subset["consensus_fit"].str.lower() == "unsure").mean()
        unsafe = (subset["consensus_fit"].str.lower() == "no").mean()
        proportions.append((fit, unsure, unsafe))
    draw_stacked_bar(
        FIGURES_DIR / "figure1_consensus_outcomes.png",
        cohort_labels,
        proportions,
        colors,
        labels,
    )

    # Supplementary density figure
    draw_distribution(
        FIGURES_DIR / "figureS3_safe_density.png",
        safe_probs=safe_scores,
        unsafe_probs=pred_test[~safe_mask],
    )


if __name__ == "__main__":
    main()
