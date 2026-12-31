from pathlib import Path

# Target endpoints
BASE_URL = "https://datacamp.com"
CATALOG_URL = f"{BASE_URL}/courses-all"

# Execution parameters (set to None for full-catalog ingestion)
COURSE_LIMIT = None
MAX_PAGES = 45
IMPERSONATE_BROWSER = "chrome"

# Rate limiting (uniform random jitter in seconds)
MIN_DELAY = 1.0
MAX_DELAY = 2.2
REQUEST_TIMEOUT = 20

# Output paths
DATA_DIR = Path("data/processed")
CSV_OUTPUT = DATA_DIR / "datacamp_courses.csv"
XLSX_OUTPUT = DATA_DIR / "datacamp_courses.xlsx"
