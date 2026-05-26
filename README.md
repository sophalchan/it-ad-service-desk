# IT Service Desk — Active Directory + Ticketing Lab

A small **IT operations** lab that connects **Active Directory identity** to an internal **service desk ticketing** system. Built for learning and portfolio demos: run fully local with mock AD JSON, or switch to **LDAP** against a real domain controller.

## What it does

- **Validate requesters** against AD (account must exist and be enabled)
- **Create and track tickets** (Open → In Progress → Resolved → Closed)
- **Assign tickets** to IT staff from an AD security group (`IT-Engineering`)
- **Browse AD users** (mock or LDAP)
- **CLI tools** for seeding sample tickets and AD summary reports

## Quick start

```bash
git clone https://github.com/sophalchan/it-ad-service-desk.git
cd it-ad-service-desk
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python scripts/seed_tickets.py
python app.py
```

Open **http://127.0.0.1:5001** in your browser.

## Project structure

| Path | Purpose |
|------|---------|
| `app.py` | Flask web UI (dashboard, tickets, AD directory) |
| `src/ad_connector.py` | Mock AD or LDAP user lookup |
| `src/ticket_service.py` | Ticket CRUD + AD enrichment |
| `src/database.py` | SQLite schema |
| `data/mock_active_directory.json` | Sample users for local demos |
| `scripts/seed_tickets.py` | Create example tickets |
| `scripts/ad_report.py` | Group membership / disabled account report |

## Optional: real Active Directory (LDAP)

Set in `.env`:

```
AD_MODE=ldap
LDAP_SERVER=ldap://your-dc.company.local
LDAP_BASE_DN=DC=company,DC=local
LDAP_BIND_USER=CN=svc-readonly,OU=Service Accounts,DC=company,DC=local
LDAP_BIND_PASSWORD=your-password
```

Use a **read-only service account** with least privilege. Never commit credentials.

## License

MIT — educational use.
