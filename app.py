
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="GRE/GMAT India Lead Intelligence",
    page_icon="🎓",
    layout="wide"
)

COLUMNS = [
    "Prospect name",
    "City",
    "Exam",
    "Exam status",
    "Target country",
    "Degree",
    "Target intake",
    "Public profile URL",
    "Public post/source URL",
    "Source date",
    "Contact route",
    "Outreach status",
    "Coaching interest",
    "Permission to share with coaching institute",
    "Notes"
]

st.title("🎓 GRE / GMAT India — Coaching Lead Intelligence")

st.caption(
    "Research tracker for genuine, publicly self-disclosed prospects."
)

st.warning(
    "This app does not contain a ready-made list of applicants. "
    "Add only information the student has made public or directly provided. "
    "Do not scrape private contact details. Share a lead with a coaching "
    "institute only after explicit permission."
)

if "leads" not in st.session_state:
    st.session_state.leads = pd.DataFrame(columns=COLUMNS)

tab_add, tab_manage, tab_guide = st.tabs(
    ["Add prospect", "Manage leads", "Source & privacy guide"]
)

with tab_add:
    st.subheader("Add a publicly identified prospect")

    with st.form("lead_form", clear_on_submit=True):
        name = st.text_input("Name or public display name")
        city = st.text_input("City (if publicly stated)")

        exam = st.selectbox(
            "Exam",
            ["GRE", "GMAT", "Not clear"]
        )

        status = st.selectbox(
            "Exam/application status",
            [
                "Planning",
                "Preparing",
                "Booked",
                "Taken",
                "Applying",
                "Admitted",
                "Not clear"
            ]
        )

        country = st.selectbox(
            "Target country",
            [
                "USA",
                "Canada",
                "UK",
                "Germany",
                "Australia",
                "Other",
                "Not clear"
            ]
        )

        degree = st.selectbox(
            "Degree",
            ["MS", "MBA", "Other", "Not clear"]
        )

        intake = st.text_input(
            "Target intake (if stated)",
            placeholder="e.g. Fall 2027"
        )

        profile_url = st.text_input("Public profile URL")

        source_url = st.text_input(
            "Public post/source URL (required)"
        )

        source_date = st.text_input(
            "Date of public post (if known)",
            placeholder="YYYY-MM-DD"
        )

        contact_route = st.selectbox(
            "Appropriate contact route",
            [
                "Reply publicly on source platform",
                "Platform direct message",
                "Student provided contact channel",
                "No contact route identified"
            ]
        )

        outreach = st.selectbox(
            "Outreach status",
            [
                "Not contacted",
                "Contacted once",
                "Replied",
                "Follow-up requested",
                "Do not contact"
            ]
        )

        interest = st.selectbox(
            "Coaching interest",
            [
                "Unknown",
                "GRE coaching",
                "GMAT coaching",
                "Both",
                "Not interested"
            ]
        )

        permission = st.checkbox(
            "Student explicitly agreed that their details may be "
            "shared with a named coaching institute"
        )

        notes = st.text_area(
            "Notes (facts only; avoid sensitive personal information)"
        )

        submitted = st.form_submit_button("Save prospect")

        if submitted:
            if not name.strip() or not source_url.strip():
                st.error(
                    "Name/display name and a public source URL are required."
                )
            else:
                row = {
                    "Prospect name": name.strip(),
                    "City": city.strip(),
                    "Exam": exam,
                    "Exam status": status,
                    "Target country": country,
                    "Degree": degree,
                    "Target intake": intake.strip(),
                    "Public profile URL": profile_url.strip(),
                    "Public post/source URL": source_url.strip(),
                    "Source date": source_date.strip(),
                    "Contact route": contact_route,
                    "Outreach status": outreach,
                    "Coaching interest": interest,
                    "Permission to share with coaching institute":
                        "Yes" if permission else "No",
                    "Notes": notes.strip()
                }

                st.session_state.leads = pd.concat(
                    [
                        st.session_state.leads,
                        pd.DataFrame([row])
                    ],
                    ignore_index=True
                )

                st.success(
                    "Prospect saved in this app session. "
                    "Download a CSV backup to keep it."
                )

with tab_manage:
    st.subheader("Prospect database")

    df = st.session_state.leads.copy()

    a, b, c = st.columns(3)

    a.metric("Total prospects", len(df))

    b.metric(
        "GRE",
        int((df["Exam"] == "GRE").sum()) if not df.empty else 0
    )

    c.metric(
        "GMAT",
        int((df["Exam"] == "GMAT").sum()) if not df.empty else 0
    )

    if not df.empty:
        f1, f2 = st.columns(2)

        exam_options = sorted(df["Exam"].dropna().unique())

        status_options = sorted(
            df["Outreach status"].dropna().unique()
        )

        exam_filter = f1.multiselect(
            "Filter by exam",
            exam_options,
            default=exam_options
        )

        status_filter = f2.multiselect(
            "Filter by outreach status",
            status_options,
            default=status_options
        )

        view = df[
            df["Exam"].isin(exam_filter)
            & df["Outreach status"].isin(status_filter)
        ]

        st.dataframe(
            view,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download all prospects CSV",
            df.to_csv(index=False).encode("utf-8-sig"),
            "gre_gmat_prospects_backup.csv",
            "text/csv"
        )

        consented = df[
            df["Permission to share with coaching institute"] == "Yes"
        ]

        st.download_button(
            "Download consented coaching leads only",
            consented.to_csv(index=False).encode("utf-8-sig"),
            "consented_coaching_leads.csv",
            "text/csv",
            disabled=consented.empty
        )

        st.caption(
            "Share only the consented export, and only if the student's "
            "agreement covers that specific coaching institute and purpose."
        )

    else:
        st.info(
            "No prospect records yet. This prototype does not include "
            "pre-existing applicants."
        )

with tab_guide:
    st.subheader("Where genuine prospect records can come from")

    st.markdown("""
- Public student posts where the person voluntarily discusses GRE/GMAT plans or applications.
- Public professional/community profiles, contacted only through the platform's permitted features.
- Candidate services or partnerships where the provider explicitly authorizes access.
- Students who directly request contact.

Do not scrape private groups, bypass logins, harvest hidden email/phone numbers, or buy leaked lists.

Before sharing a prospect with a coaching institute, tell the student which institute will receive the details, what will be shared, and why. Obtain clear affirmative permission, record when/how they agreed, and honour withdrawal and do-not-contact requests.

A public post is evidence of interest at that time, not proof that the person is currently applying. Reconfirm interest before referring them.

Starting communities: [r/GRE](https://www.reddit.com/r/GRE/) ·
[r/GMAT](https://www.reddit.com/r/GMAT/) ·
[LinkedIn](https://www.linkedin.com/)
""")

    st.caption(
        "The 1,000-record target is a collection goal, not a claim "
        "that 1,000 verified applicants are already available."
    )

st.divider()

st.caption(
    "Prototype limitation: records are held in Streamlit session memory. "
    "Download CSV backups regularly. Add secure persistent storage "
    "before using this for ongoing business operations."
)
