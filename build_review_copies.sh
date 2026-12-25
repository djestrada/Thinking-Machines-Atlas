#!/bin/bash
# Build review copies with no model's AI on AI entries (an empty template in their place),
# for reading the Atlas without them. Output: _out/review/
set -e
cd "$(dirname "$0")"
./build.sh >/dev/null
mkdir -p _out/review
ATLAS_JSON=_out/data_blind.json OUT_HTML=_out/review/Atlas_of_Machine_Minds_review_copy.html python3 build/make_standalone.py
BLIND=1 ATLAS_JSON=_out/data_blind.json python3 build/build_workbook.py _out/review/AI_arguments_table_review_copy.xlsx
cp _out/ai_on_ai_request.md _out/review/
echo "built _out/review/"
