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
UNHCR_BLUE="#0072BC"; DARK_BLUE="#0B3754"; MID_BLUE="#4F9ED0"; LIGHT_BLUE="#CDE3F1"
PALE_BLUE="#F4F9FC"; CYAN="#6CD8FD"; GREEN="#32C189"; RED="#D25A45"; YELLOW="#FFC740"
TEXT="#243746"; MUTED="#5C6F7B"; GRID="#D9E5EC"
COLORS=[UNHCR_BLUE,GREEN,YELLOW,CYAN,RED,"#A097E3",DARK_BLUE,"#BFBFBF"]
st.markdown("""
<style>
:root{
  --unhcr-blue:#0072BC;--deep:#073B5C;--navy:#0B3754;--mid:#4F9ED0;
  --pale:#F4F9FC;--line:#C7DCEB;--text:#0B3754;--muted:#526A7A;
}
html,body,[class*="css"]{font-family:Arial,"Helvetica Neue",sans-serif;}
.stApp{background:linear-gradient(180deg,#FFFFFF 0%,#F5FAFD 100%);}
.block-container{padding-top:.85rem;padding-bottom:2rem;max-width:1760px;}
h1,h2,h3{color:var(--text);}

/* Portfolio-style header */
.hero{height:132px;min-height:132px;padding:0 30px;border-radius:14px;color:#fff;margin-bottom:12px;
  background:linear-gradient(105deg,#0877C6 0%,#006DB6 56%,#0877C6 100%);
  box-shadow:0 10px 24px rgba(11,55,84,.14);display:grid;
  grid-template-columns:78px 3px minmax(0,1fr) 1px auto;align-items:center;justify-items:stretch;column-gap:18px;overflow:hidden;}
.hero-icon{width:78px;height:76px;display:flex;align-items:center;justify-content:center}.hero-icon svg{width:62px;height:62px;display:block;stroke:#fff;fill:none;stroke-width:2.35;stroke-linecap:round;stroke-linejoin:round}.hero-divider-left{width:3px;height:76px;background:rgba(255,255,255,.95);border-radius:2px;justify-self:center}.hero-divider-right{width:1px;height:58px;background:rgba(255,255,255,.88);justify-self:center}
.hero-copy{height:76px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:4px;min-width:0}.hero-copy h1{color:#fff;margin:0!important;padding:0!important;font-size:1.72rem;font-weight:800;letter-spacing:-.022em;line-height:1.04;white-space:nowrap;}
.hero-copy p{color:#fff;margin:0!important;padding:0!important;font-size:1.02rem;line-height:1.08;white-space:nowrap;}
.hero .credit{height:76px;color:#fff;font-size:.91rem;white-space:nowrap;padding:0 0 0 10px;display:flex;align-items:center;justify-content:flex-start;}
.section-title{font-size:1.36rem;font-weight:800;color:var(--text);margin:3px 0 9px;}

/* KPI cards */
.kpi-card{background:#fff;border:1px solid var(--line);border-top:4px solid var(--unhcr-blue);
  padding:12px 16px 10px;border-radius:13px;box-shadow:0 5px 14px rgba(11,55,84,.09);
  height:128px;box-sizing:border-box;overflow:hidden;display:flex;flex-direction:column;}
.kpi-label{color:var(--muted);font-size:.84rem;font-weight:650;line-height:1.2;min-height:28px;}
.kpi-value{color:var(--text);font-size:1.85rem;font-weight:800;line-height:1.08;margin-top:3px;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.kpi-text{font-size:1.45rem;white-space:normal;}
.kpi-delta{font-size:.87rem;font-weight:650;margin-top:6px;color:var(--muted);line-height:1.15;}
.delta-up,.delta-down,.delta-flat{color:var(--muted)}
.delta-up .delta-number{color:#18845A;font-weight:800}.delta-down .delta-number{color:#D43D34;font-weight:800}

/* Navigation styled as clean portfolio buttons */
main div[data-testid="stButton"] button{border-radius:8px;min-height:52px;font-size:1.04rem;width:100%;padding-left:18px;padding-right:18px;font-weight:700;
  box-shadow:none;transition:background .16s ease,border-color .16s ease,transform .16s ease;}
main div[data-testid="stButton"] button[kind="secondary"]{background:#fff;border:1.5px solid var(--unhcr-blue);color:var(--unhcr-blue);}
main div[data-testid="stButton"] button p{white-space:nowrap!important;overflow:visible!important;text-overflow:clip!important;}main div[data-testid="stButton"] button[kind="secondary"] p{color:var(--unhcr-blue)!important;}
main div[data-testid="stButton"] button[kind="secondary"]:hover{background:#EAF5FB;border-color:#05568B;transform:translateY(-1px);}
main div[data-testid="stButton"] button[kind="primary"]{background:var(--unhcr-blue);border:1.5px solid var(--unhcr-blue);color:#fff;}
main div[data-testid="stButton"] button[kind="primary"] p{color:#fff!important;}

/* Information note and visual containers */
.note{background:#fff;border:1px solid #E1ECF3;border-left:6px solid var(--unhcr-blue);
  padding:13px 18px;border-radius:0 10px 10px 0;color:#304E61;margin:12px 0 16px;
  box-shadow:0 3px 10px rgba(11,55,84,.05);}
div[data-testid="stPlotlyChart"]{background:#fff;border:1px solid var(--line);border-radius:14px;
  padding:7px;overflow:hidden;box-shadow:0 5px 16px rgba(11,55,84,.07);}
div[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:12px;}

/* Dark portfolio sidebar */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0A3C5C 0%,#06324E 100%);border-right:1px solid #164F70;}
section[data-testid="stSidebar"]>div{padding-top:1.2rem;}
section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] span{color:#fff!important;}
section[data-testid="stSidebar"] h2{font-size:1.55rem;font-weight:800;margin-bottom:1.1rem;}
section[data-testid="stSidebar"] div[data-testid="stButton"] button{background:transparent!important;
  border:2px solid rgba(255,255,255,.9)!important;border-radius:9px!important;min-height:48px;}
section[data-testid="stSidebar"] div[data-testid="stButton"] button p{color:#fff!important;font-weight:650;}
section[data-testid="stSidebar"] div[data-testid="stButton"] button:hover{background:rgba(255,255,255,.10)!important;}
section[data-testid="stSidebar"] div[data-baseweb="select"]>div{background:#fff;border-color:#fff;border-radius:9px;min-height:48px;}
section[data-testid="stSidebar"] div[data-baseweb="select"] span,
section[data-testid="stSidebar"] div[data-baseweb="select"] input{color:var(--navy)!important;}
section[data-testid="stSidebar"] [data-testid="stSlider"]{padding-top:.15rem;padding-bottom:.35rem;}
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button,
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button svg{color:#fff!important;fill:#fff!important;}
[data-testid="stSidebarCollapsedControl"] button,[data-testid="stSidebarCollapsedControl"] button svg{color:var(--navy)!important;fill:var(--navy)!important;}

@media(max-width:900px){
 .block-container{padding-top:.55rem}.hero{grid-template-columns:auto 1fr;padding:20px;gap:16px}
 .hero{height:auto;min-height:126px;padding:16px 18px;grid-template-columns:54px 2px minmax(0,1fr)}.hero-icon{width:54px;height:66px}.hero-icon svg{width:48px;height:48px}.hero-divider-left{height:64px;width:2px}.hero-copy{height:70px}.hero-copy h1{font-size:1.34rem;white-space:normal}.hero-copy p{font-size:.9rem;white-space:normal}.hero-divider-right,.hero .credit{display:none}.hero-copy p{font-size:.95rem}
 .hero .credit{grid-column:1/-1;border-left:0;border-top:1px solid rgba(255,255,255,.5);padding:10px 0 0}
 .kpi-value{font-size:1.4rem}.kpi-card{height:122px;padding:10px 12px}
}
@media print{@page{size:A4 landscape;margin:10mm}section[data-testid="stSidebar"],header[data-testid="stHeader"],
div[data-testid="stToolbar"],div[data-testid="stDecoration"],div[data-testid="stStatusWidget"],.stDeployButton,.nav-row{display:none!important}
.stApp{background:#fff!important}.block-container{max-width:none!important;padding:0!important}
.hero,div[data-testid="stPlotlyChart"],.kpi-card,.note{box-shadow:none!important;break-inside:avoid}}
</style>
""",unsafe_allow_html=True)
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
st.markdown('<div class="hero"><div class="hero-copy"><h1>Eurostat Asylum Applications Trends</h1><p>First-time asylum applications in Europe</p></div><div class="hero-divider-right"></div><div class="credit">Created by Yasin Navid</div></div>',unsafe_allow_html=True)
st.markdown("""
<style>
/* Final simplified header override */
.hero{height:132px!important;min-height:132px!important;padding:0 34px!important;display:grid!important;grid-template-columns:minmax(0,1fr) 1px auto!important;align-items:center!important;column-gap:24px!important;}
.hero-copy{height:82px!important;display:flex!important;flex-direction:column!important;justify-content:center!important;align-items:flex-start!important;gap:4px!important;min-width:0!important;}
.hero-copy h1{margin:0!important;padding:0!important;line-height:1.04!important;}
.hero-copy p{margin:0!important;padding:0!important;line-height:1.08!important;}
.hero-divider-right{width:1px!important;height:60px!important;background:rgba(255,255,255,.88)!important;justify-self:center!important;}
.hero .credit{height:82px!important;margin:0!important;padding:0!important;display:flex!important;align-items:center!important;color:#fff!important;}
@media(max-width:900px){.hero{height:auto!important;min-height:120px!important;padding:16px 20px!important;grid-template-columns:minmax(0,1fr)!important}.hero-copy{height:78px!important}.hero-divider-right,.hero .credit{display:none!important}}
</style>
""",unsafe_allow_html=True)


now = pd.Timestamp.now()
current_year = now.year

# The thesis configuration uses a two-month lag for the dynamic extraction.
latest_available_period = now.to_period("M") - CFG["lag_months"]
latest_available_year = latest_available_period.year

DEFAULT_COUNTRIES = ["Greece", "Germany", "France", "Italy", "Spain"]
DEFAULT_NATIONALITIES = ["Syria", "Afghanistan", "Türkiye", "Venezuela", "Colombia"]
DEFAULT_YEAR_RANGE = (max(CFG["start_year"], current_year - 4), current_year)


def clear_filters():
    st.session_state["countries"] = ["All EU countries"]
    st.session_state["nationalities"] = DEFAULT_NATIONALITIES
    st.session_state["years"] = DEFAULT_YEAR_RANGE


def select_all_countries():
    st.session_state["countries"] = list(COUNTRIES.keys())


def select_all_nationalities():
    st.session_state["nationalities"] = list(NATIONALITIES.keys())


with st.sidebar:
    st.header("Dashboard filters")
    st.button("↻ Clear all filters",use_container_width=True,on_click=clear_filters)
    selected_years=st.slider("Year range",min_value=CFG["start_year"],max_value=current_year,value=DEFAULT_YEAR_RANGE,key="years")
    st.markdown("**Country of asylum**")
    country_options=["All EU countries"]+list(COUNTRIES.keys())
    selected_countries=st.multiselect("Choose countries",country_options,default=["All EU countries"],key="countries",label_visibility="collapsed",placeholder="Select countries of asylum")
    st.markdown("**Nationality**")
    st.button("Select all nationalities",key="select_all_nationalities_button",use_container_width=True,on_click=select_all_nationalities)
    selected_nationalities=st.multiselect("Choose nationalities",list(NATIONALITIES.keys()),default=DEFAULT_NATIONALITIES,key="nationalities",label_visibility="collapsed",placeholder="Select nationalities")
    st.caption("Selecting all options may take longer. Results are cached for one hour.")
    st.divider()
    st.markdown('Source: [Eurostat](https://ec.europa.eu/eurostat/) · SDMX 3.0 API · '+CFG["dataset"]+' · applicant FRST')
    st.caption(f"Latest requested month: {latest_available_period} (current month minus {CFG['lag_months']} months)")

all_eu_selected="All EU countries" in selected_countries
query_countries=list(COUNTRIES.keys()) if all_eu_selected else selected_countries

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
            tuple(COUNTRIES[name] for name in query_countries),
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
# KPI HELPERS, AGGREGATES AND BUTTON NAVIGATION
# =========================================================
previous_year_total=df.loc[df["Year"]==latest_date.year-1,"First-time applications"].sum()
year_change=(latest_year_total-previous_year_total)/previous_year_total if previous_year_total else None

def compact_number(v):
    v=float(v); a=abs(v)
    if a>=1e9:return f"{v/1e9:.1f}B".replace(".0B","B")
    if a>=1e6:return f"{v/1e6:.1f}M".replace(".0M","M")
    if a>=1e3:return f"{v/1e3:.1f}K".replace(".0K","K")
    return f"{v:,.0f}"
def delta_html(v,label):
    if v is None:return '<div class="kpi-delta delta-flat">No comparison available</div>'
    cls="delta-up" if v>0 else "delta-down" if v<0 else "delta-flat"; arrow="▲" if v>0 else "▼" if v<0 else "●"
    return f'<div class="kpi-delta {cls}"><span class="delta-number">{arrow} {abs(v):.1%}</span> vs {label}</div>'
def kpi_card(label,value,delta="",text=False):
    cls="kpi-value kpi-text" if text else "kpi-value"
    st.markdown(f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="{cls}" title="{value}">{value}</div>{delta}</div>',unsafe_allow_html=True)

country_totals=df.groupby("Country of asylum",as_index=False)["First-time applications"].sum().sort_values("First-time applications")
nationality_totals=df.groupby("Nationality",as_index=False)["First-time applications"].sum().sort_values("First-time applications")
if all_eu_selected:
    monthly=df.groupby("Date",as_index=False)["First-time applications"].sum(); monthly["Series"]="All EU countries"
    yearly=df.groupby("Year",as_index=False)["First-time applications"].sum(); yearly["Series"]="All EU countries"
else:
    monthly=df.groupby(["Date","Country of asylum"],as_index=False)["First-time applications"].sum().rename(columns={"Country of asylum":"Series"})
    yearly=df.groupby(["Year","Country of asylum"],as_index=False)["First-time applications"].sum().rename(columns={"Country of asylum":"Series"})

if "dashboard_page" not in st.session_state: st.session_state.dashboard_page="Overview"
def go(page_name): st.session_state.dashboard_page=page_name
st.markdown('<div class="nav-row">',unsafe_allow_html=True)
sp1,b1,b2,b3,sp2=st.columns([0.8,1.35,1.35,1.35,0.8],gap="large")
for col,name in [(b1,"Overview"),(b2,"Trends"),(b3,"Nationalities")]:
    with col:
        st.button(name,key=f"nav_{name}",type="primary" if st.session_state.dashboard_page==name else "secondary",use_container_width=True,on_click=go,args=(name,))
st.markdown('</div>',unsafe_allow_html=True)
page=st.session_state.dashboard_page

def bubble_map(height=620):
    m=country_totals.copy(); codes={n:c for n,c in COUNTRIES.items()}; m["Code"]=m["Country of asylum"].map(codes)
    m["Latitude"]=m["Code"].map(lambda c:CAPITALS.get(c,(None,None,None))[0]); m["Longitude"]=m["Code"].map(lambda c:CAPITALS.get(c,(None,None,None))[1]); m["Capital"]=m["Code"].map(lambda c:CAPITALS.get(c,(None,None,None))[2]); m=m.dropna(subset=["Latitude","Longitude"])
    if m.empty:return None
    fig=px.scatter_map(m,lat="Latitude",lon="Longitude",size="First-time applications",size_max=52,hover_name="Country of asylum",hover_data={"Capital":True,"First-time applications":":,.0f","Latitude":False,"Longitude":False},map_style="carto-positron",zoom=2.35,center={"lat":50,"lon":12})
    fig.update_traces(marker=dict(color=UNHCR_BLUE,opacity=.92,sizemin=7))
    fig.update_layout(title=dict(text="First-time applications by country of asylum",x=.02,y=.97,xanchor="left",font=dict(size=18,color=DARK_BLUE)),height=height,margin=dict(l=8,r=8,t=65,b=8),paper_bgcolor="rgba(0,0,0,0)",showlegend=False)
    return fig

def nationality_map():
    m=nationality_totals.copy()
    geo_alias={"DR Congo":"Democratic Republic of the Congo","Côte d’Ivoire":"Ivory Coast","Türkiye":"Turkey","Russia":"Russian Federation","Palestine":"Palestine"}
    m["Map country"]=m["Nationality"].replace(geo_alias)
    fig=px.choropleth(m,locations="Map country",locationmode="country names",color="First-time applications",hover_name="Nationality",hover_data={"First-time applications":":,.0f","Map country":False},color_continuous_scale=[[0,"#CDE3F1"],[.35,"#8FC1E1"],[.7,"#4F9ED0"],[1,"#0072BC"]])
    fig.update_geos(projection_type="natural earth",showframe=False,showcoastlines=True,coastlinecolor="#B8C6CE",showland=True,landcolor="#EDF1F3",showocean=True,oceancolor="#F5FAFD",showlakes=True,lakecolor="#F5FAFD",countrycolor="#FFFFFF")
    fig.update_layout(title=dict(text="First-time applications by nationality",x=.02,xanchor="left",font=dict(size=18,color=DARK_BLUE)),height=610,margin=dict(l=8,r=8,t=65,b=8),paper_bgcolor="rgba(0,0,0,0)",coloraxis_colorbar=dict(title="Applications",tickformat="~s"))
    return fig

if page=="Overview":
    st.markdown('<div class="section-title">Overview</div>',unsafe_allow_html=True)
    c1,c2,c3,c4,c5=st.columns(5)
    with c1:kpi_card("Selected-period total",compact_number(period_total))
    with c2:kpi_card(f"Latest month · {latest_date:%b %Y}",compact_number(latest_total),delta_html(change,previous_date.strftime("%b")))
    with c3:kpi_card(f"{latest_date.year} total",compact_number(latest_year_total),delta_html(year_change,str(latest_date.year-1)))
    with c4:kpi_card("Top asylum country",top_country,text=True)
    with c5:kpi_card("Top nationality",top_nationality,text=True)
    st.markdown('<div class="note">The latest year may be incomplete. Eurostat observation flags are retained in the downloadable observations where available.</div>',unsafe_allow_html=True)
    fig=bubble_map()
    if fig is not None:st.plotly_chart(fig,use_container_width=True)
elif page=="Trends":
    st.markdown('<div class="section-title">Trends</div>',unsafe_allow_html=True)
    fig=px.line(monthly,x="Date",y="First-time applications",color="Series",markers=True,color_discrete_sequence=COLORS)
    style_chart(fig,"Monthly first-time asylum applications",500,True); fig.update_traces(line=dict(width=2.7),marker=dict(size=5),hovertemplate="<b>%{fullData.name}</b><br>%{x|%b %Y}<br>%{y:,.0f}<extra></extra>"); fig.update_xaxes(title="Month",gridcolor=GRID); fig.update_yaxes(title="First-time applications",tickformat="~s",gridcolor=GRID); st.plotly_chart(fig,use_container_width=True)
    fig=px.bar(yearly,x="Year",y="First-time applications",color="Series",barmode="group",color_discrete_sequence=COLORS)
    style_chart(fig,"Annual first-time asylum applications",470,True); fig.update_xaxes(title="Year",dtick=1,gridcolor=GRID); fig.update_yaxes(title="First-time applications",tickformat="~s",gridcolor=GRID); st.plotly_chart(fig,use_container_width=True)
elif page=="Nationalities":
    st.markdown('<div class="section-title">Nationalities</div>',unsafe_allow_html=True)
    left,right=st.columns(2)
    with left:
        fig_country=px.bar(country_totals,x="First-time applications",y="Country of asylum",orientation="h",text_auto=".3s")
        fig_country.update_traces(marker_color=UNHCR_BLUE); style_chart(fig_country,"Applications by country of asylum",560)
        fig_country.update_xaxes(title="First-time applications",tickformat="~s",gridcolor=GRID); fig_country.update_yaxes(title="")
        st.plotly_chart(fig_country,use_container_width=True)
    with right:
        fig_nat=px.bar(nationality_totals,x="First-time applications",y="Nationality",orientation="h",text_auto=".3s")
        fig_nat.update_traces(marker_color=MID_BLUE); style_chart(fig_nat,"Applications by nationality",560)
        fig_nat.update_xaxes(title="First-time applications",tickformat="~s",gridcolor=GRID); fig_nat.update_yaxes(title="")
        st.plotly_chart(fig_nat,use_container_width=True)
    st.plotly_chart(nationality_map(),use_container_width=True)

with st.expander("View and download the Eurostat observations"):
    table=df[["Date","Year","Month","Country of asylum","Nationality","First-time applications","Status"]].sort_values(["Date","Country of asylum","Nationality"],ascending=[False,True,True]).copy(); table["Date"]=table["Date"].dt.strftime("%Y-%m"); st.dataframe(table,use_container_width=True,hide_index=True); st.download_button("Download selected Eurostat data as CSV",data=table.to_csv(index=False).encode("utf-8-sig"),file_name="eurostat_first_time_asylum_applications.csv",mime="text/csv")
st.caption(f"Showing {len(df):,} monthly country-nationality observations. Source: [Eurostat](https://ec.europa.eu/eurostat/) SDMX 3.0 API · {CFG['dataset']}.")
