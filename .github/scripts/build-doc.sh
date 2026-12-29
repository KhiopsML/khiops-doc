#!/usr/bin/env bash
set -euo pipefail

# build-doc.sh - Full Khiops doc build pipeline, shared by CI
# (.github/workflows/ci.yml) and local-build.sh.
#
# Usage:
#   build-doc.sh [OPTIONS]
#
# Options:
#   --khiops-version VER              Khiops core version (for site content)
#   --khiops-python-repo URL_OR_DIR   khiops-python repo to build docs from
#   --khiops-python-ref REF           khiops-python Git ref to build docs from
#   --khiops-python-version VER       khiops Python version (for site content)
#   --khiops-samples-version VER      khiops-samples release
#   --khiops-viz-version VER          Khiops Visualization version
#   --khiops-gcs-driver-version VER   Khiops GCS driver version
#   --khiops-s3-driver-version VER    Khiops S3 driver version
#   --khiops-azure-driver-version VER Khiops Azure driver version
#   --execute-tutorials               Execute khiops-doc's own tutorial
#                                      notebooks (docs/tutorials/sourced-notebooks)

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
. "$SCRIPT_DIR/prepare-python-api-doc.sh"

# CI loads environment.env. Explicit options from local-build.sh take precedence.
KHIOPS_VERSION=${KHIOPS_VERSION:-}
KHIOPS_PYTHON_REPO="$PYTHON_DOC_REPO"
KHIOPS_PYTHON_REF=${KHIOPS_PYTHON_REF:-}
KHIOPS_PYTHON_VERSION=${KHIOPS_PYTHON_VERSION:-}
KHIOPS_SAMPLES_VERSION=${KHIOPS_SAMPLES_VERSION:-11.0.0}
KHIOPS_VIZ_VERSION=${KHIOPS_VIZ_VERSION:-}
KHIOPS_GCS_DRIVER_VERSION=${KHIOPS_GCS_DRIVER_VERSION:-}
KHIOPS_S3_DRIVER_VERSION=${KHIOPS_S3_DRIVER_VERSION:-}
KHIOPS_AZURE_DRIVER_VERSION=${KHIOPS_AZURE_DRIVER_VERSION:-}
EXECUTE_TUTORIALS="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --khiops-version) KHIOPS_VERSION="$2"; shift 2 ;;
    --khiops-python-repo) KHIOPS_PYTHON_REPO="$2"; shift 2 ;;
    --khiops-python-ref) KHIOPS_PYTHON_REF="$2"; shift 2 ;;
    --khiops-python-version) KHIOPS_PYTHON_VERSION="$2"; shift 2 ;;
    --khiops-samples-version) KHIOPS_SAMPLES_VERSION="$2"; shift 2 ;;
    --khiops-viz-version) KHIOPS_VIZ_VERSION="$2"; shift 2 ;;
    --khiops-gcs-driver-version) KHIOPS_GCS_DRIVER_VERSION="$2"; shift 2 ;;
    --khiops-s3-driver-version) KHIOPS_S3_DRIVER_VERSION="$2"; shift 2 ;;
    --khiops-azure-driver-version) KHIOPS_AZURE_DRIVER_VERSION="$2"; shift 2 ;;
    --execute-tutorials) EXECUTE_TUTORIALS="true"; shift ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

: "${KHIOPS_VERSION:?--khiops-version is required}"
: "${KHIOPS_PYTHON_VERSION:?--khiops-python-version is required}"

KHIOPS_PYTHON_REF=${KHIOPS_PYTHON_REF:-$KHIOPS_PYTHON_VERSION}

export PIP_NO_CACHE_DIR=1

prepare_build() {
  local extras=(--extra notebooks --extra pythonapi)
  if [ "$EXECUTE_TUTORIALS" = true ]; then
    extras+=(--extra tutorials)
  fi
  echo "=== Installing documentation requirements ==="
  uv pip install "khiops-core==$KHIOPS_VERSION"
  uv sync --frozen --inexact "${extras[@]}"
  install_python_reference "$1"
}

measure_step() {
  local stage="$1"
  shift
  local TIMEFORMAT="duration ${stage}=%3Rs"
  time "$@"
}

BUILD_STARTED=$(date +%s)
BUILD_BACKUP_DIR=$(mktemp -d)
cp -p zensical.toml "$BUILD_BACKUP_DIR/zensical.toml"

cleanup() {
  echo "--- Cleaning up build workspace"
  rm -rf ./khiops_samples docs/tutorials/notebooks
  clean_python_reference
  cp -p "$BUILD_BACKUP_DIR/zensical.toml" zensical.toml
  if [ -f "$BUILD_BACKUP_DIR/python-api.md" ]; then
    mv "$BUILD_BACKUP_DIR/python-api.md" docs/api-docs/python-api.md
  fi
  rm -rf -- "$BUILD_BACKUP_DIR"
  echo "duration full-build=$(( $(date +%s) - BUILD_STARTED ))s"
}
trap cleanup EXIT

# The legacy iframe page and the imported index have the same published URL.
if [ -f docs/api-docs/python-api.md ]; then
  mv docs/api-docs/python-api.md "$BUILD_BACKUP_DIR/python-api.md"
fi

PYTHON_SOURCE_DIR="$BUILD_BACKUP_DIR/khiops-python-src"
measure_step dependencies-and-resolution prepare_build "$PYTHON_SOURCE_DIR"

# Download khiops-samples for khiops-doc's own tutorial notebooks
#    (only needed if they are actually executed)
if [ "$EXECUTE_TUTORIALS" = "true" ]; then
  echo "=== Downloading khiops-samples ${KHIOPS_SAMPLES_VERSION} ==="
  rm -rf ./khiops_samples
  wget -q -O khiops_samples.zip \
    "https://github.com/KhiopsML/khiops-samples/releases/download/${KHIOPS_SAMPLES_VERSION}/khiops-samples-${KHIOPS_SAMPLES_VERSION}.zip"
  mkdir -p ./khiops_samples && unzip -q khiops_samples.zip -d ./khiops_samples
  rm -f khiops_samples.zip
fi
export KHIOPS_SAMPLES_DIR="$(pwd)/khiops_samples"
export EXECUTE_KHIOPS_TUTORIALS="$EXECUTE_TUTORIALS"

# Convert khiops-doc's own tutorial notebooks
echo "=== Converting khiops-doc tutorial notebooks ==="
measure_step site-notebooks uv run --frozen --no-sync python scripts/convert_notebooks.py

measure_step python-api-import import_python_reference "$PYTHON_SOURCE_DIR"

# Substitute environment variables into the Zensical configuration file
echo "=== Injecting the environment variables into zensical.toml"
echo "  KHIOPS_VERSION = ${KHIOPS_VERSION}"
echo "  KHIOPS_PYTHON_VERSION = ${KHIOPS_PYTHON_VERSION}"
echo "  KHIOPS_SAMPLES_VERSION = ${KHIOPS_SAMPLES_VERSION}"
echo "  KHIOPS_VIZ_VERSION = ${KHIOPS_VIZ_VERSION}"
echo "  KHIOPS_GCS_DRIVER_VERSION = ${KHIOPS_GCS_DRIVER_VERSION}"
echo "  KHIOPS_S3_DRIVER_VERSION = ${KHIOPS_S3_DRIVER_VERSION}"
echo "  KHIOPS_AZURE_DRIVER_VERSION = ${KHIOPS_AZURE_DRIVER_VERSION}"
KHIOPS_VERSIONING_VARS=$(printf '${%s} ' \
  KHIOPS_VERSION \
  KHIOPS_PYTHON_VERSION \
  KHIOPS_SAMPLES_VERSION \
  KHIOPS_VIZ_VERSION \
  KHIOPS_GCS_DRIVER_VERSION \
  KHIOPS_S3_DRIVER_VERSION \
  KHIOPS_AZURE_DRIVER_VERSION)
export KHIOPS_VERSION KHIOPS_PYTHON_VERSION KHIOPS_VIZ_VERSION \
  KHIOPS_SAMPLES_VERSION KHIOPS_GCS_DRIVER_VERSION \
  KHIOPS_S3_DRIVER_VERSION KHIOPS_AZURE_DRIVER_VERSION
envsubst "${KHIOPS_VERSIONING_VARS}" \
  < zensical.toml \
  > zensical.tmp.toml \
  && mv zensical.tmp.toml zensical.toml

# Build the whole site with Zensical
echo "=== Building site with Zensical in dir $(pwd) ==="
measure_step zensical uv run --frozen --no-sync zensical build --clean --strict

# Validate native Markdown artifacts before success/deploy.
echo "=== Validating native Markdown artifacts ==="
measure_step llm-validation uv run --active --frozen --no-sync python \
  "$SCRIPT_DIR/validate_llm_markdown.py" \
  --site-dir site \
  --config zensical.toml

echo "=== Done - site built in ./site ==="
