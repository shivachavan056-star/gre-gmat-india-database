
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="GRE GMAT India Database",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 GRE / GMAT India Applicant Database")
st.write("Manage and explore study-abroad applicant records.")

if "applicants" not in st.session_state:
    st.session_state.applicants = []

st.subheader("Add New Applicant")

with st.form("applicant_form"):
    name = st.text_input("Applicant Name")
    city = st.text_input("City")

    exam = st.selectbox("Exam", ["GRE", "GMAT"])
    status = st.selectbox(
        "Exam Status",
        ["Planning", "Preparing", "Completed"]
    )

    country = st.selectbox(
        "Target Country",
        ["USA", "Canada", "UK", "Germany", "Australia", "Other"]
    )

    degree = st.selectbox("Degree", ["MS", "MBA"])
    intake = st.selectbox(
        "Target Intake",
        ["2027 Spring", "2027 Fall", "2028 Spring", "2028 Fall"]
    )

    consent = st.checkbox(
        "I confirm this applicant has agreed to share this information."
    )

    submitted = st.form_submit_button("Add Applicant")

    if submitted:
        if name.strip() and city.strip() and consent:
            st.session_state.applicants.append({
                "Name": name,
                "City": city,
                "Exam": exam,
                "Exam Status": status,
                "Target Country": country,
                "Degree": degree,
                "Intake": intake
            })
            st.success("Applicant added successfully!")
        else:
            st.error("Enter name, city and confirm consent.")

st.divider()

st.subheader("Applicant Dashboard")

df = pd.DataFrame(st.session_state.applicants)

st.metric("Total Applicants", len(df))

if not df.empty:
    search = st.text_input("Search by name or city")

    filtered = df[
        df.astype(str).apply(
            lambda row: row.str.contains(
                search, case=False
            ).any(),
            axis=1
        )
    ]

    st.dataframe(filtered, use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Applicant Database CSV",
        csv,
        "applicants.csv",
        "text/csv"
    )
else:
    st.info("No applicants added yet. Add your first applicant above.")
