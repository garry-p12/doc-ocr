# doc-ocr

Free, local contact-card OCR app. Upload business card images in Streamlit, extract structured contact details, edit them in a live spreadsheet, and export to CSV or Excel.

## Stack (100% free)

| Component | Tool |
|-----------|------|
| UI | Streamlit |
| OCR | [EasyOCR](https://github.com/JaidedAI/EasyOCR) (local, open source) |
| Parsing | Regex + heuristics (email, phone, website, address) |
| Spreadsheet | `st.data_editor` + pandas |
| Export | CSV / Excel via pandas + openpyxl |

No paid APIs. Models download once on first run (~100 MB).

## Setup

### 1. Create the conda environment

```bash
cd doc-ocr
conda env create -f environment.local.yml
conda activate doc-ocr
```

The env sets `KMP_DUPLICATE_LIB_OK=TRUE` automatically on macOS to avoid an OpenMP conflict between conda and PyTorch.

### 2. Run the app

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## Usage

1. Upload one or more contact card images (PNG, JPG, etc.).
2. Click **Extract details** — new rows are appended to `data/contact_cards.csv`.
3. Review and fix any fields in the editable spreadsheet (edits save automatically).
4. Reopen the app anytime — your spreadsheet loads from the same CSV.
5. Download a copy as CSV or Excel, or open `data/contact_cards.csv` directly.

## Project layout

```
doc-ocr/
├── app.py              # Streamlit UI
├── environment.local.yml  # Conda environment (local dev only)
├── requirements.txt       # Streamlit Cloud / pip dependencies
├── data/
│   └── contact_cards.csv  # Persistent spreadsheet (created on first save)
├── src/
│   ├── extractor.py    # EasyOCR wrapper
│   ├── parser.py       # Field extraction rules
│   ├── preprocess.py   # Image cleanup
│   ├── storage.py      # CSV load/save
│   └── export.py       # CSV / Excel export
└── tests/fixtures/     # Sample card images
```

## Tips for better results

- Use well-lit, flat photos with minimal blur.
- Crop tightly around the card if possible.
- Decorative brand fonts may need a quick manual edit in the spreadsheet.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (already at `garry-p12/doc-ocr`).
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Click **Create app** → connect your GitHub account.
4. Select:
   - **Repository:** `garry-p12/doc-ocr`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **Deploy**.

Streamlit Cloud installs dependencies from `requirements.txt` only. The conda file (`environment.local.yml`) is for local development and is intentionally not named `environment.yml` so Streamlit does not pick it over pip.

### Cloud notes

- **First run is slow** — EasyOCR downloads models (~100 MB) on cold start.
- **Memory** — OCR uses CPU + PyTorch. If the app crashes on the free tier, run locally with conda instead.
- **CSV persistence** — `data/contact_cards.csv` persists while the app container is running, but can reset when the app redeploys or sleeps. For long-term cloud storage, download CSV copies regularly.

## Update the environment

```bash
conda env update -f environment.local.yml --prune
```

## Remove the environment

```bash
conda env remove -n doc-ocr
```
