# Graduate Environmental Job Search Bot

A Streamlit app that searches **UK graduate and early-career environmental jobs** using the **Adzuna Jobs API**.

It is tailored to roles in:
- environmental management
- sustainability / ESG
- carbon / net zero
- GIS
- LCA
- EIA
- compliance
- renewables
- infrastructure-related environmental roles

The app automatically applies early-career filters, exclusions for senior/non-target roles, and a custom fit score from 0 to 10.

---

## 1) Install requirements

From the project folder:

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## 2) Run the app

```bash
streamlit run app.py
```

Then open the local URL shown by Streamlit (normally `http://localhost:8501`).

---

## 3) Get and use Adzuna API keys

1. Create an account at Adzuna Developer portal.
2. Create an app to receive:
   - **APP ID**
   - **APP KEY**
3. Start the Streamlit app.
4. In the sidebar, paste APP ID and APP KEY into the secure fields.

> The app does **not** hard-code keys; credentials are entered at runtime.

---

## 4) Default search setup

### Default keywords
- graduate environmental consultant
- graduate sustainability consultant
- environmental internship
- sustainability internship
- carbon analyst graduate
- net zero graduate
- ESG analyst graduate
- graduate EIA consultant
- graduate GIS analyst
- environmental compliance assistant
- renewable energy graduate
- assistant environmental consultant
- junior sustainability consultant

### Default locations
- Glasgow
- Edinburgh
- Scotland
- Manchester
- Birmingham
- Leeds
- London
- United Kingdom
- Remote

---

## 5) Filtering logic

### Include filter (early-career focus)
Jobs are kept if text indicates one or more of:
- graduate
- internship / intern
- placement
- trainee
- assistant
- junior
- entry-level
- early-career

### Exclusion filter
Jobs are removed if they include terms such as:
- senior
- principal
- director
- manager
- chartered-only
- ecology licence-only
- Environmental Health Officer
- civil engineer
- mechanical engineer
- electrical engineer

---

## 6) Fit score meaning (0 to 10)

The fit score estimates relevance to this profile:
- MSc Environmental Management (Glasgow Caledonian University)
- environmental monitoring, compliance, inspections, field data collection
- reporting, regulatory support, project support
- GIS, LCA, carbon/net zero, ESG, EIA, renewables
- Excel and data analysis

### Score bands
- **8–10**: Top Priority
- **6–7**: Strong
- **4–5**: Possible
- **0–3**: Low

The score increases with profile-matching skills and early-career language, and decreases with excluded senior/non-target role signals.

---

## 7) Output features

The app provides:
- Top Priority jobs in expandable cards
- Full results table with:
  - Job Title
  - Company
  - Location
  - Job Level
  - Fit Score
  - CV Angle
  - Short Fit
  - Apply Link
  - Date Posted
  - Status
  - Notes
- CV angle suggestions:
  - Carbon / Net Zero CV
  - Sustainability / ESG CV
  - EIA / Environmental Planning CV
  - GIS / Environmental Data CV
  - Renewables / Energy CV
  - Compliance / Environmental Monitoring CV
  - General Environmental Graduate CV
- Download buttons for CSV and Excel

---

## 8) Quick check

```bash
python -m py_compile app.py
```

If no output appears, compilation passed.
