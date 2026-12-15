 
import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="GRE GMAT India", page_icon="🎓", layout="wide")
st.title("🎓 GRE / GMAT India Database")

st.warning("Only add publicly shared or directly provided information. Never share student details without explicit permission.")

try:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    supabase = create_client(url, key)
except Exception:
    st.error("Supabase settings missing. Check Streamlit Secrets.")
    st.stop()

if "client" not in st.session_state:
    st.session_state.client = None

if st.session_state.client is None:
    st.subheader("Login")
    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

    if submit:
        try:
            result = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            supabase.postgrest.auth(result.session.access_token)
            st.session_state.client = supabase
            st.rerun()
        except Exception:
            st.error("Login failed. Check email and password.")
    st.stop()

db = st.session_state.client

if st.sidebar.button("Logout"):
    db.auth.sign_out()
    st.session_state.client = None
    st.rerun()

tabs = st.tabs(["Add prospect", "Manage leads"])

with tabs[0]:
    with st.form("add"):
        name = st.text_input("Student name")
        city = st.text_input("City")
        exam = st.selectbox("Exam", ["GRE", "GMAT", "Not clear"])
        status = st.selectbox("Exam status", ["Planning", "Preparing", "Booked", "Taken", "Applying", "Admitted"])
        country = st.selectbox("Target country", ["USA", "Canada", "UK", "Germany", "Australia", "Other"])
        degree = st.selectbox("Degree", ["MS", "MBA", "Other"])
        intake = st.text_input("Target intake")
        profile = st.text_input("Public profile URL")
        source = st.text_input("Public source post URL")
        contact = st.selectbox("Contact route", ["Public reply", "Platform DM", "Student provided contact", "None"])
        outreach = st.selectbox("Outreach status", ["Not contacted", "Contacted", "Replied", "Follow-up requested", "Do not contact"])
        interest = st.selectbox("Coaching interest", ["Unknown", "GRE coaching", "GMAT coaching", "Both", "Not interested"])
        permission = st.checkbox("Student explicitly agreed to share details with a named institute")
        notes = st.text_area("Notes")
        save = st.form_submit_button("Save prospect")

    if save:
        if not name.strip() or not source.strip():
            st.error("Name and public source URL are required.")
        else:
            record = {
                "name": name.strip(),
                "city": city.strip() or None,
                "exam": exam,
                "exam_status": status,
                "target_country": country,
                "degree": degree,
                "target_intake": intake.strip() or None,
                "public_profile_url": profile.strip() or None,
                "source_post_url": source.strip(),
                "contact_route": contact,
                "outreach_status": outreach,
                "coaching_interest": interest,
                "permission_to_share": permission,
                "notes": notes.strip() or None
            }
            try:
                db.table("prospects").insert(record).execute()
                st.success("Prospect saved permanently!")
            except Exception:
                st.error("Save failed. Check database permissions.")

with tabs[1]:
    try:
        result = db.table("prospects").select("*").order("created_at", desc=True).execute()
        df = pd.DataFrame(result.data)
        st.metric("Total prospects", len(df))
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8-sig"), "gre_gmat_leads.csv", "text/csv")
        else:
            st.info("No prospects added yet.")
    except Exception:
        st.error("Could not load database. Check login and permissions.")
