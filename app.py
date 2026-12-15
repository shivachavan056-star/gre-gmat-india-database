import pandas as pd
import streamlit as st
from supabase import Client, create_client

st.set_page_config(
    page_title="GRE GMAT India",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 GRE / GMAT India Database")
st.warning(
    "Only add publicly shared or directly provided information. "
    "Never share student details without explicit permission."
)


@st.cache_resource
def get_supabase_client() -> Client:
  url = st.secrets["SUPABASE_URL"]
  key = st.secrets["SUPABASE_KEY"]
  return create_client(url, key)


try:
  supabase = get_supabase_client()
except Exception:
  st.error("Supabase settings missing. Check Streamlit Secrets.")
  st.stop()

if "auth_session" not in st.session_state:
  st.session_state.auth_session = None

# Restore token if already logged in
if st.session_state.auth_session is not None:
  try:
    supabase.postgrest.auth(st.session_state.auth_session.access_token)
  except Exception:
    st.session_state.auth_session = None

if st.session_state.auth_session is None:
  st.subheader("Login")
  with st.form("login"):
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    submit = st.form_submit_button("Login")

  if submit:
    if not email or not password:
      st.error("Please enter both email and password.")
    else:
      try:
        result = supabase.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
        if result.session:
          st.session_state.auth_session = result.session
          supabase.postgrest.auth(result.session.access_token)
          st.rerun()
        else:
          st.error("Login failed. Please check your credentials.")
      except Exception as e:
        st.error(f"Login error: {e}")
else:
  col1, col2 = st.columns([6, 1])
  with col1:
    user_email = getattr(st.session_state.auth_session.user, "email", "User")
    st.success(f"Signed in as {user_email}")
  with col2:
    if st.button("Logout"):
      supabase.auth.sign_out()
      st.session_state.auth_session = None
      st.rerun()

  # Next: query/insert GRE & GMAT records using `supabase` and `pd.DataFrame(...)`
