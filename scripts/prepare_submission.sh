#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PKG_DIR="$ROOT_DIR/submission_package"
rm -rf "$PKG_DIR" && mkdir -p "$PKG_DIR"
MAIN_FIGURES=("figure1_consensus_outcomes.png" "figure2_mean_predicted_harm.png" "figure3_obs_expected_ratio.png")
mkdir -p "$PKG_DIR/figures_main" "$PKG_DIR/figures_supplement"

# Manuscripts
for file in "$ROOT_DIR"/manuscript/bmj_manuscript_revised.* "$ROOT_DIR"/manuscript/bmj_supplementary_revised.*; do
  [[ -f "$file" ]] && cp -f "$file" "$PKG_DIR/"
done
cp -f "$ROOT_DIR"/manuscript/figure_plan.md "$PKG_DIR/" 2>/dev/null || true

# Aggregated results
mkdir -p "$PKG_DIR/results"
rsync -a --exclude='.DS_Store' "$ROOT_DIR/results/" "$PKG_DIR/results/" 2>/dev/null || true

# Figures
for fig in "${MAIN_FIGURES[@]}"; do
  [[ -f "$ROOT_DIR/figures/$fig" ]] && cp -f "$ROOT_DIR/figures/$fig" "$PKG_DIR/figures_main/"
done
rsync -a --exclude='.DS_Store' $(for fig in "${MAIN_FIGURES[@]}"; do printf -- "--exclude=%s " "$fig"; done) \
  "$ROOT_DIR/figures/" "$PKG_DIR/figures_supplement/" 2>/dev/null || true

# Reviewer packet / stress tests
mkdir -p "$PKG_DIR/reviewer_packet_v2"
rsync -a --exclude='.DS_Store' "$ROOT_DIR/reviewer_packet_v2/" "$PKG_DIR/reviewer_packet_v2/" 2>/dev/null || true

# Repository docs
cp -f "$ROOT_DIR"/README.md "$PKG_DIR/" 2>/dev/null || true
cp -f "$ROOT_DIR"/CITATION.cff "$PKG_DIR/" 2>/dev/null || true
cp -f "$ROOT_DIR"/MANIFEST.md "$PKG_DIR/" 2>/dev/null || true
cp -f "$ROOT_DIR"/requirements.txt "$PKG_DIR/" 2>/dev/null || true
cp -f "$ROOT_DIR"/risk_adjusted_results_summary.md "$PKG_DIR/" 2>/dev/null || true
cp -f "$ROOT_DIR"/LICENSE "$PKG_DIR/" 2>/dev/null || true

# Create zip
(cd "$PKG_DIR/.." && zip -r submission_package.zip "$(basename "$PKG_DIR")" >/dev/null)
echo "Created: $PKG_DIR and $(dirname "$PKG_DIR")/submission_package.zip"
