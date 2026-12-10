import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "raw_data"
CLEAN_DIR = ROOT_DIR / "data_clean"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load annual files (keep_default_na=False preserves ISO code 'NA' for Namibia)
def load_annual(filepath, sheet_name, year):
    df = pd.read_excel(filepath, sheet_name=sheet_name, skiprows=1, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    df.columns = ['region_raw', 'country_code', 'country_name_raw', 'arrivals', 'overnight_stays']
    df['year'] = year
    return df

annual_raw = pd.concat([
    load_annual(RAW_DIR / "Toerisme per land van herkomst 2023.xlsx", "België-gewesten-provincies", 2023),
    load_annual(RAW_DIR / "Tourisme selon pays de provenance 2024.xlsx", "Belgique-régions-provinces", 2024),
    load_annual(RAW_DIR / "Tourisme selon pays de provenance 2025.xlsx", "Belgique-régions-provinces", 2025),
], ignore_index=True)

# 2. Standardize Dutch & French region/province names to English + assign geo_level
region_map = {
    'België': ('Belgium', 'Country'), 'Belgique': ('Belgium', 'Country'),
    'Vlaams Gewest': ('Flemish Region', 'Region'), 'Région flamande': ('Flemish Region', 'Region'),
    'Waals Gewest': ('Walloon Region', 'Region'), 'Région wallonne': ('Walloon Region', 'Region'),
    'Brussels Hoofdstedelijk Gewest': ('Brussels-Capital Region', 'Region'),
    'Région de Bruxelles-Capitale': ('Brussels-Capital Region', 'Region'),
    'Provincie Antwerpen': ('Province of Antwerp', 'Province'),
    'Province d’Anvers': ('Province of Antwerp', 'Province'),
    "Province d'Anvers": ('Province of Antwerp', 'Province'),
    'Provincie Vlaams-Brabant': ('Province of Flemish Brabant', 'Province'),
    'Province du Brabant flamand': ('Province of Flemish Brabant', 'Province'),
    'Province de Brabant flamand': ('Province of Flemish Brabant', 'Province'),
    'Provincie Waals-Brabant': ('Province of Walloon Brabant', 'Province'),
    'Province du Brabant wallon': ('Province of Walloon Brabant', 'Province'),
    'Province de Brabant wallon': ('Province of Walloon Brabant', 'Province'),
    'Provincie West-Vlaanderen': ('Province of West Flanders', 'Province'),
    'Province de Flandre occidentale': ('Province of West Flanders', 'Province'),
    'Provincie Oost-Vlaanderen': ('Province of East Flanders', 'Province'),
    'Province de Flandre orientale': ('Province of East Flanders', 'Province'),
    'Provincie Henegouwen': ('Province of Hainaut', 'Province'),
    'Province de Hainaut': ('Province of Hainaut', 'Province'),
    'Provincie Luik': ('Province of Liège', 'Province'),
    'Province de Liège': ('Province of Liège', 'Province'),
    'Provincie Limburg': ('Province of Limburg', 'Province'),
    'Province de Limbourg': ('Province of Limburg', 'Province'),
    'Provincie Luxemburg': ('Province of Luxembourg', 'Province'),
    'Province de Luxembourg': ('Province of Luxembourg', 'Province'),
    'Provincie Namen': ('Province of Namur', 'Province'),
    'Province de Namur': ('Province of Namur', 'Province'),
}

annual_raw['region_raw'] = annual_raw['region_raw'].str.strip()
annual_raw['country_code'] = annual_raw['country_code'].str.strip()
annual_raw['region'] = annual_raw['region_raw'].map(lambda x: region_map[x][0])
annual_raw['geo_level'] = annual_raw['region_raw'].map(lambda x: region_map[x][1])

# 3. Remove aggregate totals (TOTG, ETR) and domestic residents (BE)
annual_clean = annual_raw[~annual_raw['country_code'].isin(['TOTG', 'ETR', 'BE'])].copy()

# 4. Standardize top English country names, add audience_tier, compute ALOS safely
country_en_map = {
    'NL': 'Netherlands', 'DE': 'Germany', 'FR': 'France', 'GB': 'United Kingdom',
    'US': 'United States', 'ES': 'Spain', 'IT': 'Italy', 'PL': 'Poland',
    'LU': 'Luxembourg', 'CH': 'Switzerland', 'CN': 'China', 'PT': 'Portugal',
    'CA': 'Canada', 'TR': 'Turkey', 'IE': 'Ireland', 'RO': 'Romania',
    'AU': 'Australia', 'BR': 'Brazil', 'SE': 'Sweden', 'DK': 'Denmark',
    'AT': 'Austria', 'GR': 'Greece', 'SI': 'Slovenia', 'NO': 'Norway',
    'IN': 'India', 'JP': 'Japan', 'CZ': 'Czechia', 'HU': 'Hungary',
    'FI': 'Finland', 'BG': 'Bulgaria', 'KR': 'South Korea', 'MX': 'Mexico',
    'NA': 'Namibia', 'XX': 'Unknown'
}
annual_clean['country_name_en'] = annual_clean['country_code'].map(country_en_map).fillna(annual_clean['country_name_raw'])

native_english = ['GB', 'US', 'IE', 'CA', 'AU']
high_english_eu = ['NL', 'DE', 'SE', 'DK', 'AT', 'LU']

def assign_tier(code):
    if code in native_english:
        return 'Native English'
    elif code in high_english_eu:
        return 'High-English EU'
    elif code == 'XX':
        return 'Unknown'
    return 'Other'

annual_clean['audience_tier'] = annual_clean['country_code'].apply(assign_tier)
annual_clean['avg_length_of_stay'] = annual_clean.apply(
    lambda r: round(r['overnight_stays'] / r['arrivals'], 2) if r['arrivals'] > 0 else None, axis=1
)

annual_clean = annual_clean[[
    'year', 'geo_level', 'region', 'country_code', 'country_name_en',
    'audience_tier', 'arrivals', 'overnight_stays', 'avg_length_of_stay'
]]
annual_clean.to_csv(CLEAN_DIR / "belgium_tourism_annual_clean.csv", index=False)

# 5. Clean & merge monthly 2025-2026 file
arr_m = pd.read_excel(RAW_DIR / "Tour_stay_26_en.xlsx", sheet_name="Arrivals", skiprows=1)
ngt_m = pd.read_excel(RAW_DIR / "Tour_stay_26_en.xlsx", sheet_name="Nights", skiprows=1)

arr_m = arr_m[arr_m['Year'].notna()][['Region', 'Year', 'Month', 'Total (nace 55)', 'Hotels (nace 55.1)']].rename(
    columns={'Region': 'region', 'Year': 'year', 'Month': 'month',
             'Total (nace 55)': 'total_arrivals', 'Hotels (nace 55.1)': 'hotel_arrivals'}
)
ngt_m = ngt_m[ngt_m['Year'].notna()][['Region', 'Year', 'Month', 'Total (nace 55)', 'Hotels (nace 55.1)']].rename(
    columns={'Region': 'region', 'Year': 'year', 'Month': 'month',
             'Total (nace 55)': 'total_nights', 'Hotels (nace 55.1)': 'hotel_nights'}
)

monthly_clean = pd.merge(arr_m, ngt_m, on=['region', 'year', 'month'], how='inner')
for col in ['year', 'month', 'total_arrivals', 'hotel_arrivals', 'total_nights', 'hotel_nights']:
    monthly_clean[col] = monthly_clean[col].astype(int)

monthly_clean['geo_level'] = monthly_clean['region'].apply(
    lambda r: 'Country' if r == 'Belgium' else ('Region' if 'Region' in r else 'Province')
)
monthly_clean['year_month'] = monthly_clean['year'].astype(str) + '-' + monthly_clean['month'].astype(str).str.zfill(2)
monthly_clean['avg_length_of_stay'] = (monthly_clean['total_nights'] / monthly_clean['total_arrivals']).round(2)

monthly_clean = monthly_clean[[
    'year', 'month', 'year_month', 'geo_level', 'region',
    'total_arrivals', 'total_nights', 'hotel_arrivals', 'hotel_nights', 'avg_length_of_stay'
]]
monthly_clean.to_csv(CLEAN_DIR / "belgium_tourism_monthly_clean.csv", index=False)