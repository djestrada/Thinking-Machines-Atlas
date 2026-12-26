#!/bin/bash
# Build the site and the workbook from content/. Run from the repository root.
# Output: site/ (index.html, data.json, the workbook, a single-file copy of the Atlas, and a text version).
set -e
cd "$(dirname "$0")"
mkdir -p _out site
python3 build/assemble.py
python3 build/build_data.py
python3 build/build_page.py
python3 build/make_standalone.py
python3 build/build_workbook.py site/AI_arguments_table.xlsx
python3 build/atlas_as_text.py site/data.json site/Atlas_as_text.md
python3 build/build_review.py
# the one file given to every AI model for an AI on AI entry: no model's entries are in it
mkdir -p _out/review
BLIND=1 python3 build/build_data.py
python3 build/atlas_as_text.py _out/data_blind.json _out/review/Atlas_diagram_as_text.md
python3 scripts/ai_entry.py request _out/ai_on_ai_request.md
cp _out/ai_on_ai_request.md site/ai_on_ai_request.md
echo "built site/"
