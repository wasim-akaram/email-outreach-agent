
import base64
from email_sender import authenticate_gmail
from database import connect_db


def get_email_body(payload):
    """Extract readable text from an email."""

    if "parts" in payload:
        for part in payload["parts"]:
            if part.get("mimeType") == "text/plain":
                data = part["body"].get("data", "")

                if data:
                    return base64.urlsafe_b64decode(
                        data
                    ).decode("utf-8", errors="ignore")

    if payload.get("mimeType") == "text/plain":
        data = payload["body"].get("data", "")

        if data:
            return base64.urlsafe_b64decode(
                data
            ).decode("utf-8", errors="ignore")

    return ""


def check_replies():
    """Find replies in Gmail and update company statuses."""

    service = authenticate_gmail()

    results = service.users().messages().list(
        userId="me",
        q="in:inbox"
    ).execute()

    messages = results.get("messages", [])

    conn = connect_db()
    cursor = conn.cursor()

    for message in messages:

        msg = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        headers = msg["payload"].get("headers", [])

        sender = ""
        subject = ""

        for header in headers:

            if header["name"].lower() == "from":
                sender = header["value"]

            if header["name"].lower() == "subject":
                subject = header["value"]

        sender_email = sender.split("<")[-1].replace(">", "").strip()

        cursor.execute(
            "SELECT company_name FROM companies WHERE email = ?",
            (sender_email,)
        )

        company = cursor.fetchone()

        if company:

            cursor.execute("""
                UPDATE companies
                SET status = 'Replied',
                    response_received = 1
                WHERE email = ?
            """, (sender_email,))

            print(f"Reply received from {company[0]}")
            print(f"Subject: {subject}")

    conn.commit()
    conn.close()


if __name__ == "__main__":
    check_replies()
