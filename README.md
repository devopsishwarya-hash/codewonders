# CodeWonders – Campus Service Request & Helpdesk Management System

> **Passion. Perfection. Prosperity.**  
> An industry-oriented, beginner-friendly Python web application and educational reference built for **CodeWonders Tech LLP** (*Industry Immersion & Career Launch Programme*).

---

## 1. Project Overview

The **Campus Service Request & Helpdesk Management System** is a browser-based Python application that helps a college or educational institution track and resolve campus issues such as:

- **IT Support** (campus Wi-Fi, software access, email)
- **Computer / Laboratory** (lab PCs, monitors, peripherals)
- **Electrical** (lights, fans, power sockets, UPS)
- **Maintenance** (plumbing, doors, furniture, AC repairs)
- **Housekeeping** (cleaning, sanitization, waste management)
- **Classroom Equipment** (projectors, smart boards, microphones)
- **Other** campus facility requests

It works in **two seamless database modes** without changing any business logic or UI code:
1. **Local Development Mode (`DB_BACKEND=sqlite`)**: Uses Python's built-in SQLite database file (`data/campus_helpdesk.db`) so students and trainers can run everything immediately on Windows with zero cloud setup.
2. **Cloud Production Mode (`DB_BACKEND=tidb`)**: Connects securely over TLS/SSL to **TiDB Cloud** (MySQL-compatible serverless database) for persistent cloud hosting on **Render**.

---

## 2. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming Language | Python `3.14` (compatible with `3.10+`) | Core language across UI, logic, DB, and DSA |
| Frontend / Web UI | Flet `1.1.4` (`flet[web]`) | Server-side Python UI rendered in browser via FastAPI & Uvicorn |
| Local Database | SQLite (built into Python) | Zero-config local relational persistence |
| Cloud Database | TiDB Cloud (MySQL-compatible) | Persistent cloud relational database |
| MySQL Connector | PyMySQL `1.2.4` (`PyMySQL[rsa]`) | Pure-Python MySQL driver with TLS/SSL & `cryptography` support |
| Environment Config | `python-dotenv` `1.2.4` | Loads `.env` configuration cleanly |
| Automated Testing | `pytest` `9.2.0` | Unit, integration, and UI smoke tests |
| Source Control | Git & GitHub | Version control and team collaboration |
| Cloud Hosting | Render (Web Service) | Public browser URL hosting via Uvicorn ASGI |

---

## 3. Core Features

- **Live Database-Backed Dashboard**: Total, Open, In Progress, Resolved, and High/Critical KPI cards; Status, Priority, and Category progress breakdowns; Recent Requests table; one-click **Load Sample Demo Tickets** button when empty; and an **Educational DSA Live Corner** showing a live FIFO dispatch queue and LIFO session action stack.
- **Create Service Request**: Form with auto-generated Request ID (`REQ-0001`), automatic UTC timestamp, mandatory field validation, and clear error banners.
- **Search, Filter & Sort**: Search by ID (`3` or `REQ-0003`), title, requester, or description; filter by Category, Status, Priority; sort by Newest, Oldest, Highest Priority, or Request ID.
- **View Details & Edit**: Inspect full ticket descriptions in a modal or edit title, description, category, priority, status, requester, and contact info.
- **Safe Deletion**: Confirmation dialog (`Confirm Deletion`) prevents accidental deletes.
- **Developer Credit Welcome Popup & About Page**: Shown once per browser session with placeholder team illustration (`assets/images/developer_placeholder.jpg`) and graceful fallback if the image is absent.

---

## 4. Folder Structure

```text
CampusHelpdesk/
├── app.py                        # Main entry point (local runner + ASGI export for Render)
├── requirements.txt              # Python package dependencies
├── render.yaml                   # Render Web Service deployment blueprint
├── .env.example                  # Template environment variables (safe to commit)
├── .gitignore                    # Prevents committing .venv, .env, *.db, and cache files
├── README.md                     # Project overview and quick start
│
├── config/
│   └── settings.py               # Loads .env settings and shared domain constants
│
├── database/
│   ├── connection.py             # Factory selecting SQLite or TiDB repository
│   ├── repository_interface.py   # Abstract RequestRepository contract (ABC)
│   ├── sqlite_repository.py      # Local SQLite CRUD & parameterized SQL queries
│   ├── tidb_repository.py        # Cloud TiDB/MySQL CRUD with TLS/SSL
│   ├── schema_sqlite.sql         # SQLite table definitions + category seed
│   └── schema_tidb.sql           # TiDB/MySQL table definitions + category seed
│
├── models/
│   └── service_request.py        # ServiceRequest dataclass + formatted_id helper
│
├── services/
│   ├── request_service.py        # Validation, CRUD workflows, sorting, FIFO queue, LIFO stack
│   └── dashboard_service.py      # Dictionary-based dashboard summary calculations
│
├── ui/
│   ├── components.py             # CodeWonders colors, badges, cards, SnackBars
│   ├── navigation.py             # Sidebar NavigationRail + header bar shell
│   ├── dashboard.py              # Dashboard screen
│   ├── request_form.py           # Shared Create / Edit Request form
│   ├── request_list.py           # Searchable table, details modal, delete confirmation
│   ├── welcome_dialog.py         # One-time-per-session Developer Credit popup
│   └── about_view.py             # Permanent About & System Status page
│
├── learning_examples/
│   └── dsa/                      # 11 standalone runnable DSA lessons
│
├── tests/                        # Automated pytest unit, integration, and UI smoke tests
├── assets/images/                # Placeholder developer team illustration
└── docs/                         # Handover, Student, Database, Installation, Deployment & Day-wise guides
```

---

## 5. Quick Start (Local Windows Setup)

For full step-by-step beginner instructions, see [docs/installation_guide.md](docs/installation_guide.md).

```powershell
# 1. Open the project folder
cd C:\CodeWonders\CampusHelpdesk

# 2. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 3. (Optional) Copy .env.example to .env if you want custom settings
copy .env.example .env

# 4. Run the application locally in your browser
python app.py
```

Or launch using the production-style ASGI server locally:

```powershell
uvicorn app:app --host 127.0.0.1 --port 8000
```

Then open **http://127.0.0.1:8000** in your browser.

---

## 6. Running Automated Tests & DSA Examples

```powershell
# Run the automated test suite
pytest -v

# Run any standalone educational DSA example
python learning_examples/dsa/linear_search.py
python learning_examples/dsa/sorting.py
python learning_examples/dsa/graph_intro.py
```

---

## 7. Documentation & Handover Guides

- [Architecture Guide](docs/architecture.md)
- [Database & SQL Guide](docs/database_guide.md)
- [Windows Installation Guide](docs/installation_guide.md)
- [GitHub, TiDB Cloud & Render Deployment Guide](docs/deployment_guide.md)
- [Trainer Handover Guide](docs/trainer_handover_guide.md)
- [Student Developer Learning Guide](docs/student_developer_guide.md)
- [16-Day + 3 Reserve Days Curriculum Mapping](docs/day_wise_mapping_guide.md)

---

## 8. Known Limitations (Initial Mandatory Version)

- **Single-user mode**: User login/authentication is intentionally omitted in Phase 1 (planned in the 3 Reserve Days enhancement guide).
- **Local SQLite vs Cloud TiDB**: Local SQLite saves data only on the local machine; cloud deployments on Render must set `DB_BACKEND=tidb` with TiDB Cloud credentials so data survives Render restarts.
- **Render Free Plan Sleep**: Free Render Web Services sleep after ~15 minutes of inactivity and take ~30–60 seconds to wake up on the next browser visit.
- **Placeholder Credits**: Replace the placeholder team photo (`assets/images/developer_placeholder.jpg`) and `[Developer Name / Student Development Team]` text once student teams are finalized.

---

## 9. Developer Credits

**Made with ❤️ by [Developer Name / Student Development Team]**  
*Designed and developed as part of the Industry Immersion & Career Launch Programme.*  
*Built with Python, Flet and TiDB. Guided by CodeWonders Tech LLP.*  
**Tagline:** *Passion. Perfection. Prosperity.*

