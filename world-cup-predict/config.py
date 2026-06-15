"""
World Cup Predict - Configuration
Edit this file to change API settings.
"""

API_KEY = "2d3b6acc2c164c9ba075f7310a89c269"
BASE_URL = "https://api.football-data.org/v4"

# World Cup 2026 competition ID on football-data.org
# WC = 2000 (FIFA World Cup), we also check WCQ for qualifiers
COMPETITION_ID = 2000  # FIFA World Cup

# Cache settings (seconds)
CACHE_TTL = 300  # 5 minutes

# Refresh intervals (seconds)
REFRESH_INTERVALS = {
    "fast": 60,
    "normal": 120,
    "slow": 300,
}

# App metadata
APP_NAME = "World Cup Predict"
APP_VERSION = "1.0.0"
APP_SUBTITLE = "AI-Powered FIFA World Cup Predictions"

# Colors
COLORS = {
    "dark_blue": "#041E42",
    "light_blue": "#00AEEF",
    "gold": "#C9A227",
    "white": "#FFFFFF",
    "dark_gray": "#121212",
    "success": "#00C853",
    "warning": "#FFD600",
    "danger": "#FF3D00",
    "card_bg": "#0a2540",
    "card_border": "#1a3a5c",
}

# FlagCDN base URL
FLAG_CDN = "https://flagcdn.com/w160"

# Country code mapping (team name -> ISO 2-letter code)
COUNTRY_CODES = {
    "Argentina": "ar",
    "Brazil": "br",
    "France": "fr",
    "Germany": "de",
    "Spain": "es",
    "England": "gb-eng",
    "Portugal": "pt",
    "Netherlands": "nl",
    "Belgium": "be",
    "Italy": "it",
    "Uruguay": "uy",
    "Colombia": "co",
    "Mexico": "mx",
    "United States": "us",
    "Canada": "ca",
    "Morocco": "ma",
    "Senegal": "sn",
    "Japan": "jp",
    "South Korea": "kr",
    "Australia": "au",
    "Saudi Arabia": "sa",
    "Iran": "ir",
    "Ecuador": "ec",
    "Switzerland": "ch",
    "Croatia": "hr",
    "Denmark": "dk",
    "Poland": "pl",
    "Serbia": "rs",
    "Ghana": "gh",
    "Cameroon": "cm",
    "Tunisia": "tn",
    "Qatar": "qa",
    "Costa Rica": "cr",
    "Wales": "gb-wls",
    "Austria": "at",
    "Czech Republic": "cz",
    "Hungary": "hu",
    "Romania": "ro",
    "Slovakia": "sk",
    "Slovenia": "si",
    "Turkey": "tr",
    "Ukraine": "ua",
    "Scotland": "gb-sct",
    "Greece": "gr",
    "Albania": "al",
    "Bosnia and Herzegovina": "ba",
    "Finland": "fi",
    "Iceland": "is",
    "Ireland": "ie",
    "North Macedonia": "mk",
    "Norway": "no",
    "Sweden": "se",
    "Peru": "pe",
    "Chile": "cl",
    "Venezuela": "ve",
    "Paraguay": "py",
    "Bolivia": "bo",
    "Panama": "pa",
    "Honduras": "hn",
    "Jamaica": "jm",
    "Ivory Coast": "ci",
    "Nigeria": "ng",
    "Egypt": "eg",
    "Algeria": "dz",
    "South Africa": "za",
    "Zambia": "zm",
    "Mali": "ml",
    "Burkina Faso": "bf",
    "Guinea": "gn",
    "Guinea-Bissau": "gw",
    "Cape Verde": "cv",
    "Mauritania": "mr",
    "Mozambique": "mz",
    "Tanzania": "tz",
    "Uganda": "ug",
    "Zimbabwe": "zw",
    "Iraq": "iq",
    "Jordan": "jo",
    "Kuwait": "kw",
    "Lebanon": "lb",
    "Oman": "om",
    "Palestine": "ps",
    "Syria": "sy",
    "United Arab Emirates": "ae",
    "Uzbekistan": "uz",
    "Indonesia": "id",
    "Thailand": "th",
    "Vietnam": "vn",
    "China PR": "cn",
    "India": "in",
    "New Zealand": "nz",
    "Panama": "pa",
    "Trinidad and Tobago": "tt",
    "Cuba": "cu",
    "Guatemala": "gt",
    "El Salvador": "sv",
    "Nicaragua": "ni",
    "Curaçao": "cw",
    "Haiti": "ht",
    "Suriname": "sr",
    "Barbados": "bb",
    "Belize": "bz",
}