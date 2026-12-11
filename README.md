# 🇧🇪 Understanding Belgium's International Visitors: A Launch Strategy for ***Belgium Unwrapped***

> **Executive Summary:** An end-to-end data analytics case study built for ***Belgium Unwrapped***, an English-language blog sharing 99 illustrated postcards about Belgium (*"Discover Belgium beyond the obvious"*). Using official Belgian federal tourism statistics from **Statbel (2023–2026)**, this project identifies high-potential English-accessible visitor markets, uncovers a major regional storytelling gap in Wallonia, and establishes a seasonal launch calendar for digital content and a physical postcard-by-mail service.

## 📌 Business Problem & Objectives

While I will primarily rely on my personal experience to shape each story, without data I might miss the opportunity to meet real international demand, especially when deciding which regions to spotlight and when to launch digital stories and physical postcards.

**Business Task:** Analyze official Belgian inbound tourism statistics (2023–2026) to quantify which international markets generate the most overnight stays, how those visitors distribute across Belgium's regions, when travel peaks occur, and how long visitors stay—translating findings into an actionable editorial and launch roadmap.

## 🛠️ Tech Stack & Repository Structure

* **Data Cleaning & ETL:** Python (`pandas`, `openpyxl`)

* **Data Analysis & Aggregation:** SQL (`GROUP BY`, conditional aggregation, CTEs, window functions)

* **Data Visualization & BI:** Tableau Public & Matplotlib

```
belgium-unwrapped-tourism-analytics/
├── README.md
├── raw_data/             # Original Statbel Excel workbooks
├── data_clean/           # Cleaned CSV datasets
├── scripts/              # Cleaning script and SQL analysis
├── visuals/              # Charts
└── report/                # Capstone Report

```
## Setup and run

Requires Python 3. From the project root, create a virtual environment, install the dependencies, and run the cleaning script (macOS/Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/clean_statbel_data.py

```


## 🔗 Links & Contact

* **Author:** `Natallya KAVAL KOVA` — `https://www.linkedin.com/in/natallya-kaval-kova-56a8ab172/`

**Interactive Dashboard:** [Tableau Public Dashboard](https://public.tableau.com/app/profile/natalya.kovalkova/viz/Belgium_Unwrapped_Capstone/BelgiumUnwrappedDashboard#1)