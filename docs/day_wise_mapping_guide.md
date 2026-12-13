# 16-Day Training Curriculum Mapping (+ 3 Reserve Days)

**Schedule:** 16 Days × 6 Hours/Day (plus 3 Optional Reserve Days)  
**Target:** Beginner-level students working individually or in pairs on `C:\CodeWonders\CampusHelpdesk`.  
**Reference:** SRS Section 12.4 (Day-Wise Learning Mapping) & Section 12.5 (Optional Login Enhancement Guide).

---

## Legend: Development Mode

- **[BUILD FROM SCRATCH]**: Students write this code progressively during lab sessions.
- **[STUDY EXAMPLE]**: Students run, trace, and modify existing educational examples.
- **[INFRASTRUCTURE READY]**: Pre-configured scaffolding/cloud config explained by the trainer.

---

## Quick Overview Table

| Day | Focus Area | Mode | Primary Reference Files |
|---|---|---|---|
| **Day 1** | Setup & Python Basics | Build / Infra | `docs/installation_guide.md`, `config/settings.py` |
| **Day 2** | Functions & Validation | Build | `services/request_service.py` (`validate_request_fields`) |
| **Day 3** | OOP Fundamentals | Build | `models/service_request.py` (`ServiceRequest`) |
| **Day 4** | DSA Part 1 (Lists & Search) | Study | `learning_examples/dsa/lists_and_traversal.py`, `linear_search.py`, `binary_search.py` |
| **Day 5** | DSA Part 2 (Sort & Hash Maps) | Study / Build | `learning_examples/dsa/sorting.py`, `dictionaries_hashmap.py`, `services/dashboard_service.py` |
| **Day 6** | DSA Part 3 (Stack, Queue, Linked List) | Study | `learning_examples/dsa/stack.py`, `queue.py`, `linked_list.py` |
| **Day 7** | DSA Part 4 (Recursion, Trees, Graphs) | Study | `learning_examples/dsa/recursion.py`, `tree_intro.py`, `graph_intro.py` |
| **Day 8** | Relational Databases & SQL | Build | `docs/database_guide.md`, `database/schema_sqlite.sql` |
| **Day 9** | Repository Pattern & SQLite | Build | `database/repository_interface.py`, `database/sqlite_repository.py` |
| **Day 10** | Business Services & Unit Testing | Build | `services/request_service.py`, `services/dashboard_service.py`, `tests/test_helpdesk.py` |
| **Day 11** | Flet Basics & Design System | Build | `ui/components.py`, `app.py` |
| **Day 12** | Navigation & Welcome Popup | Build | `ui/navigation.py`, `ui/welcome_dialog.py`, `ui/about_view.py` |
| **Day 13** | Dashboard & Create/Edit Form | Build | `ui/dashboard.py`, `ui/request_form.py` |
| **Day 14** | Directory, Search, Filter & Delete | Build | `ui/request_list.py` |
| **Day 15** | Git, GitHub & TiDB Cloud | Infra / Build | `database/tidb_repository.py`, `database/schema_tidb.sql`, `docs/deployment_guide.md` |
| **Day 16** | Render Deployment & Final QA | Infra | `render.yaml`, `docs/deployment_guide.md`, `docs/student_developer_guide.md` |
| **Reserve 1** | Optional Login – Auth Foundation | Build | `docs/deployment_guide.md` (Step 5) |
| **Reserve 2** | Optional Login – Data Isolation | Build | `docs/deployment_guide.md` (Step 5) |
| **Reserve 3** | Optional Login – Security Review | Build / Test | `docs/deployment_guide.md` (Step 5) |

---

## Detailed Day-by-Day Plan

### Day 1: Environment Setup & Python Basics `[BUILD FROM SCRATCH]` / `[INFRASTRUCTURE READY]`
- **Learning Objectives:** Set up VS Code, Python `.venv`, and `pip`; understand variables, tuples, dictionaries, and `dotenv` environment loading.
- **Relevant Files & Symbols:** `docs/installation_guide.md`, `config/settings.py` (`VALID_CATEGORIES`, `VALID_PRIORITIES`, `VALID_STATUSES`, `AppSettings`).
- **Trainer Demo:** Creating `.venv`, activating it, installing `requirements.txt`, and inspecting `.env.example`.
- **Student Exercise:** Create `config/settings.py` with domain constants and print `settings.get_safe_summary()`.
- **Milestone:** Working local Python environment with centralized configuration.

### Day 2: Functions, Type Hints & Input Validation `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Write clean functions with type hints; handle invalid user input using custom exceptions (`ValidationError`).
- **Relevant Files & Symbols:** `services/request_service.py` (`ValidationError`, `RequestService.validate_request_fields`).
- **Trainer Demo:** Raising and catching `ValidationError` for empty titles or invalid priorities.
- **Student Exercise:** Implement `validate_request_fields()` and test it with valid and invalid inputs in Python.
- **Milestone:** Reusable validation logic independent of any UI.

### Day 3: Object-Oriented Programming (OOP) Fundamentals `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Understand classes, `@dataclass`, `@property`, `to_dict()`, and `from_row()` factory methods.
- **Relevant Files & Symbols:** `models/service_request.py` (`ServiceRequest`, `formatted_id`, `utc_now_iso`).
- **Trainer Demo:** Creating `ServiceRequest` instances and formatting IDs (`REQ-0001`).
- **Student Exercise:** Build `ServiceRequest` and verify `to_dict()` output.
- **Milestone:** Strongly typed data model for campus helpdesk tickets.

### Day 4: DSA Part 1 – Lists, Traversal, Linear & Binary Search `[STUDY EXAMPLE]`
- **Learning Objectives:** Compare `O(n)` linear search vs `O(log n)` binary search on sorted ticket IDs.
- **Relevant Files & Symbols:** `learning_examples/dsa/lists_and_traversal.py`, `linear_search.py`, `binary_search.py`.
- **Trainer Demo:** Running all three scripts and tracing step counts.
- **Student Exercise:** Add a new sample ticket to `lists_and_traversal.py` and search for it using both algorithms.
- **Milestone:** Understanding of array traversal and search complexity.

### Day 5: DSA Part 2 – Sorting & Hash Maps (Dictionaries) `[STUDY EXAMPLE]` / `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Compare Bubble Sort `O(n²)` vs Python `sorted()` `O(n log n)`; use dictionaries for `O(1)` lookup and aggregation.
- **Relevant Files & Symbols:** `learning_examples/dsa/sorting.py`, `dictionaries_hashmap.py`, `config/settings.py` (`PRIORITY_RANK`), `services/dashboard_service.py`.
- **Trainer Demo:** Sorting tickets by `PRIORITY_RANK` and counting statuses in one `O(n)` pass.
- **Student Exercise:** Write a dictionary counter for ticket categories.
- **Milestone:** Core aggregation logic ready for the Dashboard.

### Day 6: DSA Part 3 – Stack, Queue & Linked List `[STUDY EXAMPLE]`
- **Learning Objectives:** Understand LIFO (Stack), FIFO (`collections.deque` Queue), and pointer-based Linked Lists.
- **Relevant Files & Symbols:** `learning_examples/dsa/stack.py`, `queue.py`, `linked_list.py`, `services/request_service.py` (`_action_history_stack`).
- **Trainer Demo:** Tracing `append()`/`pop()` vs `append()`/`popleft()`.
- **Student Exercise:** Run each script and modify `queue.py` to process 3 additional tickets.
- **Milestone:** Understanding of linear data structures used in request history and dispatch.

### Day 7: DSA Part 4 – Recursion, Trees & Graphs `[STUDY EXAMPLE]`
- **Learning Objectives:** Understand base/recursive cases, hierarchical category trees, and BFS graph traversal.
- **Relevant Files & Symbols:** `learning_examples/dsa/recursion.py`, `tree_intro.py`, `graph_intro.py`.
- **Trainer Demo:** Tracing recursion call stack and BFS shortest-path across campus buildings.
- **Student Exercise:** Add a new campus building edge to `graph_intro.py` and run BFS.
- **Milestone:** Completion of all 12 foundational DSA topics.

### Day 8: Relational Databases & SQL `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Design normalized tables (`categories`, `service_requests`), primary/foreign keys, `CHECK` constraints, and indexes.
- **Relevant Files & Symbols:** `docs/database_guide.md`, `database/schema_sqlite.sql`.
- **Trainer Demo:** Running `schema_sqlite.sql` and querying with `INNER JOIN`, `WHERE`, and `ORDER BY`.
- **Student Exercise:** Write `SELECT` queries to filter `High` priority `Open` tickets.
- **Milestone:** Initialized local SQLite database with 7 seeded categories.

### Day 9: Repository Pattern & SQLite CRUD `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Implement `RequestRepository` (ABC) with parameterized `?` queries and `commit()`/`rollback()` transactions.
- **Relevant Files & Symbols:** `database/repository_interface.py` (`RequestRepository`), `database/sqlite_repository.py` (`SQLiteRepository`), `database/connection.py` (`get_repository`).
- **Trainer Demo:** Tracing `create_request`, `list_requests`, `update_request`, and `delete_request`.
- **Student Exercise:** Implement `get_request_by_id` and `delete_request` in `SQLiteRepository`.
- **Milestone:** Full persistent CRUD layer in SQLite.

### Day 10: Business Services & Automated Testing `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Wire `RequestService` and `DashboardService` to `RequestRepository`; write automated `pytest` unit/integration tests.
- **Relevant Files & Symbols:** `services/request_service.py`, `services/dashboard_service.py`, `tests/test_helpdesk.py`, `tests/test_dsa_examples.py`.
- **Trainer Demo:** Running `pytest -v` and inspecting test assertions.
- **Student Exercise:** Add a test case in `tests/test_helpdesk.py` verifying status update persistence.
- **Milestone:** Tested business logic layer independent of UI.

### Day 11: Flet Basics & Design System `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Build Flet layouts (`Page`, `Row`, `Column`, `Container`), apply CodeWonders Violet/Orange theme, and create reusable cards/badges.
- **Relevant Files & Symbols:** `ui/components.py`, `app.py` (`main`).
- **Trainer Demo:** Launching `python app.py` and inspecting responsive cards.
- **Student Exercise:** Build a reusable priority badge helper in `ui/components.py`.
- **Milestone:** Consistent UI component library.

### Day 12: Navigation Shell, Welcome Popup & About View `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Implement `NavigationRail` tab switching, session-scoped `AlertDialog` (`page.session.store`), and masked system status display.
- **Relevant Files & Symbols:** `ui/navigation.py` (`HelpdeskAppShell`), `ui/welcome_dialog.py`, `ui/about_view.py`.
- **Trainer Demo:** Showing how `editing_request` state is passed between tabs.
- **Student Exercise:** Customize the developer credit text and verify the fallback avatar works.
- **Milestone:** Multi-screen Flet shell with welcome popup and About page.

### Day 13: Dashboard & Unified Create/Edit Form `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Display live KPI cards, progress bars, recent tickets, and build a unified Create/Edit form with inline validation banners.
- **Relevant Files & Symbols:** `ui/dashboard.py` (`build_dashboard_view`), `ui/request_form.py` (`build_request_form_view`).
- **Trainer Demo:** Submitting a form, triggering `ValidationError`, and watching dashboard counts update.
- **Student Exercise:** Create 3 synthetic tickets via the form and verify KPI cards update.
- **Milestone:** Working Dashboard and Create/Edit workflow.

### Day 14: Request Directory, Search, Filter & Delete `[BUILD FROM SCRATCH]`
- **Learning Objectives:** Build `DataTable` listing, SQL-backed search/filter/sort controls, Details modal, and Delete confirmation dialog.
- **Relevant Files & Symbols:** `ui/request_list.py` (`build_request_list_view`).
- **Trainer Demo:** Searching by `REQ-0001`, combining category/status/priority filters, and clearing filters.
- **Student Exercise:** Test full Create → View → Edit → Delete → Restart Persistence workflow.
- **Milestone:** Feature-complete local Campus Helpdesk application.

### Day 15: Git, GitHub & TiDB Cloud `[INFRASTRUCTURE READY]`
- **Learning Objectives:** Use `.gitignore` to protect `.env` and `data/`, push to GitHub, and configure `TiDBRepository` with TLS/SSL.
- **Relevant Files & Symbols:** `.gitignore`, `.env.example`, `database/tidb_repository.py`, `database/schema_tidb.sql`, `docs/deployment_guide.md`.
- **Trainer Demo:** Creating a TiDB Cloud Serverless cluster and testing `DB_BACKEND=tidb`.
- **Student Exercise:** Verify `git status` shows no `.env` or `.db` files tracked.
- **Milestone:** Cloud-ready repository and TiDB schema.

### Day 16: Render Deployment & Final QA `[INFRASTRUCTURE READY]`
- **Learning Objectives:** Understand ASGI (`uvicorn app:app`), Render Blueprint (`render.yaml`), environment variables, and final acceptance testing.
- **Relevant Files & Symbols:** `render.yaml`, `app.py`, `docs/deployment_guide.md`, `docs/student_developer_guide.md`.
- **Trainer Demo:** Reviewing `render.yaml` and verifying `GET /` and `GET /images/developer_placeholder.jpg`.
- **Student Exercise:** Complete the acceptance checklist in `docs/student_developer_guide.md` and present a 5-minute demo.
- **Milestone:** Deployment-ready application and student project presentation.

---

## Optional 3-Day Login Enhancement (Reserve Days)

- **Reserve Day 1 – Auth Foundation:** Add `users` table, password hashing (`argon2-cffi` or `bcrypt`), login form, and server-side session state (`docs/deployment_guide.md` Step 5).
- **Reserve Day 2 – Data Isolation:** Add nullable `user_id` FK to `service_requests` and filter queries to show only the logged-in user's tickets.
- **Reserve Day 3 – Security Review & Testing:** Verify password hashing, access-control checks, and run end-to-end tests.
