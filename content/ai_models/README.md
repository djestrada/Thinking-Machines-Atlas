# AI on AI entries

One JSON file per entry, shown on the Atlas's AI on AI page. Every model is given the same single file, [`ai_on_ai_request.md`](https://djestrada.github.io/Thinking-Machines-Atlas/ai_on_ai_request.md): the instructions (`AI_on_AI_prompt.md`), all the arguments, and the Atlas as text, with no model's entries in it. It is rebuilt with the site, so it is always current.

## Adding a model

**From the Actions tab.** The model is reached through [OpenRouter](https://openrouter.ai), one account that covers most makers. There is no earlier conversation, no memory and no web access, so this is the cleanest way to ask.

1. Once only: create an OpenRouter key, set a spending limit on it, and save it in this repository under Settings > Secrets and variables > Actions, named `OPENROUTER_API_KEY`.
2. Actions > **Collect an AI entry** > Run workflow. Paste the model's ID from openrouter.ai/models. It is asked three times by default.
3. Open the pull request from the link in the run's summary, look at the entry, and merge it.

**By hand,** for a model you can only reach in its own app: open an issue with the **Add an AI entry** form. It explains the steps. Paste the answers, and a reply on the issue gives you the pull request link. Only maintainers' issues are imported.

On the first of each month, **Look for new AI models** lists recent releases in an issue. It never asks a model anything by itself.

## What the importer does

- Checks that all 12 rows are there, that each has its six columns, and that every argument named exists. An answer that fails is left out, and the entry's collection note says so.
- Shows the first usable answer. Later ones are used only to say how many picks came up every time.
- Counts every ID in the "strongest" and "least convincing" columns as a pick. If a model cites an argument there without picking it, remove it from the file by hand and say so in `method`.
- Keeps the full answers in `answers/`, including each model's review of the Atlas, which is worth reading for corrections.
- Never replaces an entry. A new version sits beside the old one; the comparison shows each family's latest.

## Fields

`key`, `family` (such as `claude`), `name`, `version`, `maker`, `collected`, `saw` (the date of the version it was given; arguments added later are listed as unseen), `collected_by`, `method`, `intro`, `rows` (one per cluster and `all`: `k`, `q`, `strong`, `weak`, `land`, `follow`, `strong_txt`, `weak_txt`), and `runs` (the picks from every answer).

The entries of November 2026 were collected with the workbook and the Atlas as separate files, once each. `withdrawn/` holds the first Gemini and ChatGPT entries, collected after they had seen Claude's, and one Claude wrote while building the Atlas. They are kept for the record and not shown.
