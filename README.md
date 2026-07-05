# Plagiarism Detector

A Flask web app that detects plagiarism across multiple PDF and DOCX files using Jaccard similarity with SHA-256 hashed shingles. Results are shown in a table and as an interactive sociogram.

## Features

- Upload files one by one or via drag and drop
- Supports `.pdf` and `.docx` formats
- Pairwise similarity comparison using shingling + Jaccard similarity
- Interactive sociogram — hover a node to see its connections and similarity scores
- Server-side result caching (no cookie size limits)

## Prerequisites

- Python 3.8+
- pip

## Steps to Run

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Plagiarism-Detector.git
cd Plagiarism-Detector-main
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

### 5. Open in browser

Visit [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Usage

1. Click "+ Add File" to add files one at a time (or drag and drop them).
2. Add at least 2 files — the "Check Plagiarism" button enables once 2+ files are queued.
3. Click "Check Plagiarism" to run the analysis.
4. View pairwise similarity scores in the results table.
5. Click "View Sociogram" to open the interactive graph — hover over any node to see its similarity edges.

## Project Structure

```
Plagiarism-Detector-main/
├── app.py               # Main Flask application
├── requirements.txt     # Python dependencies
├── results_cache.json   # Auto-generated result store (gitignored)
├── static/
│   └── styles.css
├── templates/
│   ├── index.html       # Upload form and results table
│   └── sociogram.html   # Interactive network graph
└── uploads/             # Temp file storage (auto-created, gitignored)
```

## Dependencies

| Package | Purpose |
|---|---|
| Flask | Web framework |
| PyMuPDF (`fitz`) | PDF text extraction |
| python-docx | DOCX text extraction |

## Troubleshooting

- "Check Plagiarism" button is greyed out — add at least 2 files first.
- Sociogram is empty — run an analysis on the main page first; results persist in `results_cache.json`.
- File not accepted — only `.pdf` and `.docx` are supported, max 32 MB total.
