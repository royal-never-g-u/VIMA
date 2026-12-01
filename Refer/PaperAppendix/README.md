# BioLLM prompts for paper appendix

Curated, publication-oriented versions of BioLLM agent prompts.
Style matches common agent-paper appendices: role → objective → workflow → deliverable,
shown in a gray `tcolorbox` + `verbatim` block.

## Files

| File | Role in BioLLM |
|------|----------------|
| `prompts/01_classify_agent.txt` | Intent routing (`Classify Prompt`) |
| `prompts/02_checklist_agent.txt` | Dialogue + CoreTable (`Table Filling Prompt`) |
| `prompts/03_settings_agent.txt` | Checklist → template settings (`ChecklistToCode`) |
| `prompts/04_report_agent.txt` | Result interpretation (`Analyse` / `ResultToReport`) |
| `prompts/05_consent_judge.txt` | Proceed / abort gate (`Willing Prompt`) |
| `prompts_appendix.tex` | Drop-in LaTeX appendix |

## Intentionally omitted (not for main paper)

- Exhaustive supported-model name lists
- Per-task parameter schemas (uptake rates, exchange IDs, ATUX thresholds, gene lists)
- Negative-control exchange ID tables and RAG lookup rules
- Long few-shot example banks and placeholder tags
- Verbose “Key Applications / Typical Outputs / Common Use Cases” filler
- Markdown formatting micromanagement that reads as LLM boilerplate

Those remain in `BioLLM/Agent Prompts/` as runtime artifacts.

## LaTeX usage

```latex
\usepackage{tcolorbox}
\tcbuselibrary{breakable,skins}

% in appendix:
\input{Refer/PaperAppendix/prompts_appendix}
```

Do **not** define `\newcommand{\comment}{...}` after loading `tcolorbox`
(`verbatim` already owns `\comment`). Use `\cyannote` or similar if needed.
