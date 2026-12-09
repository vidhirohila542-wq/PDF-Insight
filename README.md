# PDF Insight Website

A first-year B.Tech project prototype built with HTML, CSS, JavaScript, Python, Flask and PyMuPDF.

## Run on Windows
1. Install Python 3.9 or newer.
2. Extract this ZIP and open the folder in VS Code.
3. Open Terminal in that folder.
4. Run `python -m venv venv`
5. Run `venv\\Scripts\\activate`
6. Run `pip install -r requirements.txt`
7. Run `python app.py`
8. Open `http://127.0.0.1:5000` in your browser.

## Features
- Upload a text-based PDF (up to 20 MB).
- Extract selectable PDF text using PyMuPDF.
- Generate a basic extractive summary by scoring sentence word frequencies.
- Show key sentences and frequently occurring keywords.
- Generate a simple SVG concept map from extracted keywords.
- Reject invalid files and explain when no selectable text is found.

## Important limitations
This is a local prototype, not a publicly hosted website. It does not use a large language model. Summaries are extractive and may miss context. Scanned PDFs require OCR, which is not included. The concept map is generated from keywords and is not a collection of real photographs. Uploaded files are processed in memory and are not saved by this demo.

## Viva explanation
"The frontend is made with HTML, CSS and JavaScript. Flask receives the PDF upload. PyMuPDF extracts text from supported PDFs. A simple NLP-inspired frequency scoring method selects important sentences. The result page displays the summary, key takeaways, keywords and a concept map."
