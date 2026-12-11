# Project structure

| Folder | What goes in it | Rule |
|--------|-----------------|------|
| `grover/` | GROVER model code (from the original implementation, changes in `docs/code-changes.md`) | Committed |
| `scripts/` | `download_data.py`, `run_grover.py`, `prepare_example_data.py` | Committed |
| `config/` | `config.yaml`: sample, seed, device, epochs, graph and clustering settings | Committed |
| `data/raw/` | Example dataset, downloaded by `scripts/download_data.py` | Read-only, not committed |
| `data/processed/` | Not used (preprocessing happens in memory in `run_grover.py`) | Not committed |
| `metadata/` | Data source, checksums, sample sheet, data dictionary | Committed |
| `notebooks/` | `tutorial.ipynb`, the GROVER tutorial step by step, outputs cleared | Committed |
| `reports/` | `grover-report.qmd` and its bibliography | Source committed, HTML not |
| `paper/` | Course project report: `report.qmd`, result tables (`benchmark.csv`, `ablation.csv`), bibliography, framework figure | Source committed, PDF not |
| `results/` | Embeddings, clusters and metrics made by `pixi run train` | Rebuilt, not committed |
| `docs/` | This file, the decision log, the code changes, the GROVER framework figure | Committed |
| `envs/` | Conda export of the Pixi environment, for people without Pixi | Generated |
| `containers/` | `Dockerfile` and `apptainer.def`, built from `pixi.lock` | Committed |
| `workflow/` | Not used: the three steps are Pixi tasks | — |
| `.github/workflows/` | The reproduce-from-a-clean-clone check | Committed |
