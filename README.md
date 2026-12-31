# DataCamp Course Catalog Scraper: Deterministic Extraction via TLS Fingerprinting

## 1. Objective
Reproducible ingestion pipeline to harvest, parse, and serialize metadata across the **DataCamp** course catalog (N ≈ 796 courses) into normalized `CSV` and `XLSX` datasets for educational data mining and longitudinal curriculum analysis.

## 2. Pipeline Architecture
Standard HTTP clients (`requests`) and headless browsers (`Playwright`) trigger WAF blocks via JA3/JA4 TLS fingerprint inspection. This pipeline executes deterministic extraction without browser runtime overhead:

1. **Discovery (`collect_course_urls`)**: Sequential traversal of `/courses-all?page={n}` with set-based URL deduplication.
2. **Extraction (`parse_course_page`)**: Chrome TLS fingerprint impersonation (`curl_cffi`) coupled with `BeautifulSoup4` parsing anchored on invariant `data-testid` attributes.

```text
DataCamp-courses-scraper/
├── data/
│   ├── raw/                  # Timestamped raw exports (git-ignored)
│   └── processed/            # Deduplicated, schema-validated datasets
├── notebooks/
│   └── exploration.ipynb     # Interactive validation & EDA
├── src/
│   ├── __init__.py
│   ├── config.py             # Endpoints, latency bounds, DOM selectors
│   └── scraper.py            # Ingestion, parsing, and serialization logic
├── .gitignore
├── CITATION.cff              # CFF 1.2.0 citation metadata
├── LICENSE                   # MIT License
├── README.md
└── requirements.txt          # Pinned dependencies
```

## 3. Data Schema & DOM Anchors
Output files (`datacamp_courses.csv`, `datacamp_courses.xlsx`) enforce a strict 9-column schema:

| Field | Type | DOM Anchor / Parsing Rule | Sample Value |
| :--- | :--- | :--- | :--- |
| `Title` | `str` | Primary `<h1>` node text | `Introduction to Python` |
| `Level` | `category` | Parent `<span>` text of `<svg data-testid="skill-tag-indicator-*">` | `Basic` |
| `Duration` | `str` | Course duration metadata badge | `1 hr - 3 hr` |
| `Rating` | `str` | Aggregate rating badge text | `4.8+` |
| `Reviews` | `str` | Evaluation count string | `11,837 reviews` |
| `Updated` | `str` | Curriculum revision timestamp string | `Updated 11/2026` |
| `Summary` | `str` | Header introductory abstract | `Master the basics of data analysis with Python in just three hours.` |
| `Description` | `str` | Full syllabus body under `Course Description` | `An Introduction to Python Python has grown to become the market leader in programming languages and the language of choice for data analysts and data scientists...` |
| `URL` | `str` | Canonical course URL (primary key) | `https://datacamp.com/courses/intro-to-python-for-data-science` |

## 4. Execution

```bash
git clone https://github.com/Nizar4Data/DataCamp-courses-scraper
cd DataCamp-courses-scraper
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.scraper
```
*(Set `COURSE_LIMIT = None` in `src/config.py` for full-catalog ingestion.)*

## 5. Governance & Constraints
* **Rate Limiting**: Uniform random jitter (`time.sleep(random.uniform(1.0, 2.2))`) between requests.
* **Scope**: Strictly non-commercial and independent research and quantitative curriculum analysis.
* **DOM Coupling**: Bound to DataCamp's `data-testid` schema at collection time; front-end updates require selector adjustments in `src/config.py`.

## 6. Citation
```bibtex
@software{Nizar4Data_DataCampScraper2026,
  author = {EL KHOU, Mohamed Nizar},
  title = {{DataCamp Course Catalog Scraper: Deterministic Extraction via TLS Fingerprinting}},
  url = {https://github.com/Nizar4Data/DataCamp-courses-scraper},
  year = {2026}
}
```
