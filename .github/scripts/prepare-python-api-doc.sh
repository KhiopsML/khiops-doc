#!/usr/bin/env bash
set -euo pipefail

# Sourced by build-doc.sh from the repository root.
if [[ "${BASH_SOURCE[0]}" = "$0" ]]; then
  echo "Run build-doc.sh or local-build.sh to prepare the Python API documentation." >&2
  exit 1
fi

PYTHON_DOC_REPO="https://github.com/KhiopsML/khiops-python.git"
PYTHON_DOC_DEST="docs/api-docs/python-api"
PYTHON_REFERENCE_ENTRIES=(core sklearn tools internal _templates samples index.md notes.md multi_table_primer.md)

install_python_reference() {
  local source_dir="$1" python_sha

  # Force LF line endings and enable long paths, including in Git Bash.
  git clone --quiet --no-checkout -c core.autocrlf=input -c core.longpaths=true -- \
    "$KHIOPS_PYTHON_REPO" "$source_dir"
  if ! python_sha=$(git -C "$source_dir" rev-parse --verify --quiet --end-of-options "${KHIOPS_PYTHON_REF}^{commit}"); then
    python_sha=$(git -C "$source_dir" rev-parse --verify "refs/remotes/origin/${KHIOPS_PYTHON_REF#refs/heads/}^{commit}")
  fi
  git -C "$source_dir" checkout --quiet --detach "$python_sha"

  if [ ! -f "$source_dir/doc/site/index.md" ]; then
    echo "khiops-python ref '$KHIOPS_PYTHON_REF' does not contain Markdown API reference sources in doc/site." >&2
    return 1
  fi

  echo "Khiops Python reference revision: $python_sha"
  uv pip install --reinstall-package khiops "$source_dir"
}

clean_python_reference() {
  local entry
  for entry in "${PYTHON_REFERENCE_ENTRIES[@]}"; do
    rm -rf -- "$PYTHON_DOC_DEST/$entry"
  done
}

import_python_reference() {
  local source_dir="$1" entry file
  echo "=== Importing the Python reference and examples ==="
  clean_python_reference
  mkdir -p "$PYTHON_DOC_DEST"
  for entry in "${PYTHON_REFERENCE_ENTRIES[@]}"; do
    cp -R "$source_dir/doc/site/$entry" "$PYTHON_DOC_DEST/"
  done
  for file in samples.py samples.ipynb samples_sklearn.py samples_sklearn.ipynb; do
    cp "$source_dir/khiops/samples/$file" "$PYTHON_DOC_DEST/samples/"
  done
}
