# me295-cavity-agent

A design-diagnostician agent for fluid-localizing RF cavities (Caltech AM/ME/CE 295 capstone).

Deterministic tools (`cavity/`) do all computation: geometry and EOS M290 print audit,
an HFSS-free FEM eigensolver (NGSolve + ARPACK), and a noise-aware localization score.
An optimizer baseline and an LLM agent spend the same solver budget on the same briefs.

Status: under construction (see `log/running_log.jsonl`). Full run instructions to follow.

## Setup
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
git config core.hooksPath tools/githooks     # secret-scan pre-commit hook
```
