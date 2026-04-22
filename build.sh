#!/usr/bin/env bash
set -euxo pipefail

cd "$(dirname "$0")"

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi

.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt
.venv/bin/pip install --quiet pyinstaller

rm -rf build dist hundeschule.spec

.venv/bin/pyinstaller \
    --onefile \
    --name hundeschule \
    --paths . \
    hundeschule.py

echo "Built: dist/hundeschule"
