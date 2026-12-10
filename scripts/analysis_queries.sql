-- Query 1A: International overnight stays by audience tier (2023 vs. 2025)
SELECT
    audience_tier,
    SUM(CASE WHEN year = 2023 THEN overnight_stays ELSE 0 END) AS nights_2023,
    SUM(CASE WHEN year = 2025 THEN overnight_stays ELSE 0 END) AS nights_2025,
    ROUND(100.0 * SUM(CASE WHEN year = 2025 THEN overnight_stays ELSE 0 END) /
          SUM(SUM(CASE WHEN year = 2025 THEN overnight_stays ELSE 0 END)) OVER (), 2) AS share_2025_pct,
    ROUND(100.0 * (SUM(CASE WHEN year = 2025 THEN overnight_stays ELSE 0 END)
                 - SUM(CASE WHEN year = 2023 THEN overnight_stays ELSE 0 END))
                 / SUM(CASE WHEN year = 2023 THEN overnight_stays ELSE 0 END), 2) AS growth_23_25_pct
FROM annual_tourism
WHERE geo_level = 'Country'
GROUP BY audience_tier
ORDER BY nights_2025 DESC;

-- Query 1B: Top 10 international countries (excluding XX Unknown)
WITH total_2025 AS (
    SELECT SUM(overnight_stays) AS grand_total_2025
    FROM annual_tourism
    WHERE geo_level = 'Country' AND year = 2025
)
SELECT
    a.country_name_en,
    a.audience_tier,
    SUM(CASE WHEN a.year = 2023 THEN a.overnight_stays ELSE 0 END) AS nights_2023,
    SUM(CASE WHEN a.year = 2025 THEN a.overnight_stays ELSE 0 END) AS nights_2025,
    ROUND(100.0 * SUM(CASE WHEN a.year = 2025 THEN a.overnight_stays ELSE 0 END) / t.grand_total_2025, 2) AS share_2025_pct,
    ROUND(100.0 * (SUM(CASE WHEN a.year = 2025 THEN a.overnight_stays ELSE 0 END)
                 - SUM(CASE WHEN a.year = 2023 THEN a.overnight_stays ELSE 0 END))
                 / SUM(CASE WHEN a.year = 2023 THEN a.overnight_stays ELSE 0 END), 2) AS growth_23_25_pct
FROM annual_tourism a
CROSS JOIN total_2025 t
WHERE a.geo_level = 'Country' AND a.country_code != 'XX'
GROUP BY a.country_name_en, a.audience_tier
ORDER BY nights_2025 DESC
LIMIT 10;

-- Query 2: Regional percentage split by audience tier and key countries (2025)
SELECT
    country_name_en,
    audience_tier,
    SUM(overnight_stays) AS total_nights,
    ROUND(100.0 * SUM(CASE WHEN region = 'Flemish Region' THEN overnight_stays ELSE 0 END) / SUM(overnight_stays), 1) AS flanders_pct,
    ROUND(100.0 * SUM(CASE WHEN region = 'Brussels-Capital Region' THEN overnight_stays ELSE 0 END) / SUM(overnight_stays), 1) AS brussels_pct,
    ROUND(100.0 * SUM(CASE WHEN region = 'Walloon Region' THEN overnight_stays ELSE 0 END) / SUM(overnight_stays), 1) AS wallonia_pct
FROM annual_tourism
WHERE geo_level = 'Region'
  AND year = 2025
  AND country_code IN ('NL','DE','FR','GB','US','ES','IT','LU','CA','IE','AU','SE','DK','AT')
GROUP BY country_name_en, audience_tier
ORDER BY total_nights DESC;

-- Query 3: 2025 monthly seasonality index (Belgium total)
WITH avg_2025 AS (
    SELECT AVG(total_nights) AS monthly_avg_nights
    FROM monthly_tourism
    WHERE geo_level = 'Country' AND year = 2025
)
SELECT
    m.month,
    m.year_month,
    m.total_arrivals,
    m.total_nights,
    ROUND(100.0 * m.total_nights / a.monthly_avg_nights, 1) AS seasonality_index,
    m.avg_length_of_stay
FROM monthly_tourism m
CROSS JOIN avg_2025 a
WHERE m.geo_level = 'Country' AND m.year = 2025
ORDER BY m.month;

-- Query 4: Average Length of Stay (ALOS) for major international markets (2025)
SELECT
    country_name_en,
    audience_tier,
    arrivals,
    overnight_stays,
    ROUND(1.0 * overnight_stays / arrivals, 2) AS avg_length_of_stay
FROM annual_tourism
WHERE geo_level = 'Country'
  AND year = 2025
  AND country_code != 'XX'
  AND overnight_stays >= 130000
ORDER BY avg_length_of_stay DESC;

