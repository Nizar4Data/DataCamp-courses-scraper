# DataCamp Course Catalog Scraper & Curriculum Analytics

## 1. Objective
End-to-end reproducible data engineering and exploratory analytics pipeline designed to harvest, normalize, and analyze metadata across the **DataCamp** course catalog (\(N = 796\) courses). The repository outputs schema-validated datasets (`CSV`/`XLSX`) alongside publication-grade visualizations (300 DPI) for educational data mining and curriculum taxonomy modeling.

## 2. Pipeline Architecture
Standard HTTP clients (`requests`) and headless browsers (`Playwright`) trigger WAF blocks via JA3/JA4 TLS fingerprint inspection. This pipeline executes deterministic extraction and quantitative analysis without browser runtime overhead:

1. **Discovery (`fetch_catalog_course_urls`)**: Sequential traversal of `/courses-all?page={n}` with set-based URL deduplication.
2. **Extraction (`parse_course_details`)**: Chrome TLS fingerprint impersonation (`curl_cffi`) coupled with `BeautifulSoup4` parsing anchored on invariant `data-testid` and `data-trackid` attributes.
3. **Quantitative Analytics (`run_analytics`)**: Feature engineering (`rating_num`, `reviews_num`, `duration_hours`, `updated_year`, `description_words`) and automated figure generation (`matplotlib`/`seaborn`).

```text
DataCamp-courses-scraper/
├── data/
│   ├── raw/                  # Timestamped raw exports (git-ignored)
│   └── processed/            # Deduplicated & enriched datasets (N = 796)
├── notebooks/
│   └── exploration.ipynb     # Interactive validation & extraction notebook
├── reports/
│   └── figures/              # Publication-grade 300 DPI visualizations
├── src/
│   ├── __init__.py
│   ├── config.py             # Endpoints, latency bounds, DOM selectors
│   ├── scraper.py            # Ingestion, parsing, and serialization logic
│   └── analytics.py          # Feature engineering & visualization pipeline
├── .gitignore
├── CITATION.cff              # CFF 1.2.0 citation metadata
├── LICENSE                   # MIT License
├── README.md
└── requirements.txt          # Pinned dependencies
```

## 3. Data Schema & DOM Anchors
Raw exports (`datacamp_courses.csv`, `datacamp_courses.xlsx`) enforce a strict 9-column schema, extended with 5 numeric features in `datacamp_courses_enriched.csv`:

| Field | Type | DOM Anchor / Feature Engineering Rule | Sample Value |
| :--- | :--- | :--- | :--- |
| `Title` | `str` | Primary `<h1>` node text | `Introduction to Python` |
| `Level` | `category` | Parent `<span>` text of `<svg data-testid="skill-tag-indicator-*">` | `Basic` |
| `Duration` | `str` | Course duration metadata badge (`duration_hours` midpoint) | `1 hr - 3 hr` |
| `Rating` | `str` | Aggregate rating anchor (`rating_num` float) | `4.8+` |
| `Reviews` | `str` | Evaluation count anchor (`reviews_num` int) | `11,841 reviews` |
| `Updated` | `str` | Curriculum revision string (`updated_year` int) | `Updated 11/2026` |
| `Summary` | `str` | Header introductory abstract | `Master the basics of data analysis with Python in just three hours.` |
| `Description` | `str` | Full syllabus body under `Course Description` (`description_words` int) | `An Introduction to Python Python has grown to become the market leader in programming languages and the language of choice for data analysts and data scientists...` |
| `URL` | `str` | Canonical course URL (primary key) | `https://datacamp.com/courses/intro-to-python-for-data-science` |

## 4. Exploratory Data Analysis & Visualizations ($N = 796$)

### Pedagogical Taxonomy & Course Duration
![Catalog Distribution by Skill Level and Duration](reports/figures/01_level_and_duration.png)

### Learner Engagement (Rating vs. Review Volume)
![Learner Rating vs Review Volume](reports/figures/02_engagement_scatter.png)

### Catalog Freshness & Maintenance Timeline
![Catalog Freshness by Revision Year](reports/figures/03_catalog_freshness.png)

### Core Technologies & Domain Coverage
![Top 15 Technologies in Course Titles](reports/figures/04_top_technologies.png)

## 5. Execution

```bash
git clone https://github.com/Nizar4Data/DataCamp-courses-scraper
cd DataCamp-courses-scraper
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Run full-catalog extraction (set COURSE_LIMIT = None in src/config.py)
python -m src.scraper

# 2. Run quantitative preprocessing & generate 300 DPI figures
python -m src.analytics
```

## 6. Governance & Constraints
* **Rate Limiting**: Uniform random jitter (`time.sleep(random.uniform(1.0, 2.2))`) between requests.
* **Scope**: Strictly non-commercial, independent research and quantitative curriculum analysis.
* **DOM Coupling**: Bound to DataCamp's `data-testid` and `data-trackid` schema at collection time; front-end updates require selector adjustments in `src/config.py`.

## 7. Citation
```bibtex
@software{Nizar4Data_DataCampScraper2026,
  author = {EL KHOU, Mohamed Nizar},
  title = {{DataCamp Course Catalog Scraper & Curriculum Analytics}},
  url = {https://github.com/Nizar4Data/DataCamp-courses-scraper},
  year = {2026}
}
```
