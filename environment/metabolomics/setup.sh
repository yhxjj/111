#!/usr/bin/env bash
# Run from a trusted checkout. Never replace an existing environment.
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ $# -gt 1 || ( $# -eq 1 && $1 != --check-kegg ) ]]; then
    echo 'Usage: bash environment/metabolomics/setup.sh [--check-kegg]' >&2
    exit 2
fi
unset PYTHONHOME PYTHONPATH PYTHONOPTIMIZE
export PYTHONNOUSERSITE=1 PIP_NO_CACHE_DIR=1
sub=.sciagent-skills
if [[ ! -e "$sub/.git" ]]; then
    git submodule sync -- "$sub"
    git submodule update --init --checkout -- "$sub"
fi
if [[ "$(git rev-parse HEAD:"$sub")" != "$(git -C "$sub" rev-parse HEAD)" ||
      -n "$(git -C "$sub" status --porcelain)" ]]; then
    echo 'The SciAgent checkout differs from the project pin or has local changes. Inspect it before continuing.' >&2
    exit 1
fi
venv=.venv-metabolomics
py="$venv/bin/python"
if [[ ! -e "$venv" && ! -L "$venv" ]]; then
    python3.12 -m venv "$venv"
    "$py" -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: \
        --timeout 90 --retries 1 -r environment/metabolomics/requirements.lock.txt
elif [[ ! -x "$py" || ! -f "$venv/pyvenv.cfg" || -L "$venv" ]]; then
    echo 'Existing .venv-metabolomics is not a usable project venv. Left untouched.' >&2
    exit 1
fi
"$py" -c 'import sys, pathlib; assert sys.version_info[:2] == (3,12) and sys.prefix != sys.base_prefix and pathlib.Path(sys.prefix).resolve() == pathlib.Path(".venv-metabolomics").resolve()'
"$py" -m pip check
"$py" -B "$sub/scripts/validate_registry.py"
mkdir -p work
out="$(mktemp -d "$PWD/work/metabolomics-check.XXXXXXXX")"
export MPLCONFIGDIR="$out/cache/matplotlib" NUMBA_CACHE_DIR="$out/cache/numba"
export XDG_CACHE_HOME="$out/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
"$py" environment/metabolomics/smoke_test.py --out "$out/metabolomics" "$@"
"$py" environment/thesis-omics/smoke_test.py --out "$out/statistics"
printf 'Checks passed. Reports in %s\n' "$out"
