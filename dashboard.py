
import streamlit as st
import pandas as pd

from database import (
    initialize_db,
    get_all_companies,
    save_email,
    update_status
)

from email_sender import send_email
from agent import generate_email

st.set_page_config(
    page_title="Camera Outreach Agent",
    page_icon="📸",
    layout="wide"
)

st.title("📸 Camera Outreach Agent")
st.caption("Review, generate, approve, and track your camera outreach emails.")

initialize_db()
records = get_all_companies()


def is_placeholder(email):
    email = email.lower().strip()
    return (
        "example.com" in email
        or "example@" in email
        or "test@" in email
    )


# Hide placeholder contacts from the dashboard
valid_records = [
    r for r in records
    if r[2] and not is_placeholder(r[2])
]

total = len(valid_records)
drafts = sum(r[5] == "Draft" for r in valid_records)
sent = sum(r[5] == "Sent" for r in valid_records)
replied = sum(r[5] == "Replied" for r in valid_records)
failed = sum(r[5] == "Failed" for r in valid_records)
missing = sum(not r[3] or not r[4] for r in valid_records)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Companies", total)
c2.metric("Drafts", drafts)
c3.metric("Sent", sent)
c4.metric("Replied", replied)
c5.metric("Needs Draft", missing)

st.divider()

st.subheader("Company Outreach Status")

search = st.text_input("Search company")

status_filter = st.selectbox(
    "Filter by status",
    ["All", "Pending", "Draft", "Failed", "Sent", "Replied"]
)

filtered_records = []

for r in valid_records:

    if search.lower() not in r[1].lower():
        continue

    if status_filter != "All" and r[5] != status_filter:
        continue

    filtered_records.append(r)

df = pd.DataFrame([
    {
        "Company": r[1],
        "Email": r[2],
        "Status": r[5],
        "Draft Available": "Yes" if r[3] and r[4] else "No"
    }
    for r in filtered_records
])

st.dataframe(df, use_container_width=True)

st.divider()

st.subheader("Email Review and Approval")

if not filtered_records:
    st.info("No companies match the current filters.")
    st.stop()

company_names = [r[1] for r in filtered_records]

selected_company = st.selectbox(
    "Select a company",
    company_names
)

record = next(
    r for r in filtered_records
    if r[1] == selected_company
)

company_email = record[2]
subject = record[3] or ""
body = record[4] or ""
status = record[5]

st.write(f"**Company:** {selected_company}")
st.write(f"**Recipient:** {company_email}")
st.write(f"**Status:** {status}")

if not subject or not body:

    st.warning("This company does not have a complete email draft.")

    if st.button("✨ Generate Draft"):

        with st.spinner(f"Generating email for {selected_company}..."):

            try:
                generated = generate_email(selected_company)

                new_subject = generated["subject"]
                new_body = generated["body"]

                save_email(company_email, new_subject, new_body)
                update_status(company_email, "Draft")

                st.success("Draft generated and saved!")
                st.rerun()

            except Exception as error:
                st.error(f"Draft generation failed: {error}")

else:

    edited_subject = st.text_input(
        "Email Subject",
        value=subject,
        key=f"subject_{company_email}"
    )

    edited_body = st.text_area(
        "Email Body",
        value=body,
        height=300,
        key=f"body_{company_email}"
    )

    if st.button("💾 Save Draft"):

        save_email(
            company_email,
            edited_subject,
            edited_body
        )

        update_status(company_email, "Draft")

        st.success("Draft saved!")
        st.rerun()

    if status in ["Sent", "Replied"]:
        st.info("This company has already been contacted.")

    else:

        approved = st.checkbox(
            "I reviewed this email and approve sending it.",
            key=f"approve_{company_email}"
        )

        if st.button(
            "📨 Send Approved Email",
            disabled=not approved
        ):

            if is_placeholder(company_email):
                st.error("Placeholder email detected. Sending blocked.")

            elif not edited_subject.strip() or not edited_body.strip():
                st.error("Subject and body cannot be empty.")

            else:

                try:

                    send_email(
                        company_email,
                        edited_subject,
                        edited_body
                    )

                    update_status(company_email, "Sent")

                    st.success(f"Email sent to {selected_company}!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Email sending failed: {error}")
