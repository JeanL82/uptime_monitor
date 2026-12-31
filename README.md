# Uptime Monitor

A REST API that checks whether websites are up or down. It reports the status code and response time of each check, lets you save the sites you want to monitor, and stores the full history of every check (including failures).

**Status:** in development. See the [roadmap](#roadmap) for what is done and what is next.

## Tech stack

- **Python**
- **FastAPI** – web framework and automatic API docs
- **httpx** – HTTP requests to the monitored sites
- **SQLAlchemy** – ORM
- **SQLite** – database (PostgreSQL planned for deployment)

## Features

- Check any URL and get its status (`up` or `down`), status code and response time in milliseconds
- Handles timeouts and connection errors (DNS failures, unreachable hosts) without crashing
- Follows redirects, so a site that redirects counts as up
- Save, list and delete monitored sites (duplicate URLs are rejected)
- Store every check in a history table and retrieve it, newest first
- Automatically check saved sites every minute, with up to 10 checks in progress at once

## Getting started

### Requirements

- Python 3.10 or newer

### Installation

```bash
git clone https://github.com/JeanL82/uptime_monitor.git
cd uptime_monitor
python -m venv venv

# Windows (PowerShell)
venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Run

```bash
python -m uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive documentation is available at `http://127.0.0.1:8000/docs`.

The SQLite database (`monitor.db`) is created automatically on first run.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health message |
| GET | `/check?url=...` | Check a URL once, without saving it |
| POST | `/sites?url=...` | Save a site to monitor (409 if it already exists) |
| GET | `/sites` | List saved sites |
| DELETE | `/sites/{site_id}` | Delete a site (404 if it does not exist) |
| POST | `/sites/{site_id}/check` | Check a saved site and store the result |
| GET | `/sites/{site_id}/checks` | Get the check history of a site, newest first |
| GET | `/sites/{site_id}/stats` | Get check totals, uptime percentage and average response time |

### Example

```bash
curl "http://127.0.0.1:8000/check?url=https://google.com"
```

```json
{
  "url": "https://google.com",
  "status": "up",
  "status_code": 200,
  "response_time_ms": 142
}
```

When a site cannot be reached:

```json
{
  "url": "https://this-site-does-not-exist-12345.com",
  "status": "down",
  "error": "[Errno 11001] getaddrinfo failed"
}
```

A site counts as `up` when its final status code is below 400.

## Data model

- **sites**: `id`, `url` (unique)
- **checks**: `id`, `site_id` (foreign key to `sites`), `status`, `status_code`, `response_time_ms`, `checked_at`

## Project structure

```
uptime_monitor/
├── main.py            # FastAPI app and endpoints
├── database.py        # SQLAlchemy engine and models
├── monitoring.py      # Concurrent checks for saved sites
├── scheduler.py       # Periodic check scheduling
├── requirements.txt
└── README.md
```

## Roadmap

- [x] Check a URL (status, status code, response time)
- [x] Error handling for timeouts and connection failures
- [x] Save, list and delete monitored sites
- [x] Check history stored in the database
- [x] Uptime percentage and average response time per site
- [x] Automatic checks on a schedule
- [ ] Simple web dashboard
- [ ] User accounts and authentication
- [ ] Automated tests
- [ ] Deployment with PostgreSQL

## Author

Jean L. Padilla Rivera – [GitHub](https://github.com/JeanL82) · [LinkedIn](https://www.linkedin.com/in/jean-l-padilla-rivera-8b0554338/)