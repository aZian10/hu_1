# Review Analyzer

A FastAPI-based tool that analyzes Spanish app store reviews, translates them to English, counts tokens using OpenAI's `o200k_base` tokenizer, classifies error types, and projects monthly cost savings from pre-translation optimization.

## Features

- **Review Analysis API** — Submit Spanish reviews and receive English translation, token counts, and classification
- **Keyword Classification** — Classifies reviews by error type (crash, performance, UI, network, authentication) and component (profile upload, login, checkout, search, navigation)
- **Token Optimization** — Measures token savings of translating Spanish → English before LLM processing
- **Cost Projection** — Estimates monthly cost at $2.50/million tokens across 10,000 reviews/day
- **Excel Processing** — Batch-process Excel files with thousands of reviews
- **Report Generation** — Produces detailed markdown reports with cost analysis
- **Web UI** — Simple frontend for interactive review analysis

## Project Structure

```
hu_1/
├── main.py                  # FastAPI server entry point
├── analyze_review.py        # CLI script for single-review analysis
├── classifier.py            # Keyword-based error classifier
├── generate_excel.py        # Generates fake Excel datasets for testing
├── process_excel.py         # Batch processes Excel files
├── report_generator.py      # Generates markdown reports
├── token_analysis.py        # Token counting & cost projection logic
├── requirements.txt         # Python dependencies
├── static/
│   └── index.html           # Frontend web UI
├── results/                 # Generated reports (gitignored)
├── .env.example             # Environment variable template
└── .gitignore
```

## Requirements

- Python 3.11+
- `tiktoken` requires the `o200k_base` tokenizer (bundled with OpenAI libraries)

## Installation

```bash
# Clone the repository
git clone https://github.com/your-username/review-analyzer.git
cd review-analyzer

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt
```

## Environment Variables

| Variable | Description     | Default |
|----------|-----------------|---------|
| `PORT`   | Server port     | `8000`  |

Copy `.env.example` to `.env` and adjust if needed:

```bash
cp .env.example .env
```

## Running the Project

### Start the API server

```bash
python main.py
```

The server starts at `http://localhost:8000`. Open it in a browser to use the web UI.

### Analyze a single review from the CLI

```bash
python analyze_review.py
```

### Generate a fake dataset

```bash
python generate_excel.py
```

### Process an Excel file

```bash
python process_excel.py
```

## Example Usage

1. Start the server: `python main.py`
2. Open `http://localhost:8000` in your browser
3. Paste a Spanish review: _"La aplicación se cierra inesperadamente cada vez que intento subir una foto de perfil."_
4. Click **Analyze Review**
5. View the translation, token comparison, cost projections, and error classification

## Screenshots

> Screenshots to be added.

## Future Improvements

- OpenAI/LLM integration for semantic classification (beyond keyword matching)
- Support for more source languages
- Asynchronous batch processing for large datasets
- Authentication and user management
- Export to CSV/JSON from the web UI
- Docker containerization
- CI/CD pipeline with automated testing

## License

MIT
