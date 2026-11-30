import gzip
from datetime import datetime
from io import BytesIO

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


# =========================================================
# PAGE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Eurostat Asylum Applications Trends",
    page_icon="📊",
    layout="wide",
)


# =========================================================
# DESIGN - UNHCR DATA VISUALIZATION THEME
# =========================================================
UNHCR_BLUE = "#0072BC"
DARK_BLUE = "#0B3754"
MID_BLUE = "#4F9ED0"
LIGHT_BLUE = "#CDE3F1"
PALE_BLUE = "#F4F9FC"
CYAN = "#6CD8FD"
GREEN = "#32C189"
RED = "#D25A45"
YELLOW = "#FFC740"
TEXT = "#243746"
MUTED = "#5C6F7B"
GRID = "#D9E5EC"
COLORS = [UNHCR_BLUE, GREEN, YELLOW, CYAN, RED, "#A097E3", DARK_BLUE, "#BFBFBF"]

st.markdown(
    """
    <style>
    .stApp {background:linear-gradient(180deg,#FFFFFF 0%,#F4F9FC 100%);}
    .block-container {padding-top:1rem;padding-bottom:2rem;max-width:1760px;}
    h1,h2,h3 {color:#0B3754;}
    .hero {
        padding:32px 38px 28px;border-radius:20px;color:white;margin-bottom:14px;
        background:linear-gradient(115deg,#0B3754 0%,#05568B 48%,#0072BC 100%);
        box-shadow:0 12px 30px rgba(11,55,84,.20);position:relative;overflow:hidden;
    }
    .hero:after {content:"";position:absolute;width:260px;height:260px;border-radius:50%;
        right:-90px;top:-145px;background:rgba(108,216,253,.20);}
    .hero h1 {color:white;margin:0;font-size:2.45rem;font-weight:800;letter-spacing:-.03em;}
    .hero p {color:#EAF6FC;margin:9px 0 0;font-size:1.08rem;}
    .hero .credit {color:#CDE3F1;margin-top:16px;font-size:.78rem;letter-spacing:.02em;}
    .section-title {font-size:1.25rem;font-weight:800;color:#0B3754;margin:16px 0 10px;}
    .kpi-card {background:#FFFFFF;border:1px solid #D9E5EC;border-top:4px solid #0072BC;
        padding:15px 16px;border-radius:14px;box-shadow:0 5px 16px rgba(11,55,84,.07);
        min-height:122px;box-sizing:border-box;overflow:hidden;}
    .kpi-label {color:#5C6F7B;font-size:.82rem;font-weight:650;line-height:1.25;min-height:32px;}
    .kpi-value {color:#0B3754;font-size:1.78rem;font-weight:800;line-height:1.12;
        margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
    .kpi-text {font-size:1.45rem;white-space:normal;line-height:1.15;}
    .kpi-delta {font-size:.77rem;font-weight:700;margin-top:7px;}
    .delta-up {color:#18845A;}.delta-down {color:#B83D32;}.delta-flat {color:#5C6F7B;}
    div[data-testid="stPlotlyChart"] {background:white;border:1px solid #D9E5EC;
        border-radius:15px;padding:7px;overflow:hidden;box-shadow:0 5px 16px rgba(11,55,84,.055);}
    section[data-testid="stSidebar"] {background:#0B3754;}
    section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {color:white !important;}
    section[data-testid="stSidebar"] button {border-radius:9px;}
    section[data-testid="stSidebar"] button p {color:#0B3754 !important;}
    .note {background:#FFFFFF;border-left:5px solid #0072BC;padding:11px 14px;
        border-radius:0 10px 10px 0;color:#3E5664;margin:8px 0 14px;}
    div[data-testid="stExpander"] {border:1px solid #D9E5EC;border-radius:12px;}
    div[role="radiogroup"] {justify-content:flex-end;gap:.2rem;}
    div[role="radiogroup"] label {background:#FFFFFF;border:1px solid #CDE3F1;
        padding:.35rem .7rem;border-radius:9px;}
    @media (max-width: 900px) {
        .hero {padding:24px 22px;}.hero h1 {font-size:1.85rem;}
        .kpi-value {font-size:1.42rem;}.kpi-card {min-height:112px;padding:12px;}
    }
    @media print {
        @page {size:A4 landscape;margin:10mm;}
        section[data-testid="stSidebar"],header[data-testid="stHeader"],
        div[data-testid="stToolbar"],div[data-testid="stDecoration"],
        div[data-testid="stStatusWidget"],.stDeployButton,.nav-area {display:none !important;}
        .stApp {background:#FFFFFF !important;}
        .block-container {max-width:none !important;padding:0 !important;}
        .hero {box-shadow:none !important;print-color-adjust:exact;-webkit-print-color-adjust:exact;}
        div[data-testid="stPlotlyChart"],.kpi-card,.note {box-shadow:none !important;
            break-inside:avoid;page-break-inside:avoid;}
        div[data-testid="stVerticalBlock"] > div {break-inside:avoid;page-break-inside:avoid;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# =========================================================
# EUROSTAT CONFIGURATION
# Based on the thesis ETL configuration (00_config.json)
# =========================================================
CFG = {
    "dataset": "migr_asyappctzm",
    "freq": "M",
    "unit": "PER",
    "sex": ["M", "F", "UNK"],
    "applicant": ["FRST"],
    "age": ["Y_LT14", "Y14-17", "Y18-34", "Y35-64", "Y_GE65", "UNK"],
    "chunk_size": 6,
    "start_year": 2015,
    "lag_months": 2,
}

API_BASE_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/data/dataflow/"
    f"ESTAT/{CFG['dataset']}/1.0/*.*.*.*.*.*.*"
)


# Country of asylum codes used in the dashboard.
COUNTRIES = {
    "Austria": "AT",
    "Belgium": "BE",
    "Bulgaria": "BG",
    "Croatia": "HR",
    "Cyprus": "CY",
    "Czechia": "CZ",
    "Denmark": "DK",
    "Estonia": "EE",
    "Finland": "FI",
    "France": "FR",
    "Germany": "DE",
    "Greece": "EL",
    "Hungary": "HU",
    "Iceland": "IS",
    "Ireland": "IE",
    "Italy": "IT",
    "Latvia": "LV",
    "Liechtenstein": "LI",
    "Lithuania": "LT",
    "Luxembourg": "LU",
    "Malta": "MT",
    "Netherlands": "NL",
    "Norway": "NO",
    "Poland": "PL",
    "Portugal": "PT",
    "Romania": "RO",
    "Slovakia": "SK",
    "Slovenia": "SI",
    "Spain": "ES",
    "Sweden": "SE",
    "Switzerland": "CH",
    "United Kingdom": "UK",
    "Montenegro": "ME",
}


# Nationality codes available in the dashboard.
NATIONALITIES = {
    "Afghanistan": "AF",
    "Albania": "AL",
    "Algeria": "DZ",
    "Bangladesh": "BD",
    "Belarus": "BY",
    "Cameroon": "CM",
    "China": "CN",
    "Colombia": "CO",
    "DR Congo": "CD",
    "Côte d’Ivoire": "CI",
    "Egypt": "EG",
    "Eritrea": "ER",
    "Ethiopia": "ET",
    "Georgia": "GE",
    "Guinea": "GN",
    "India": "IN",
    "Iran": "IR",
    "Iraq": "IQ",
    "Lebanon": "LB",
    "Mali": "ML",
    "Morocco": "MA",
    "Nigeria": "NG",
    "North Macedonia": "MK",
    "Pakistan": "PK",
    "Palestine": "PS",
    "Russia": "RU",
    "Senegal": "SN",
    "Serbia": "RS",
    "Somalia": "SO",
    "Sudan": "SD",
    "Syria": "SY",
    "Tunisia": "TN",
    "Türkiye": "TR",
    "Ukraine": "UA",
    "Venezuela": "VE",
}


# Coordinates are used only to position markers on the dashboard map.
CAPITALS = {
    "AT": (48.2082, 16.3738, "Vienna"),
    "BE": (50.8503, 4.3517, "Brussels"),
    "BG": (42.6977, 23.3219, "Sofia"),
    "HR": (45.8150, 15.9819, "Zagreb"),
    "CY": (35.1856, 33.3823, "Nicosia"),
    "CZ": (50.0755, 14.4378, "Prague"),
    "DK": (55.6761, 12.5683, "Copenhagen"),
    "EE": (59.4370, 24.7536, "Tallinn"),
    "FI": (60.1699, 24.9384, "Helsinki"),
    "FR": (48.8566, 2.3522, "Paris"),
    "DE": (52.5200, 13.4050, "Berlin"),
    "EL": (37.9838, 23.7275, "Athens"),
    "HU": (47.4979, 19.0402, "Budapest"),
    "IS": (64.1466, -21.9426, "Reykjavik"),
    "IE": (53.3498, -6.2603, "Dublin"),
    "IT": (41.9028, 12.4964, "Rome"),
    "LV": (56.9496, 24.1052, "Riga"),
    "LI": (47.1410, 9.5209, "Vaduz"),
    "LT": (54.6872, 25.2797, "Vilnius"),
    "LU": (49.6116, 6.1319, "Luxembourg"),
    "MT": (35.8989, 14.5146, "Valletta"),
    "NL": (52.3676, 4.9041, "Amsterdam"),
    "NO": (59.9139, 10.7522, "Oslo"),
    "PL": (52.2297, 21.0122, "Warsaw"),
    "PT": (38.7223, -9.1393, "Lisbon"),
    "RO": (44.4268, 26.1025, "Bucharest"),
    "SK": (48.1486, 17.1077, "Bratislava"),
    "SI": (46.0569, 14.5058, "Ljubljana"),
    "ES": (40.4168, -3.7038, "Madrid"),
    "SE": (59.3293, 18.0686, "Stockholm"),
    "CH": (46.9480, 7.4474, "Bern"),
    "UK": (51.5074, -0.1278, "London"),
    "ME": (42.4304, 19.2594, "Podgorica"),
}


# =========================================================
# EUROSTAT API / EXTRACTION
# =========================================================
def build_url(citizens, geos, time_periods):
    """Build the same SDMX 3.0 query structure used in the thesis ETL."""
    params = {
        "c[freq]": CFG["freq"],
        "c[unit]": CFG["unit"],
        "c[citizen]": ",".join(citizens),
        "c[sex]": ",".join(CFG["sex"]),
        "c[applicant]": ",".join(CFG["applicant"]),
        "c[age]": ",".join(CFG["age"]),
        "c[geo]": ",".join(geos),
        "c[TIME_PERIOD]": ",".join(time_periods),
        "compress": "true",
        "format": "tsv",
    }
    return API_BASE_URL, params


def read_eurostat_response(response):
    """Read Eurostat TSV data and explain clearly when the API returns another format."""
    content = response.content

    if not content:
        raise RuntimeError("Eurostat returned an empty response.")

    # Requests normally decompresses gzip automatically. This also handles
    # responses that are still gzip-compressed.
    if content[:2] == b"\x1f\x8b":
        try:
            content = gzip.decompress(content)
        except OSError as error:
            raise RuntimeError(
                f"Eurostat returned invalid gzip data: {error}"
            ) from error

    text = content.decode("utf-8-sig", errors="replace").strip()

    if not text:
        raise RuntimeError("Eurostat returned an empty text response.")

    # HTTP 200 does not always mean that the response contains TSV data.
    first_line = text.splitlines()[0].lstrip().lower()
    if first_line.startswith(("<?xml", "<html", "<!doctype html")):
        raise RuntimeError(
            "Eurostat returned an HTML/XML page instead of TSV data. "
            f"Response preview: {text[:500]}"
        )
    if first_line.startswith(("{", "[")):
        raise RuntimeError(
            "Eurostat returned JSON instead of TSV data. "
            f"Response preview: {text[:500]}"
        )

    try:
        # The Python parser is more tolerant of irregular TSV formatting than
        # pandas' default C parser, while still raising errors for bad rows.
        raw = pd.read_csv(
            BytesIO(content),
            sep="\t",
            dtype=str,
            engine="python",
        )
    except pd.errors.ParserError as error:
        lines = text.splitlines()[:6]
        preview = "\n".join(
            f"Line {index + 1} (tabs: {line.count(chr(9))}): {line[:250]}"
            for index, line in enumerate(lines)
        )
        raise RuntimeError(
            "Pandas could not parse the Eurostat response as a TSV file. "
            f"Parser error: {error}\nResponse preview:\n{preview}"
        ) from error
    except Exception as error:
        raise RuntimeError(
            "Could not read the Eurostat response as TSV data. "
            f"Error: {error}. Response preview: {text[:500]}"
        ) from error

    if raw.empty or len(raw.columns) < 2:
        raise RuntimeError(
            "Eurostat returned a TSV response without usable observation columns. "
            f"Response preview: {text[:500]}"
        )

    return raw


def parse_observation(cell):
    """Separate the numeric observation from Eurostat flags (e, p, b, etc.)."""
    if pd.isna(cell):
        return None, ""

    value_text = str(cell).strip()
    if not value_text or value_text.startswith(":"):
        return None, value_text[1:].strip() if value_text.startswith(":") else ""

    pieces = value_text.split()
    try:
        value = float(pieces[0].replace(",", ""))
    except (ValueError, IndexError):
        return None, ""

    status = " ".join(pieces[1:])
    return value, status


def transform_response(raw_data):
    """Split the SDMX key and unpivot monthly observations, following the thesis ETL."""
    if raw_data.empty:
        return pd.DataFrame()

    data = raw_data.copy()
    data.columns = [str(column).strip() for column in data.columns]
    data = data.rename(columns={data.columns[0]: "code"})

    # The first column contains the seven SDMX dimensions in this order:
    # freq, unit, citizen, sex, applicant, age, geo.
    split_cols = data["code"].astype(str).str.split(r"[,\.]", n=6, expand=True)

    if split_cols.shape[1] != 7:
        sample = data["code"].iloc[0] if not data.empty else "no data"
        raise RuntimeError(
            "Unexpected Eurostat SDMX key format. Expected 7 dimensions, "
            f"but received {split_cols.shape[1]}. Sample key: {sample}"
        )

    split_cols.columns = ["freq", "unit", "citizen", "sex", "applicant", "age", "geo"]
    data = pd.concat(
        [data.reset_index(drop=True), split_cols.reset_index(drop=True)],
        axis=1,
    )

    dimension_columns = {
        "code", "freq", "unit", "citizen", "sex", "applicant", "age", "geo"
    }
    month_columns = [column for column in data.columns if column not in dimension_columns]

    if not month_columns:
        raise RuntimeError(
            "Eurostat returned the SDMX dimensions but no monthly observation columns."
        )

    tidy = data.melt(
        id_vars=["citizen", "sex", "age", "geo"],
        value_vars=month_columns,
        var_name="Period",
        value_name="Observation",
    )

    parsed = tidy["Observation"].apply(parse_observation)
    tidy["First-time applications"] = parsed.map(lambda item: item[0])
    tidy["Status"] = parsed.map(lambda item: item[1])

    # Keep only numeric observations. Missing/suppressed values are not counted.
    tidy = tidy.dropna(subset=["First-time applications"]).copy()
    tidy["Period"] = tidy["Period"].astype(str).str.strip()
    tidy["Date"] = pd.to_datetime(tidy["Period"], format="%Y-%m", errors="coerce")
    tidy = tidy.dropna(subset=["Date"])

    return tidy


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_eurostat(citizen_codes, geo_codes, time_periods):
    """Fetch all selected nationalities in small batches to keep API requests manageable."""
    frames = []
    chunk_size = int(CFG["chunk_size"])
    chunks = [
        citizen_codes[index:index + chunk_size]
        for index in range(0, len(citizen_codes), chunk_size)
    ]

    if not chunks:
        return pd.DataFrame()

    for chunk_number, citizen_chunk in enumerate(chunks, start=1):
        url, params = build_url(citizen_chunk, geo_codes, time_periods)

        try:
            response = requests.get(
                url,
                params=params,
                headers={"Accept": "text/tab-separated-values", "User-Agent": "Mozilla/5.0 Eurostat-Asylum-Dashboard"},
                timeout=(20, 180),
            )
            response.raise_for_status()
            raw_data = read_eurostat_response(response)
            transformed = transform_response(raw_data)

        except requests.exceptions.HTTPError as error:
            response_text = ""
            if error.response is not None:
                response_text = error.response.text[:800]
            raise RuntimeError(
                f"Eurostat returned an HTTP error for request chunk "
                f"{chunk_number}/{len(chunks)}: {error}. {response_text}"
            ) from error
        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Could not connect to the Eurostat API for request chunk "
                f"{chunk_number}/{len(chunks)}: {error}"
            ) from error
        except Exception as error:
            raise RuntimeError(
                f"Eurostat extraction failed for request chunk "
                f"{chunk_number}/{len(chunks)}: {error}"
            ) from error

        if not transformed.empty:
            frames.append(transformed)

    if not frames:
        return pd.DataFrame()

    detail = pd.concat(frames, ignore_index=True)

    country_by_code = {code: name for name, code in COUNTRIES.items()}
    nationality_by_code = {code: name for name, code in NATIONALITIES.items()}

    detail["Country code"] = detail["geo"]
    detail["Country of asylum"] = detail["geo"].map(country_by_code).fillna(detail["geo"])
    detail["Nationality"] = detail["citizen"].map(nationality_by_code).fillna(detail["citizen"])
    detail["Year"] = detail["Date"].dt.year
    detail["Month"] = detail["Date"].dt.strftime("%b")

    return detail


# =========================================================
# CHART FORMATTING
# =========================================================
def style_chart(fig, title, height=420, legend=False):
    fig.update_layout(
        title=dict(
            text=title,
            x=0.02,
            y=0.96,
            xanchor="left",
            yanchor="top",
            font=dict(size=18, color=DARK_BLUE),
        ),
        height=height,
        margin=dict(l=18, r=18, t=108 if legend else 80, b=25),
        plot_bgcolor="white",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT),
        hoverlabel=dict(bgcolor="white", font_size=13),
    )

    if legend:
        fig.update_layout(
            legend=dict(
                orientation="h",
                x=0.02,
                xanchor="left",
                y=1.02,
                yanchor="bottom",
                title_text="",
            )
        )


# =========================================================
# USER INTERFACE
# =========================================================
st.markdown(
    '<div class="hero"><h1>Eurostat Asylum Applications Trends</h1>'
    '<p>First-time asylum applications in Europe</p>'
    '<div class="credit">Created by Yasin Navid</div></div>',
    unsafe_allow_html=True,
)

now = pd.Timestamp.now()
current_year = now.year

# The thesis configuration uses a two-month lag for the dynamic extraction.
latest_available_period = now.to_period("M") - CFG["lag_months"]
latest_available_year = latest_available_period.year

DEFAULT_COUNTRIES = ["Greece", "Germany", "France", "Italy", "Spain"]
DEFAULT_NATIONALITIES = ["Syria", "Afghanistan", "Türkiye", "Venezuela", "Colombia"]
DEFAULT_YEAR_RANGE = (max(CFG["start_year"], current_year - 4), current_year)


def clear_filters():
    st.session_state["countries"] = DEFAULT_COUNTRIES
    st.session_state["nationalities"] = DEFAULT_NATIONALITIES
    st.session_state["years"] = DEFAULT_YEAR_RANGE


def select_all_countries():
    st.session_state["countries"] = list(COUNTRIES.keys())


def select_all_nationalities():
    st.session_state["nationalities"] = list(NATIONALITIES.keys())


with st.sidebar:
    st.header("Dashboard filters")
    st.button(
        "↻ Clear all filters",
        use_container_width=True,
        on_click=clear_filters,
    )
    selected_years = st.slider(
        "Year range",
        min_value=CFG["start_year"],
        max_value=current_year,
        value=DEFAULT_YEAR_RANGE,
        key="years",
    )
    st.markdown("**Country of asylum**")
    st.button(
        "Select all countries",
        key="select_all_countries_button",
        use_container_width=True,
        on_click=select_all_countries,
    )
    selected_countries = st.multiselect(
        "Choose countries",
        list(COUNTRIES.keys()),
        default=DEFAULT_COUNTRIES,
        key="countries",
        label_visibility="collapsed",
        placeholder="Select countries of asylum",
    )
    st.markdown("**Nationality**")
    st.button(
        "Select all nationalities",
        key="select_all_nationalities_button",
        use_container_width=True,
        on_click=select_all_nationalities,
    )
    selected_nationalities = st.multiselect(
        "Choose nationalities",
        list(NATIONALITIES.keys()),
        default=DEFAULT_NATIONALITIES,
        key="nationalities",
        label_visibility="collapsed",
        placeholder="Select nationalities",
    )
    st.caption("Selecting all options may take longer. Results are cached for one hour.")
    st.divider()
    st.markdown(
        'Source: [Eurostat](https://ec.europa.eu/eurostat/) · SDMX 3.0 API · '
        f'{CFG["dataset"]} · applicant FRST'
    )
    st.caption(
        f"Latest requested month: {latest_available_period} "
        f"(current month minus {CFG['lag_months']} months)"
    )

if not selected_countries or not selected_nationalities:
    st.warning("Select at least one country of asylum and one nationality.")
    st.stop()

# Convert the selected year range into an explicit monthly period list.
start_year, end_year = selected_years
start_period = pd.Period(f"{start_year}-01", freq="M")
selected_end_period = pd.Period(f"{end_year}-12", freq="M")
end_period = min(selected_end_period, latest_available_period)

if end_period < start_period:
    st.warning("The selected year range is after the latest available Eurostat period.")
    st.stop()

months = pd.period_range(start_period, end_period, freq="M").strftime("%Y-%m").tolist()


# =========================================================
# FETCH DATA
# =========================================================
with st.spinner("Retrieving first-time asylum data from Eurostat..."):
    try:
        detail = fetch_eurostat(
            tuple(NATIONALITIES[name] for name in selected_nationalities),
            tuple(COUNTRIES[name] for name in selected_countries),
            tuple(months),
        )
    except RuntimeError as error:
        st.error(str(error))
        st.info(
            "If the problem continues, check the Streamlit Cloud logs and "
            "confirm that the app's requirements.txt includes requests and plotly."
        )
        st.stop()


if detail.empty:
    st.warning("Eurostat returned no numeric observations for this selection and period.")
    st.stop()


# =========================================================
# AGGREGATION
# Sum the mutually exclusive sex and age categories to obtain totals.
# =========================================================
def combine_status(values):
    statuses = sorted({value for value in values if value})
    return ", ".join(statuses)


df = (
    detail.groupby(
        [
            "Date",
            "Year",
            "Month",
            "Country code",
            "Country of asylum",
            "Nationality",
        ],
        as_index=False,
    )
    .agg(
        **{"First-time applications": ("First-time applications", "sum")},
        Status=("Status", combine_status),
    )
)

if df.empty:
    st.warning("There are no observations to display for the selected filters.")
    st.stop()


# =========================================================
# KPI CALCULATIONS
# =========================================================
latest_date = df["Date"].max()
latest_total = df.loc[
    df["Date"] == latest_date, "First-time applications"
].sum()

previous_date = latest_date - pd.DateOffset(months=1)
previous_total = df.loc[
    df["Date"] == previous_date, "First-time applications"
].sum()

change = None
if previous_total != 0:
    change = (latest_total - previous_total) / previous_total

period_total = df["First-time applications"].sum()
latest_year_total = df.loc[
    df["Year"] == latest_date.year, "First-time applications"
].sum()

top_country = (
    df.groupby("Country of asylum")["First-time applications"].sum().idxmax()
)
top_nationality = (
    df.groupby("Nationality")["First-time applications"].sum().idxmax()
)


# =========================================================
# YEAR-ON-YEAR KPI AND DISPLAY HELPERS
# =========================================================
previous_year_total = df.loc[
    df["Year"] == latest_date.year - 1, "First-time applications"
].sum()
year_change = None
if previous_year_total != 0:
    year_change = (latest_year_total - previous_year_total) / previous_year_total


def compact_number(value):
    """Use readable automatic units while retaining useful precision."""
    value = float(value)
    absolute = abs(value)
    if absolute >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B".replace(".0B", "B")
    if absolute >= 1_000_000:
        return f"{value / 1_000_000:.1f}M".replace(".0M", "M")
    if absolute >= 1_000:
        return f"{value / 1_000:.1f}K".replace(".0K", "K")
    return f"{value:,.0f}"


def delta_html(value, comparison):
    if value is None:
        return '<div class="kpi-delta delta-flat">No comparison available</div>'
    if value > 0:
        return f'<div class="kpi-delta delta-up">▲ {abs(value):.1%} up vs {comparison}</div>'
    if value < 0:
        return f'<div class="kpi-delta delta-down">▼ {abs(value):.1%} down vs {comparison}</div>'
    return f'<div class="kpi-delta delta-flat">● 0.0% vs {comparison}</div>'


def kpi_card(label, value, delta=None, text_value=False):
    value_class = "kpi-value kpi-text" if text_value else "kpi-value"
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="{value_class}" title="{value}">{value}</div>'
        f'{delta or ""}</div>',
        unsafe_allow_html=True,
    )


# Shared aggregates
monthly = (
    df.groupby(["Date", "Country of asylum"], as_index=False)["First-time applications"].sum()
)
yearly = (
    df.groupby(["Year", "Country of asylum"], as_index=False)["First-time applications"].sum()
)
country_totals = (
    df.groupby("Country of asylum", as_index=False)["First-time applications"]
    .sum().sort_values("First-time applications")
)
nationality_totals = (
    df.groupby("Nationality", as_index=False)["First-time applications"]
    .sum().sort_values("First-time applications")
)

# Top navigation keeps each view focused and makes browser printing predictable.
nav_left, nav_right = st.columns([1.15, 2.85], vertical_alignment="center")
with nav_left:
    st.caption("Choose a dashboard page")
with nav_right:
    page = st.radio(
        "Dashboard page",
        ["Overview", "Trends", "Nationalities", "Map"],
        horizontal=True,
        label_visibility="collapsed",
        key="dashboard_page",
    )

if page == "Overview":
    st.markdown('<div class="section-title">Overview</div>', unsafe_allow_html=True)
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        kpi_card("Selected-period total", compact_number(period_total))
    with k2:
        kpi_card(
            f"Latest month · {latest_date:%b %Y}",
            compact_number(latest_total),
            delta_html(change, "previous month"),
        )
    with k3:
        kpi_card(
            f"{latest_date.year} total",
            compact_number(latest_year_total),
            delta_html(year_change, "previous year"),
        )
    with k4:
        kpi_card("Top asylum country", top_country, text_value=True)
    with k5:
        kpi_card("Top nationality", top_nationality, text_value=True)

    st.markdown(
        '<div class="note">The latest year may be incomplete. Eurostat observation '
        'flags are retained in the downloadable observations where available. '
        'The dashboard sums the selected sex and age categories to calculate totals.</div>',
        unsafe_allow_html=True,
    )

    fig_overview = px.line(
        monthly, x="Date", y="First-time applications", color="Country of asylum",
        markers=True, color_discrete_sequence=COLORS,
    )
    style_chart(fig_overview, "Monthly first-time asylum applications", 500, True)
    fig_overview.update_traces(
        line=dict(width=2.7), marker=dict(size=5),
        hovertemplate="<b>%{fullData.name}</b><br>%{x|%b %Y}<br>%{y:,.0f}<extra></extra>",
    )
    fig_overview.update_xaxes(title="Month", gridcolor=GRID)
    fig_overview.update_yaxes(title="First-time applications", tickformat="~s", gridcolor=GRID)
    st.plotly_chart(fig_overview, use_container_width=True)

elif page == "Trends":
    st.markdown('<div class="section-title">Trends</div>', unsafe_allow_html=True)
    fig_monthly = px.line(
        monthly, x="Date", y="First-time applications", color="Country of asylum",
        markers=True, color_discrete_sequence=COLORS,
    )
    style_chart(fig_monthly, "Monthly first-time asylum applications", 500, True)
    fig_monthly.update_traces(
        line=dict(width=2.7), marker=dict(size=5),
        hovertemplate="<b>%{fullData.name}</b><br>%{x|%b %Y}<br>%{y:,.0f}<extra></extra>",
    )
    fig_monthly.update_xaxes(title="Month", gridcolor=GRID)
    fig_monthly.update_yaxes(title="First-time applications", tickformat="~s", gridcolor=GRID)
    st.plotly_chart(fig_monthly, use_container_width=True)

    fig_yearly = px.bar(
        yearly, x="Year", y="First-time applications", color="Country of asylum",
        barmode="group", color_discrete_sequence=COLORS,
    )
    style_chart(fig_yearly, "Annual first-time asylum applications", 470, True)
    fig_yearly.update_xaxes(title="Year", dtick=1, gridcolor=GRID)
    fig_yearly.update_yaxes(title="First-time applications", tickformat="~s", gridcolor=GRID)
    st.plotly_chart(fig_yearly, use_container_width=True)

elif page == "Nationalities":
    st.markdown('<div class="section-title">Countries and nationalities</div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        fig_country = px.bar(
            country_totals, x="First-time applications", y="Country of asylum",
            orientation="h", color_discrete_sequence=[UNHCR_BLUE], text_auto=".3s",
        )
        style_chart(fig_country, "Applications by country of asylum", 540)
        fig_country.update_traces(marker_color=UNHCR_BLUE)
        fig_country.update_xaxes(title="First-time applications", tickformat="~s", gridcolor=GRID)
        fig_country.update_yaxes(title="")
        st.plotly_chart(fig_country, use_container_width=True)
    with right:
        fig_nat = px.bar(
            nationality_totals, x="First-time applications", y="Nationality",
            orientation="h", color_discrete_sequence=[MID_BLUE], text_auto=".3s",
        )
        style_chart(fig_nat, "Applications by nationality", 540)
        fig_nat.update_traces(marker_color=MID_BLUE)
        fig_nat.update_xaxes(title="First-time applications", tickformat="~s", gridcolor=GRID)
        fig_nat.update_yaxes(title="")
        st.plotly_chart(fig_nat, use_container_width=True)

elif page == "Map":
    st.markdown('<div class="section-title">Map</div>', unsafe_allow_html=True)
    map_data = country_totals.copy()
    country_code_by_name = {name: code for name, code in COUNTRIES.items()}
    map_data["Code"] = map_data["Country of asylum"].map(country_code_by_name)
    map_data["Latitude"] = map_data["Code"].map(lambda code: CAPITALS.get(code, (None, None, None))[0])
    map_data["Longitude"] = map_data["Code"].map(lambda code: CAPITALS.get(code, (None, None, None))[1])
    map_data["Capital"] = map_data["Code"].map(lambda code: CAPITALS.get(code, (None, None, None))[2])
    map_data = map_data.dropna(subset=["Latitude", "Longitude"])
    if not map_data.empty:
        fig_map = px.scatter_map(
            map_data,
            lat="Latitude", lon="Longitude",
            size="First-time applications", size_max=48,
            hover_name="Country of asylum",
            hover_data={
                "Capital": True, "First-time applications": ":,.0f",
                "Latitude": False, "Longitude": False,
            },
            map_style="open-street-map", zoom=2.3, center={"lat": 50, "lon": 12},
        )
        fig_map.update_traces(
            marker=dict(color=UNHCR_BLUE, opacity=.78, sizemin=8),
            text=map_data["First-time applications"].map(compact_number),
            textposition="top center",
            mode="markers+text",
            textfont=dict(size=10, color=DARK_BLUE),
        )
        fig_map.update_layout(
            title=dict(text="First-time applications by country of asylum", x=.02, y=.97,
                       xanchor="left", yanchor="top", font=dict(size=18, color=DARK_BLUE)),
            height=650, margin=dict(l=8, r=8, t=65, b=8),
            paper_bgcolor="rgba(0,0,0,0)", showlegend=False,
        )
        st.plotly_chart(fig_map, use_container_width=True)
        st.caption("Bubble size represents the selected-period total. Labels use compact units (K/M/B).")
    else:
        st.info("No mapped asylum-country coordinates are available for this selection.")

# =========================================================
# DATA TABLE AND CSV DOWNLOAD
# =========================================================
with st.expander("View and download the Eurostat observations"):
    table = df[[
        "Date", "Year", "Month", "Country of asylum", "Nationality",
        "First-time applications", "Status",
    ]].sort_values(
        ["Date", "Country of asylum", "Nationality"], ascending=[False, True, True]
    ).copy()
    table["Date"] = table["Date"].dt.strftime("%Y-%m")
    st.dataframe(table, use_container_width=True, hide_index=True)
    csv_data = table.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download selected Eurostat data as CSV",
        data=csv_data,
        file_name="eurostat_first_time_asylum_applications.csv",
        mime="text/csv",
    )

st.caption(
    f"Showing {len(df):,} monthly country-nationality observations. "
    f"Source: [Eurostat](https://ec.europa.eu/eurostat/) SDMX 3.0 API · {CFG['dataset']}."
)
