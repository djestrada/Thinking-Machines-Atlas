#!/bin/bash
# Used by the workflows: commit a new AI on AI entry to its own branch and print the link that opens a pull request.
set -euo pipefail
key="$1"; branch="ai-entry/$key"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git checkout -q -b "$branch"
git add content/ai_models
git commit -q -m "AI on AI: add an entry for $key"
git push -q --force origin "$branch"
link="https://github.com/$GITHUB_REPOSITORY/compare/main...$branch?expand=1"
echo "Open the pull request: $link"
echo "[Open the pull request]($link)" >> "$GITHUB_STEP_SUMMARY"
if [ $# -gt 1 ]; then echo "$link" > "$2"; fi
