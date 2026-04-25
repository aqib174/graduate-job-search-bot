import io
from datetime import datetime
from typing import Dict, List, Tuple

import pandas as pd
import requests
import streamlit as st


st.set_page_config(page_title="Graduate Environmental Job Search Bot", layout="wide")

DEFAULT_KEYWORDS = [
    "graduate environmental consultant",
    "graduate sustainability consultant",
    "environmental internship",
    "sustainability internship",
    "carbon analyst graduate",
    "net zero graduate",
    "ESG analyst graduate",
    "graduate EIA consultant",
    "graduate GIS analyst",
    "environmental compliance assistant",
    "renewable energy graduate",
    "assistant environmental consultant",
    "junior sustainability consultant",
]

DEFAULT_LOCATIONS = [
    "Glasgow",
    "Edinburgh",
    "Scotland",
    "Manchester",
    "Birmingham",
    "Leeds",
    "London",
    "United Kingdom",
    "Remote",
]

INCLUDE_TERMS = [
    "graduate",
    "intern",
    "internship",
    "placement",
    "trainee",
    "assistant",
    "junior",
    "entry",
    "entry-level",
    "early career",
    "early-career",
]

EXCLUDE_TERMS = [
    "senior",
    "principal",
    "director",
    "manager",
    "chartered",
    "ecology licence",
    "ecology license",
    "environmental health officer",
    "civil engineer",
    "mechanical engineer",
    "electrical engineer",
]

PROFILE_TERMS = {
    "education": ["msc", "environmental management", "glasgow caledonian university", "gcu"],
    "core": [
        "environmental monitoring",
        "compliance",
        "inspection",
        "field data",
        "reporting",
        "regulatory",
        "project support",
    ],
    "specialist": [
        "gis",
        "lca",
        "carbon",
        "net zero",
        "esg",
        "eia",
        "renewables",
        "excel",
        "data analysis",
    ],
}

CV_ANGLE_RULES = {
    "Carbon / Net Zero CV": ["carbon", "net zero", "decarbon", "climate"],
    "Sustainability / ESG CV": ["sustainability", "esg", "csr", "sustainable"],
    "EIA / Environmental Planning CV": ["eia", "planning", "impact assessment"],
    "GIS / Environmental Data CV": ["gis", "spatial", "mapping", "data"],
    "Renewables / Energy CV": ["renewable", "energy", "solar", "wind", "grid"],
    "Compliance / Environmental Monitoring CV": ["compliance", "monitor", "regulatory", "permit"],
}


def normalize_text(*parts: str) -> str:
    return " ".join([p for p in parts if p]).lower()


@st.cache_data(show_spinner=False)
def fetch_adzuna_jobs(app_id: str, app_key: str, keyword: str, location: str, pages: int = 1) -> List[Dict]:
    all_jobs: List[Dict] = []
    base_url = "https://api.adzuna.com/v1/api/jobs/gb/search"
    for page in range(1, pages + 1):
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": 50,
            "what": keyword,
            "where": location,
            "content-type": "application/json",
            "sort_by": "date",
        }
        url = f"{base_url}/{page}"
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            payload = response.json()
            all_jobs.extend(payload.get("results", []))
        except requests.RequestException as exc:
            st.warning(f"API request failed for '{keyword}' in '{location}' (page {page}): {exc}")
    return all_jobs


def classify_job_level(text: str) -> str:
    if any(term in text for term in ["intern", "internship", "placement"]):
        return "Internship / Placement"
    if any(term in text for term in ["trainee", "graduate", "entry", "early career", "early-career"]):
        return "Graduate / Trainee"
    if any(term in text for term in ["assistant", "junior"]):
        return "Junior / Assistant"
    return "Unclear"


def short_fit_reason(text: str) -> str:
    reasons: List[str] = []
    if any(t in text for t in ["gis", "mapping", "spatial"]):
        reasons.append("Good GIS/data match")
    if any(t in text for t in ["eia", "impact assessment", "planning"]):
        reasons.append("Aligned with EIA/planning")
    if any(t in text for t in ["carbon", "net zero", "decarbon"]):
        reasons.append("Strong carbon/net-zero angle")
    if any(t in text for t in ["esg", "sustainability"]):
        reasons.append("Sustainability/ESG relevance")
    if any(t in text for t in ["compliance", "regulatory", "monitoring"]):
        reasons.append("Compliance/monitoring fit")
    if any(t in text for t in ["renewable", "energy", "solar", "wind"]):
        reasons.append("Renewables/energy exposure")
    if not reasons:
        return "General environmental graduate match"
    return "; ".join(reasons[:2])


def suggest_cv_angle(text: str) -> str:
    best_angle = "General Environmental Graduate CV"
    best_hits = 0
    for angle, terms in CV_ANGLE_RULES.items():
        hits = sum(1 for t in terms if t in text)
        if hits > best_hits:
            best_hits = hits
            best_angle = angle
    return best_angle


def calculate_fit_score(title: str, description: str, location: str) -> int:
    text = normalize_text(title, description, location)

    score = 2.0

    include_hits = sum(1 for term in INCLUDE_TERMS if term in text)
    score += min(include_hits * 0.8, 2.0)

    if any(term in text for term in PROFILE_TERMS["education"]):
        score += 0.7

    core_hits = sum(1 for term in PROFILE_TERMS["core"] if term in text)
    specialist_hits = sum(1 for term in PROFILE_TERMS["specialist"] if term in text)

    score += min(core_hits * 0.7, 3.0)
    score += min(specialist_hits * 0.6, 2.5)

    if "remote" in text or "united kingdom" in text:
        score += 0.3

    exclude_hits = sum(1 for term in EXCLUDE_TERMS if term in text)
    score -= min(exclude_hits * 2.0, 7.0)

    if any(t in text for t in ["graduate", "intern", "trainee", "assistant", "junior"]):
        score += 1.0

    return max(0, min(10, int(round(score))))


def is_relevant_early_career_role(title: str, description: str) -> bool:
    text = normalize_text(title, description)
    include_ok = any(term in text for term in INCLUDE_TERMS)
    exclude_bad = any(term in text for term in EXCLUDE_TERMS)
    return include_ok and not exclude_bad


def format_date(date_iso: str) -> str:
    if not date_iso:
        return ""
    try:
        dt = datetime.fromisoformat(date_iso.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return date_iso[:10]


def status_from_score(score: int) -> str:
    if score >= 8:
        return "Top Priority"
    if score >= 6:
        return "Strong"
    if score >= 4:
        return "Possible"
    return "Low"


st.title("Graduate Environmental Job Search Bot")
st.caption(
    "Search UK graduate and early-career environmental opportunities using the Adzuna Jobs API."
)

with st.sidebar:
    st.header("Adzuna API Credentials")
    app_id = st.text_input("Adzuna APP ID", type="password")
    app_key = st.text_input("Adzuna APP KEY", type="password")

    st.divider()
    pages_to_fetch = st.slider("Pages per keyword/location", min_value=1, max_value=3, value=1)

    keywords_text = st.text_area(
        "Search keywords (one per line)",
        value="\n".join(DEFAULT_KEYWORDS),
        height=220,
    )

    locations_text = st.text_area(
        "Locations (one per line)",
        value="\n".join(DEFAULT_LOCATIONS),
        height=180,
    )

keywords = [k.strip() for k in keywords_text.splitlines() if k.strip()]
locations = [l.strip() for l in locations_text.splitlines() if l.strip()]

if "search_results" not in st.session_state:
    st.session_state.search_results = pd.DataFrame()

search_clicked = st.button("Search Jobs", type="primary", use_container_width=True)

if search_clicked:
    if not app_id or not app_key:
        st.error("Please enter both Adzuna APP ID and APP KEY in the sidebar.")
    elif not keywords or not locations:
        st.error("Please provide at least one keyword and one location.")
    else:
        with st.spinner("Searching jobs from Adzuna..."):
            raw_results: List[Dict] = []
            progress = st.progress(0)
            total_steps = len(keywords) * len(locations)
            current_step = 0

            for kw in keywords:
                for loc in locations:
                    raw_results.extend(fetch_adzuna_jobs(app_id, app_key, kw, loc, pages=pages_to_fetch))
                    current_step += 1
                    progress.progress(min(current_step / max(total_steps, 1), 1.0))

            progress.empty()

            dedup: Dict[Tuple[str, str], Dict] = {}
            for job in raw_results:
                title = job.get("title", "")
                company = (job.get("company") or {}).get("display_name", "Unknown")
                key = (title.strip().lower(), company.strip().lower())
                if key not in dedup:
                    dedup[key] = job

            processed_rows = []
            for job in dedup.values():
                title = job.get("title", "")
                description = job.get("description", "")
                company = (job.get("company") or {}).get("display_name", "Unknown")
                location = (job.get("location") or {}).get("display_name", "")
                redirect_url = job.get("redirect_url", "")
                created = format_date(job.get("created", ""))

                if not is_relevant_early_career_role(title, description):
                    continue

                full_text = normalize_text(title, description, location)
                score = calculate_fit_score(title, description, location)
                level = classify_job_level(full_text)
                cv_angle = suggest_cv_angle(full_text)
                short_fit = short_fit_reason(full_text)
                status = status_from_score(score)

                processed_rows.append(
                    {
                        "Job Title": title,
                        "Company": company,
                        "Location": location,
                        "Job Level": level,
                        "Fit Score": score,
                        "CV Angle": cv_angle,
                        "Short Fit": short_fit,
                        "Apply Link": redirect_url,
                        "Date Posted": created,
                        "Status": status,
                        "Notes": "Prioritize tailored application if score >= 8.",
                        "Description": description,
                    }
                )

            if not processed_rows:
                st.warning("No matching early-career environmental roles found with current filters.")
                st.session_state.search_results = pd.DataFrame()
            else:
                df = pd.DataFrame(processed_rows)
                df = df.sort_values(by=["Fit Score", "Date Posted"], ascending=[False, False]).reset_index(drop=True)
                st.session_state.search_results = df
                st.success(f"Found {len(df)} filtered roles.")

results_df = st.session_state.search_results

if not results_df.empty:
    st.subheader("Top Priority Jobs")
    top_jobs = results_df[results_df["Status"] == "Top Priority"].head(10)
    if top_jobs.empty:
        st.info("No Top Priority jobs yet. Try expanding keywords or locations.")
    else:
        for idx, row in top_jobs.iterrows():
            with st.expander(f"{row['Job Title']} — {row['Company']} ({row['Fit Score']}/10)"):
                st.markdown(f"**Location:** {row['Location']}")
                st.markdown(f"**Date Posted:** {row['Date Posted']}")
                st.markdown(f"**CV Angle:** {row['CV Angle']}")
                st.markdown(f"**Short Fit:** {row['Short Fit']}")
                st.markdown(f"**Apply:** [Open job link]({row['Apply Link']})")
                st.markdown(f"**Notes:** {row['Notes']}")
                st.write((row.get("Description") or "")[:1000] + "...")

    st.subheader("All Filtered Results")
    display_cols = [
        "Job Title",
        "Company",
        "Location",
        "Job Level",
        "Fit Score",
        "CV Angle",
        "Short Fit",
        "Apply Link",
        "Date Posted",
        "Status",
        "Notes",
    ]

    st.dataframe(results_df[display_cols], use_container_width=True, hide_index=True)

    csv_data = results_df[display_cols].to_csv(index=False).encode("utf-8")
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        results_df[display_cols].to_excel(writer, index=False, sheet_name="jobs")
    excel_buffer.seek(0)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="graduate_environmental_jobs.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            label="Download Excel",
            data=excel_buffer,
            file_name="graduate_environmental_jobs.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
else:
    st.info("Enter API keys, adjust keywords/locations if needed, and click **Search Jobs**.")

with st.expander("How Fit Score works (0-10)"):
    st.markdown(
        """
        - Score starts from a baseline and increases when roles match graduate/early-career wording.
        - Additional points are awarded for profile-relevant terms:
          environmental monitoring, compliance, inspections, reporting, GIS, LCA, carbon/net zero,
          ESG, EIA, renewables, Excel, and data analysis.
        - Points are deducted for exclusion criteria such as senior/principal/manager-level or non-target engineering roles.
        - **8-10** = Top Priority, **6-7** = Strong, **4-5** = Possible, **0-3** = Low.
        """
    )
