import re
from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import CSV_OUTPUT, DATA_DIR

FIGURES_DIR = Path("reports/figures")
ENRICHED_CSV = DATA_DIR / "datacamp_courses_enriched.csv"

plt.rcParams.update({
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

def _parse_duration_minutes(val: object) -> Optional[float]:
    """Convert duration strings (e.g., '1 hr - 3 hr', '30 min') to midpoint minutes."""
    if not isinstance(val, str):
        return None
    parts = val.split("-")
    mins_list = []
    for part in parts:
        hr_match = re.search(r"(\d+)\s*hr", part, re.I)
        min_match = re.search(r"(\d+)\s*min", part, re.I)
        total = (int(hr_match.group(1)) * 60 if hr_match else 0) + (
            int(min_match.group(1)) if min_match else 0
        )
        if total > 0:
            mins_list.append(total)
    return sum(mins_list) / len(mins_list) if mins_list else None

def preprocess_catalog(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw scraped fields into quantitative analytical features."""
    clean = df.copy()

    clean["rating_num"] = (
        clean["Rating"].astype(str).str.replace("+", "", regex=False).pipe(pd.to_numeric, errors="coerce")
    )

    clean["reviews_num"] = (
        clean["Reviews"]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.extract(r"(\d+)")[0]
        .pipe(pd.to_numeric, errors="coerce")
    )

    clean["duration_hours"] = clean["Duration"].apply(_parse_duration_minutes) / 60.0

    clean["updated_date"] = pd.to_datetime(
        clean["Updated"].astype(str).str.replace("Updated ", "", regex=False),
        format="%m/%Y",
        errors="coerce",
    )
    clean["updated_year"] = clean["updated_date"].dt.year
    clean["description_words"] = clean["Description"].fillna("").str.split().str.len()

    return clean

def generate_figures(df: pd.DataFrame) -> None:
    """Generate and export 4 publication-ready analytical figures."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    level_order = ["Basic", "Intermediate", "Advanced"]
    palette = ["#2ECC71", "#3498DB", "#9B59B6"]

    # Figure 1: Course Distribution & Duration by Skill Level
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.countplot(data=df, x="Level", order=level_order, hue="Level", palette=palette, legend=False, ax=axes[0])
    axes[0].set_title("Catalog Distribution by Skill Level", fontweight="bold")
    axes[0].set_xlabel("Skill Level")
    axes[0].set_ylabel("Number of Courses")

    sns.boxplot(data=df, x="Level", y="duration_hours", order=level_order, hue="Level", palette=palette, legend=False, ax=axes[1])
    axes[1].set_title("Estimated Duration Distribution by Level", fontweight="bold")
    axes[1].set_xlabel("Skill Level")
    axes[1].set_ylabel("Duration (Hours)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "01_level_and_duration.png")
    plt.close()

    # Figure 2: Learner Engagement (Reviews vs. Rating)
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(
        data=df,
        x="reviews_num",
        y="rating_num",
        hue="Level",
        hue_order=level_order,
        palette=palette,
        alpha=0.75,
        ax=ax,
    )
    ax.set_xscale("log")
    ax.set_title("Learner Rating vs. Review Volume (Log Scale)", fontweight="bold")
    ax.set_xlabel("Total Reviews (log scale)")
    ax.set_ylabel("Mean Rating")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "02_engagement_scatter.png")
    plt.close()

    # Figure 3: Catalog Maintenance Timeline (Last Updated Year)
    fig, ax = plt.subplots(figsize=(9, 5))
    year_counts = df["updated_year"].dropna().astype(int).value_counts().sort_index()
    year_counts.plot(kind="bar", color="#213147", ax=ax)
    ax.set_title("Catalog Freshness: Courses by Last Revision Year", fontweight="bold")
    ax.set_xlabel("Revision Year")
    ax.set_ylabel("Number of Courses")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "03_catalog_freshness.png")
    plt.close()

    # Figure 4: Top 15 Core Technologies in Course Titles
    tech_keywords = [
        "Python", "SQL", "R", "Power BI", "Excel", "Tableau",
        "AI", "ChatGPT", "Claude", "LLM", "Machine Learning",
        "Deep Learning", "PySpark", "Git", "AWS", "Azure", "Docker", "dbt"
    ]
    counts = {
        kw: df["Title"].str.contains(rf"\b{re.escape(kw)}\b", case=False, na=False).sum()
        for kw in tech_keywords
    }
    tech_series = pd.Series(counts).sort_values(ascending=True).tail(15)

    fig, ax = plt.subplots(figsize=(9, 6))
    tech_series.plot(kind="barh", color="#03EF62", edgecolor="#05192D", ax=ax)
    ax.set_title("Top 15 Technologies & Domains in Course Titles", fontweight="bold")
    ax.set_xlabel("Number of Courses")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "04_top_technologies.png")
    plt.close()

def run_analytics(input_path: Path = CSV_OUTPUT) -> None:
    """Execute end-to-end preprocessing, summary reporting, and figure generation."""
    raw_df = pd.read_csv(input_path)
    enriched_df = preprocess_catalog(raw_df)
    enriched_df.to_csv(ENRICHED_CSV, index=False, encoding="utf-8-sig")
    generate_figures(enriched_df)
    print(f"Processed {len(enriched_df)} courses. Enriched dataset and 4 figures saved.")

if __name__ == "__main__":
    run_analytics()
