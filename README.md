# 🇪🇺 Eurostat Analytical Interface

### Interactive Streamlit Application for European Asylum Data

**Eurostat Analytical Interface** is an interactive data application that connects directly to the **Eurostat SDMX API**, processes monthly asylum statistics with Python, and transforms them into dynamic KPIs, trends, maps, and nationality-level insights through Streamlit.

> **Eurostat SDMX API → Python / Pandas → Interactive Analytics → Streamlit**

---

## 📌 Project Overview

The application was built to make official European asylum statistics easier to explore interactively without requiring users to download and manually process Eurostat datasets.

It focuses on **first-time asylum applications** and allows users to analyze the data across three important dimensions:

- Time: year and month
- Country of asylum
- Applicant nationality / country of citizenship

The application retrieves data directly from Eurostat at runtime, transforms the SDMX response in memory, and presents the resulting statistics through an interactive analytical interface.

Unlike my larger Eurostat Master's Thesis BI project, this project is intentionally lightweight: it does **not** use DuckDB or Power BI. It demonstrates how an external statistical API can directly power a standalone analytical web application.

---

## 🏗️ Architecture

```text
                 EUROSTAT
               SDMX 3.0 API
                    │
                    ▼
             Python Requests
                    │
                    ▼
             Pandas Processing
                    │
        Clean • Reshape • Aggregate
                    │
                    ▼
              Streamlit App
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
       KPIs       Charts       Maps
                    │
                    ▼
           Interactive Analysis
```

---

## 🔌 Eurostat API Integration

The application connects to the Eurostat **SDMX 3.0 dissemination API** using the monthly asylum dataset:

```text
migr_asyappctzm
```

The data request is configured for:

- **Frequency:** Monthly
- **Unit:** Persons
- **Applicant:** First-time applicants (`FRST`)
- **Sex:** Male, Female and Unknown
- **Age groups:** Eurostat's mutually exclusive age categories
- **Geography:** Selected European asylum countries
- **Citizenship:** Selected applicant nationalities
- **Time:** User-selected reporting period

The API structure used by the application follows the extraction approach developed and tested in my Master's Thesis ETL pipeline.

A simplified request structure is:

```text
Eurostat SDMX API
        │
        ├── dataset = migr_asyappctzm
        ├── frequency = M
        ├── unit = PER
        ├── applicant = FRST
        ├── citizenship
        ├── sex
        ├── age
        ├── geography
        └── time period
```

---

## 🔄 Data Processing

Eurostat returns the statistical data in a multidimensional SDMX/TSV structure.

Python and Pandas are used to transform this into an analytics-ready dataset.

The processing workflow includes:

1. Construct the Eurostat API request dynamically
2. Retrieve the selected asylum observations
3. Read the Eurostat TSV response
4. Separate SDMX dimensions
5. Convert wide monthly observations into row-level records
6. Clean observation values and Eurostat status flags
7. Map codes to readable country and nationality labels
8. Create standardized monthly dates
9. Aggregate the data for KPIs and visualizations

The resulting analytical structure contains fields conceptually similar to:

```text
Month
Year
Country of Asylum
Nationality
Sex
Age Group
Applications
```

All processing happens dynamically in Python. No pre-generated CSV dataset is required for the dashboard.

---

## 📊 Interactive Dashboard

The interface provides an analytical overview of first-time asylum applications in Europe.

### Key indicators

The dashboard dynamically calculates indicators such as:

- Total first-time asylum applications
- Latest-period applications
- Change over time
- Country-level totals
- Nationality-level totals
- Leading countries of asylum
- Leading applicant nationalities

The indicators update automatically when the user changes the selected filters.

---

## 📈 Trend Analysis

Monthly data is visualized over time to make changes in asylum applications easier to identify.

The time-series analysis can be used to explore:

- Long-term asylum trends
- Monthly changes
- Peaks and declines
- Differences between asylum countries
- Differences across nationalities
- Recent developments relative to historical periods

---

## 🌍 Geographic Analysis

The application includes an interactive European map for comparing asylum statistics geographically.

The map uses proportional markers to make differences between selected countries visually clear.

Users can explore geographic patterns while retaining access to underlying country-level values through interactive tooltips.

---

## 🧭 Nationality Analysis

The application also provides analysis by applicant nationality / country of citizenship.

This allows users to explore questions such as:

- Which nationalities account for the highest number of first-time asylum applications?
- How does nationality composition differ across asylum countries?
- How do application trends for specific nationalities change over time?
- Which asylum countries receive similar or different applicant populations?

---

## 🎛️ Interactive Filtering

Users can dynamically control the analysis through filters such as:

- Country of asylum
- Nationality
- Reporting period

A broader **All EU countries** view can be used for aggregated European analysis rather than displaying every country as an individual series simultaneously.

The dashboard recalculates the relevant metrics and visualizations based on the selected analytical context.

---

## 🎨 Interface Design

The application uses a clean blue visual identity inspired by institutional humanitarian and statistical reporting.

The interface was designed around:

- Clear KPI cards
- Consistent blue data-visualization palette
- Wide analytical workspace
- Interactive Plotly charts
- Geographic visualization
- Responsive Streamlit layout
- Clear separation of filters, indicators and analytical sections

The goal was to make the application feel like an analytical product rather than a collection of individual Python charts.

---

## 📥 Data Export

Processed observations can be made available for download so users can continue their analysis outside the application.

This creates a simple workflow:

```text
Eurostat
   ↓
Interactive filtering
   ↓
Python transformation
   ↓
Visualization
   ↓
Downloadable analytical data
```

---

## 🛠️ Technology Stack

| Area | Technology |
|---|---|
| Data Source | Eurostat |
| API | Eurostat SDMX 3.0 API |
| Language | Python |
| Data Processing | Pandas |
| API / HTTP | Requests |
| Visualization | Plotly |
| Application Framework | Streamlit |
| Deployment | Streamlit Community Cloud |
| Version Control | Git / GitHub |

---

## 📁 Repository Structure

A minimal version of the project can be organized as:

```text
eurostat-app/
│
├── streamlit_app.py
├── requirements.txt
└── README.md
```

No local asylum dataset is required because the application retrieves its data from Eurostat through the API.

---

## 🚀 Running the Application

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd eurostat-app
```

### 2. Install the dependencies

```bash
pip install -r requirements.txt
```

A typical `requirements.txt` contains:

```text
streamlit
pandas
plotly
requests
```

### 3. Run Streamlit

```bash
streamlit run streamlit_app.py
```

The application will launch locally and retrieve the requested data directly from Eurostat.

No API key is required for the public Eurostat data used by this project.

---

## ☁️ Deployment

The project can be deployed directly from GitHub using **Streamlit Community Cloud**.

The deployment requires only the application and dependency files:

```text
streamlit_app.py
requirements.txt
```

Because the application retrieves public Eurostat data, no database credentials or API secrets are required for the core data connection.

---

## 💡 Analytical Questions

The application can help answer questions such as:

- How are first-time asylum applications changing over time?
- Which European countries receive the highest numbers of applications?
- Which applicant nationalities are most represented?
- How do asylum patterns compare between European countries?
- Which months experienced unusually high or low application volumes?
- How has a specific nationality's application pattern changed over time?
- How does the EU-wide trend compare across different periods?

---

## 🎯 What This Project Demonstrates

This project demonstrates the ability to build a complete lightweight analytical product from a public API.

### API Integration

Dynamic retrieval of multidimensional statistical data from Eurostat's SDMX API rather than relying on static local datasets.

### Data Transformation

Processing, reshaping, cleaning and aggregating API responses with Python and Pandas.

### Analytical Thinking

Converting raw asylum observations into meaningful indicators, comparisons, geographic views and trends.

### Data Visualization

Building interactive Plotly charts and geographic visualizations suited to exploratory analysis.

### Application Development

Turning Python analysis into a usable browser-based analytical interface with Streamlit.

### Deployment

Publishing the complete application through GitHub and Streamlit Community Cloud.

---

## 🔗 Related Project

This application is related to my larger **End-to-End Eurostat Asylum Analytics** Master's Thesis project.

The two projects demonstrate different architectural approaches:

```text
EUROSTAT ANALYTICAL INTERFACE
Eurostat API
      ↓
Python
      ↓
Streamlit
```

versus:

```text
MASTER'S THESIS BI SOLUTION
Eurostat API
      ↓
Python ETL
      ↓
DuckDB Data Warehouse
      ↓
Power BI + Machine Learning
```

The Streamlit project focuses on **direct, interactive API analytics**, while the Master's Thesis project demonstrates a more complete **ETL, warehousing, BI and machine-learning architecture**.

---

## 🚀 Potential Future Improvements

Possible extensions include:

- Additional Eurostat asylum indicators
- Demographic analysis by age and sex
- Automated API data-quality checks
- Additional geographic views
- Forecasting integration
- Cached historical extracts for faster loading
- More advanced country-comparison tools
- Downloadable dashboard reports
- Additional migration datasets from Eurostat

---

## 👤 Author

**Yasin Navid**

*Data Analytics Portfolio Project | Python • Eurostat API • Pandas • Plotly • Streamlit*
