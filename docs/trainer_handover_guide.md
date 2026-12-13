# Trainer Handover Guide

**Project:** CodeWonders Campus Service Request & Helpdesk Management System  
**Location:** `C:\CodeWonders\CampusHelpdesk`  
**Prepared for:** CodeWonders Tech LLP Training Team (16-Day + 3 Reserve Days Programme)

---

## 1. Architecture Summary

The application uses a strict **Three-Layer Architecture**:

1. **Presentation Layer (`ui/`)**: Server-side Flet (`1.1.4`) interface rendered in the browser. Zero business logic or raw SQL lives in `ui/`.
2. **Business Logic Layer (`services/` & `models/`)**: `ServiceRequest` dataclass model, field validation (`ValidationError`), sorting (`sorted()`), FIFO queue (`collections.deque`), LIFO session action stack, and live dashboard dictionary aggregations.
3. **Data Access Layer (`database/`)**: `RequestRepository` abstract base class (`repository_interface.py`) implemented identically for:
   - **Local Development**: `SQLiteRepository` (`data/campus_helpdesk.db`)
   - **Cloud Production**: `TiDBRepository` (TiDB Cloud via `PyMySQL` + TLS/SSL)

## 2. Purpose of Every Module & How They Communicate

| File | Responsibility | Communicates With |
|---|---|---|
| `app.py` | Entry point (`python app.py` locally, `uvicorn app:app` on Render) | `config/`, `database/connection.py`, `services/`, `ui/` |
| `config/settings.py` | Loads `.env` & OS env vars; defines `VALID_CATEGORIES`, `VALID_PRIORITIES`, `VALID_STATUSES` | Imported across all layers |
| `models/service_request.py` | `ServiceRequest` dataclass (`formatted_id`, `from_row()`, `to_dict()`) | Used by `database/`, `services/`, `ui/` |
| `database/repository_interface.py` | Abstract `RequestRepository` + `RequestRepositoryError` | Implemented by SQLite & TiDB repositories |
| `database/sqlite_repository.py` | Local SQLite CRUD, `INNER JOIN`, parameterized `?` queries | Reads `schema_sqlite.sql` |
| `database/tidb_repository.py` | Cloud TiDB/MySQL CRUD, `certifi` TLS/SSL, parameterized `%s` queries | Uses `PyMySQL` + `cryptography` |
| `database/connection.py` | Factory `get_repository()` choosing SQLite vs TiDB | Called by `app.py` |
| `services/request_service.py` | Validation, CRUD workflows, sorting, FIFO dispatch queue, LIFO stack | Calls `RequestRepository` |
| `services/dashboard_service.py` | Computes live KPI counts & status/priority/category breakdowns | Calls `RequestRepository` |
| `ui/components.py` | CodeWonders Violet/Orange palette, KPI cards, badges, progress bars, SnackBar | Used by all `ui/` views |
| `ui/navigation.py` | `HelpdeskAppShell` (`NavigationRail`, top bar, DB badge, tab switching) | Renders `dashboard`, `request_list`, `request_form`, `about_view` |
| `ui/dashboard.py` | KPI cards, breakdowns, recent tickets, 1-click demo loader, DSA live corner | Calls `DashboardService`, `RequestService` |
| `ui/request_form.py` | Unified Create/Edit form with inline validation banners | Calls `RequestService` |
| `ui/request_list.py` | Search/filter/sort bar, `DataTable`, Details modal, Delete confirmation modal | Calls `RequestService` |
| `ui/welcome_dialog.py` | One-time-per-session Credit popup with placeholder image & fallback | Uses `assets/images/developer_placeholder.jpg` |
| `ui/about_view.py` | Permanent Credits & masked System Status page | Reads `settings.get_safe_summary()` |

## 3. Running & Demonstrating to Students

```powershell
cd C:\CodeWonders\CampusHelpdesk
.\.venv\Scripts\Activate.ps1
python app.py
```

- When the dashboard opens with 0 tickets, click **Load Sample Demo Tickets** to populate 6 realistic campus tickets immediately into SQLite for demonstration.
- To update the developer team photo later, replace `assets/images/developer_placeholder.jpg` and update the credit text in `ui/welcome_dialog.py` and `ui/about_view.py`.

## 4. Verified Test Results & Known Issues

### Passed Automated Checks (Executed Locally)
- **Pytest Suite (`pytest -v`)**: **11 / 11 passed** (`tests/test_helpdesk.py`, `tests/test_dsa_examples.py`, `tests/test_ui_smoke.py`). Covers empty title, invalid priority/status/category, full CRUD, search by ID/`REQ-xxxx`/title, filtering/sorting, persistence across repository restarts, missing/invalid TiDB credential security (no secret leakage), all 11 DSA modules, and Flet UI view builders.
- **Standalone DSA Scripts (`learning_examples/dsa/*.py`)**: **11 / 11 executed and passed**.
- **ASGI Web Server HTTP Check (`uvicorn app:app --host 127.0.0.1 --port 8000`)**: `GET /` returned `200 OK` (`text/html`), `GET /images/developer_placeholder.jpg` returned `200 OK` (`image/jpeg`).

### Not Yet Tested / Known Limitations
- **Interactive Chrome Browser Clicking**: Automated Chrome DevTools browser clicking was not executed in this environment because Chrome remote debugging (`DevToolsActivePort`) was not enabled; UI interactions should be spot-checked manually in Chrome/Edge at `http://127.0.0.1:8000`.
- **Live TiDB Cloud & Render Deployment**: Deferred until the trainer creates the TiDB Cloud Serverless cluster, GitHub repository, and Render Web Service (follow `docs/deployment_guide.md`).
- **Session Welcome Popup Scope**: Flet's `page.session.store` is scoped to a single browser WebSocket session, so opening a new tab or pressing `F5` starts a fresh Flet session and shows the welcome popup again (switching between tabs inside the app does *not* re-open it).
- **Single-User Design**: Login is intentionally omitted until the 3 Reserve Days (`docs/deployment_guide.md`, Step 5).

