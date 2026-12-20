
import os
import csv
import json
import time

from groq import Groq
from dotenv import load_dotenv

from database import (
    initialize_db,
    add_company,
    save_email,
    update_status,
    get_all_companies
)

from email_sender import send_email

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

CSV_FILE = "data/companies.csv"


def generate_email(company_name):

    prompt = f"""
    Write a warm, heartfelt, personal email to the camera company
    named "{company_name}".

    ABOUT ME:
    My name is Wasim Akaram.
    I am an aspiring photography enthusiast.
    I dream of pursuing photography and capturing beautiful moments.
    Unfortunately, I currently cannot afford a good camera.

    EMAIL STYLE:
    - Start with a warm greeting to the company.
    - Genuinely praise the company's cameras.
    - Express admiration for beautiful photographs people
      capture using their cameras.
    - Mention how image quality and photography inspire me.
    - Make the email sound like a genuine admirer, not a business
      proposal, sponsorship pitch, or AI-generated template.
    - Explain my dream of starting photography but my financial
      inability to purchase a camera right now.
    - Humbly and politely ask if the company might consider
      gifting me a camera to help me begin my journey.
    - Make the request emotional but respectful, never demanding.
    - Express gratitude even if they cannot help.
    - Keep it natural, personal, and moderately concise.
    - Do not invent my achievements, followers, experience,
      or claim that I have personally used their camera.
    - Do not invent camera specifications or fake experiences.

    Sign off with:

    Warm regards,
    Wasim Akaram

    Make the email feel sincere, as if a passionate person
    is writing directly to a brand they genuinely admire.

    Return ONLY valid JSON in this exact format:
    {{
        "subject": "A warm and engaging email subject",
        "body": "Complete email with greeting and sign-off"
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a thoughtful, sincere personal email writer. "
                    "Write natural human-sounding emails. Return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.8
    )

    content = response.choices[0].message.content.strip()

    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    return json.loads(content)


def process_companies():

    initialize_db()

    existing_records = get_all_companies()

    existing_status = {
        record[2]: record[5]
        for record in existing_records
    }

    sent_count = 0
    failed_count = 0
    skipped_count = 0

    with open(CSV_FILE, "r", encoding="utf-8-sig") as file:

        companies = csv.DictReader(file)

        for company in companies:

            name = company["company_name"].strip()
            email = company["email"].strip()

            if not name or not email:
                print("Skipping invalid company record")
                skipped_count += 1
                continue

            if (
                "example.com" in email.lower()
                or "example@" in email.lower()
            ):
                print(f"Skipping placeholder email: {email}")
                skipped_count += 1
                continue

            if existing_status.get(email) in ["Sent", "Replied"]:
                print(f"Already contacted {name}. Skipping.")
                skipped_count += 1
                continue

            print(f"\nProcessing: {name} ({email})")

            add_company(name, email)

            try:

                # Generate personalized email
                generated = generate_email(name)

                subject = generated["subject"]
                body = generated["body"]

                # Save email to database before sending
                save_email(email, subject, body)

                print(f"Subject: {subject}")
                print(body)

                # Send actual email through Gmail
                print(f"\nSending email to {name}...")

                send_email(email, subject, body)

                # Update database only after successful send
                update_status(email, "Sent")
                existing_status[email] = "Sent"

                sent_count += 1

                print(f"[EMAIL SENT] Successfully sent to {name}")

                # Wait between emails
                time.sleep(5)

            except Exception as error:

                failed_count += 1

                update_status(email, "Failed")

                print(f"[FAILED] {name} ({email}): {error}")

                # Continue with the next company
                time.sleep(2)

    print("\n" + "=" * 40)
    print("BULK EMAIL PROCESS COMPLETED")
    print("=" * 40)
    print(f"Successfully sent: {sent_count}")
    print(f"Failed: {failed_count}")
    print(f"Skipped: {skipped_count}")
    print("=" * 40)


if __name__ == "__main__":
    process_companies()
