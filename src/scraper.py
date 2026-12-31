import random
import re
import time
from typing import Dict, List, Optional

import pandas as pd
from bs4 import BeautifulSoup
from curl_cffi import requests
from tqdm import tqdm

from src.config import (
    BASE_URL,
    CATALOG_URL,
    COURSE_LIMIT,
    CSV_OUTPUT,
    DATA_DIR,
    IMPERSONATE_BROWSER,
    MAX_DELAY,
    MIN_DELAY,
    REQUEST_TIMEOUT,
    XLSX_OUTPUT,
)


def fetch_catalog_course_urls(
    session: requests.Session, target_limit: Optional[int] = None
) -> List[str]:
    """Traverse paginated catalog endpoints and return deduplicated course URLs."""
    discovered_urls: List[str] = []
    visited_endpoints: set[str] = set()
    current_page = 1

    while True:
        response = session.get(
            f"{CATALOG_URL}?page={current_page}", timeout=REQUEST_TIMEOUT
        )
        if response.status_code != 200:
            break

        soup = BeautifulSoup(response.text, "html.parser")
        new_links_found = 0

        for anchor in soup.select('a[href^="/courses/"]'):
            href = anchor.get("href", "").split("?")[0].rstrip("/")
            if len(href.split("/")) == 3 and href not in visited_endpoints:
                visited_endpoints.add(href)
                discovered_urls.append(f"{BASE_URL}{href}")
                new_links_found += 1

                if target_limit and len(discovered_urls) >= target_limit:
                    return discovered_urls

        if new_links_found == 0:
            break

        current_page += 1
        time.sleep(random.uniform(0.5, 1.0))

    return discovered_urls


def parse_course_details(html_content: str, source_url: str) -> Dict[str, Optional[str]]:
    """Parse raw course HTML into the standardized 9-column schema."""
    soup = BeautifulSoup(html_content, "html.parser")

    # 1. Target Course Title (<h1> element)
    h1_element = soup.find("h1")
    title = h1_element.get_text(strip=True) if h1_element else None

    # 2. Target Short Summary (First clean classless <span> sibling following <h1>)
    short_summary = None
    if h1_element:
        summary_span = h1_element.find_next("span", attrs={"class": ""})
        if summary_span:
            short_summary = re.sub(r"\s+", " ", summary_span.get_text(strip=True))

    # 3. Target Skill Level (Parent node containing skill-tag-indicator SVG)
    skill_level = None
    skill_svg = soup.find(
        "svg", attrs={"data-testid": re.compile(r"^skill-tag-indicator-")}
    )
    if skill_svg and skill_svg.parent:
        skill_level = skill_svg.parent.get_text(strip=True)

    # 4. Target Duration (Extract matching metadata in localized visual badges)
    duration = None
    for meta_span in soup.find_all(
        "span",
        class_="inline-flex min-h-7 items-center gap-1 rounded-[4px] bg-[#213147] px-1.5 py-1 text-sm leading-5 text-white sm:px-2",
    ):
        if meta_span.find("svg"):
            raw_text = " ".join(meta_span.stripped_strings)
            if re.search(r"\b(hr|hrs|min|mins)\b", raw_text, re.IGNORECASE):
                duration = raw_text
                break

    # 5. Target Ratings and Reviews (Extract corresponding structured links)
    rating_score, total_reviews = None, None
    feedback_anchors = soup.select(
        'a[data-trackid="course-detail-page-reviews-anchor-link"]'
    )
    if len(feedback_anchors) >= 1:
        rating_score = feedback_anchors[0].get_text(strip=True)
    if len(feedback_anchors) >= 2:
        total_reviews = feedback_anchors[1].get_text(strip=True)

    # 6. Target Last Updated Timestamp (Text snippet following the update marker)
    last_updated = None
    for update_span in soup.find_all("span", class_="hidden text-white sm:inline"):
        raw_text = " ".join(update_span.stripped_strings)
        if raw_text.startswith("Updated"):
            last_updated = raw_text
            break

    # 7. Target Complete Description (Next sibling container following the main header)
    complete_description = None
    desc_header = soup.find("h2", string=re.compile(r"^\s*Course Description\s*$"))
    if desc_header and desc_header.parent:
        payload_container = desc_header.parent.find_next_sibling("div")
        if payload_container:
            paragraphs = [
                line.strip()
                for line in payload_container.get_text(separator="\n").splitlines()
                if line.strip()
            ]
            complete_description = "\n".join(paragraphs)

    return {
        "Title": title,
        "Level": skill_level,
        "Duration": duration,
        "Rating": rating_score,
        "Reviews": total_reviews,
        "Updated": last_updated,
        "Summary": short_summary,
        "Description": complete_description,
        "URL": source_url,
    }


def run_pipeline() -> None:
    """Execute end-to-end catalog ingestion and serialize outputs."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with requests.Session(impersonate=IMPERSONATE_BROWSER) as session:
        print("Crawling catalogue target endpoints...")
        target_urls = fetch_catalog_course_urls(session, target_limit=COURSE_LIMIT)
        print(
            f"{len(target_urls)} parsed course endpoints successfully queued for extraction.\n"
        )

        extracted_courses: List[Dict[str, Optional[str]]] = []
        for url in tqdm(target_urls, desc="Running Engine"):
            try:
                response = session.get(url, timeout=REQUEST_TIMEOUT)
                if response.status_code == 200:
                    extracted_courses.append(parse_course_details(response.text, url))
                else:
                    extracted_courses.append(
                        {"Title": f"HTTP ERROR {response.status_code}", "URL": url}
                    )
            except Exception as err:
                extracted_courses.append(
                    {"Title": f"EXCEPTION THROWN: {err}", "URL": url}
                )

            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))

    dataset_dataframe = pd.DataFrame(extracted_courses)
    dataset_dataframe.to_csv(CSV_OUTPUT, index=False, encoding="utf-8-sig")
    dataset_dataframe.to_excel(XLSX_OUTPUT, index=False)
    print(f"\nExported {len(dataset_dataframe)} records to '{CSV_OUTPUT}' and '{XLSX_OUTPUT}'.")


if __name__ == "__main__":
    run_pipeline()
