# Camera Outreach Agent

A Python application for generating, reviewing, sending, and tracking emails. It uses Groq for draft generation, Gmail for sending and reply monitoring, SQLite for outreach history, and Streamlit for the review dashboard.

## Features

- Generate sincere, outreach email drafts with Groq.
- Review and edit drafts before sending.
- Send approved emails through the Gmail API.
- Track company, draft, send, failure, and reply status in SQLite.
- Filter and search outreach records in a Streamlit dashboard.
- Run bulk outreach from a CSV file.
- Skip placeholder and already-contacted email addresses.
- Check the Gmail inbox for replies and update matching companies.

## Technology

- Python
- Streamlit and pandas
- Groq API
- Gmail API and Google OAuth
- SQLite

## Project Structure

| Path | Purpose |
| --- | --- |
| `dashboard.py` | Streamlit web dashboard |
| `agent.py` | Groq email generation and optional bulk processing |
| `database.py` | SQLite schema and outreach data helpers |
| `email_sender.py` | Gmail OAuth and sending |
| `email_tracker.py` | Gmail inbox reply monitoring |
| `data/companies.csv` | Company names and recipient addresses |
| `outreach.db` | Local SQLite outreach database |
| `clear_draft.py` | Utility to remove saved drafts |
| `test_*.py` | Small manual test scripts |

## Prerequisites

- Python 3.10 or newer
- A Groq API key
- A Google account with Gmail API access
- A Google OAuth desktop client credential

## Installation

1. Clone the repository and enter the project directory:

   ```powershell
   git clone https://github.com/wasim-akaram/email-outreach-agent.git
   cd email-outreach-agent
   ```

2. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install the required packages:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install streamlit pandas groq python-dotenv google-api-python-client google-auth-oauthlib google-auth-httplib2
   ```

## Configuration

Create a `.env` file in the project root:

```text
GROQ_API_KEY=your_groq_api_key
```

Create a Gmail OAuth desktop application in Google Cloud Console, enable the Gmail API, and download the OAuth client JSON as `credentials.json` in the project root.

The first Gmail operation opens a browser authorization flow. After approval, the application creates `token.json`, which stores the authorized Gmail session.

> [!IMPORTANT]
> Keep `.env`, `credentials.json`, and `token.json` private. They contain credentials or authorization data and must not be committed. If credentials have already been shared or committed, revoke and replace them before continuing.

## Company Data

Add recipients to `data/companies.csv` using this format:

```csv
company_name,email
Example Camera Company,contact@example.com
```

Replace placeholder or unverified addresses with real recipient addresses. The applications block common placeholder addresses containing `example.com`, `example@`, or `test@`.

## Running the Dashboard

Start the Streamlit interface:

```powershell
streamlit run dashboard.py
```

The dashboard provides:

- Company and outreach totals
- Status and text filters
- Groq draft generation
- Draft editing and saving
- Explicit approval before sending
- Sent, failed, pending, and replied status tracking

## Bulk Outreach

Run the bulk processor to read `data/companies.csv` and generate, save, and send emails:

```powershell
python agent.py
```

The processor skips companies that are:

- Missing a name or email
- Using an example/placeholder address
- Already marked `Sent` or `Replied`

It waits briefly between sends and retries to reduce rapid outbound activity. Sending real outreach still requires the user to comply with applicable email, privacy, anti-spam, and consent requirements.

## Reply Tracking

Check the inbox and update matching companies from replies:

```powershell
python email_tracker.py
```

A message is marked as a reply only when its sender email matches an address stored in the `companies` table.

## Database

The SQLite database is `outreach.db`. Its `companies` table stores:

- Company name and email
- Subject and email body
- Current status
- Send and reply dates
- Follow-up tracking fields
- Response tracking fields

The database is created automatically when the application initializes it.

To clear saved drafts while preserving companies and tracking history:

```powershell
python clear_draft.py
```

## Manual Tests

These scripts make live API calls or change local records, so run them only after configuration:

```powershell
python test_database.py
python test_groq.py
python test_email.py
```

Replace the recipient address in `test_email.py` before using it.

## Notes

Leave a star if you liked it. 

Suggest me any changes if required.