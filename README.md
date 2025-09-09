# Shopee BI Assessment — SQL / Excel / Python

This repo contains my solutions and scripts for the BI assessment.

## Structure
```
.
├─ data/        # (put datasets here; large/private files are gitignored)
├─ src/         # analysis scripts
├─ outputs/     # generated CSVs / figures
├─ notebooks/   # optional notebooks
├─ README.md
├─ requirements.txt
├─ .gitignore
├─ LICENSE
└─ .gitattributes
```

## Quickstart

1) **Create env & install deps**
```bash
python -m venv .venv
# activate:
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

2) **Place datasets**
- Copy original Excel files into `data/` (they are ignored by default):
  - `03 Python test and Dataset.xlsx`
  - `02_BI_Excel_Question.xlsx`
  - `01_BI_SQL_Dataset.xlsx`

3) **Run Python analysis**
```bash
python src/analyze.py --python-xlsx "data/03 Python test and Dataset.xlsx"
```
Outputs saved into `outputs/`:
- `python_test_region_metrics.csv`
- `python_test_top30_items.csv`

4) **(Optional) Repro Excel tasks**
- Open `02_BI_Excel_Question.xlsx` and follow the formulas/pivots as documented in the repo.


## Notes
- Datasets are **not** committed by default to keep the repo lightweight and avoid sharing private data.
- If you need to version large files, consider **Git LFS**:
  ```bash
  git lfs install
  git lfs track "*.xlsx"
  git add .gitattributes
  ```
