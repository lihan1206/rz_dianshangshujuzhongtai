#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="$ROOT_DIR/release"
STAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="$OUT_DIR/dianshangshujuzhongtai_release_${STAMP}.tar.gz"

mkdir -p "$OUT_DIR"

cd "$ROOT_DIR"

tar -czf "$OUT_FILE" \
  --exclude='.git' \
  --exclude='.git/*' \
  --exclude='*/node_modules' \
  --exclude='*/node_modules/*' \
  --exclude='*/.venv' \
  --exclude='*/.venv/*' \
  --exclude='*/venv' \
  --exclude='*/venv/*' \
  --exclude='*/target' \
  --exclude='*/target/*' \
  --exclude='*/__pycache__' \
  --exclude='*/__pycache__/*' \
  --exclude='*/.pytest_cache' \
  --exclude='*/.pytest_cache/*' \
  --exclude='*/.mypy_cache' \
  --exclude='*/.mypy_cache/*' \
  --exclude='*/.ruff_cache' \
  --exclude='*/.ruff_cache/*' \
  --exclude='*/.tox' \
  --exclude='*/.tox/*' \
  --exclude='*/dist' \
  --exclude='*/dist/*' \
  --exclude='*/build' \
  --exclude='*/build/*' \
  --exclude='*.pyc' \
  --exclude='*.pyo' \
  --exclude='.coverage' \
  --exclude='coverage.xml' \
  --exclude='*.log' \
  --exclude='*.tmp' \
  --exclude='*/test' \
  --exclude='*/test/*' \
  --exclude='*/tests' \
  --exclude='*/tests/*' \
  --exclude='*.test.*' \
  --exclude='*.spec.*' \
  --exclude='release/*' \
  --exclude='Prompt.md' \
  --exclude='user_rule.md' \
  --exclude='mb2.docx' \
  --exclude='*.docx' \
  --exclude='*.DS_Store' \
  .

echo "轻量发布包已生成: $OUT_FILE"
