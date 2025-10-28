#!/usr/bin/env bash
set -euo pipefail
export BMJ_RESULTS_DIR="$(cd "$(dirname "$0")/.." && pwd)/results"
export BMJ_SAMPLE_SIZE=${BMJ_SAMPLE_SIZE:-250000}
python "$(cd "$(dirname "$0")/.." && pwd)/run_bmj_reasoning.py"
echo "Wrote results to: $BMJ_RESULTS_DIR"
