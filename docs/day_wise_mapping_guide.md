# 16-Day Training Curriculum Mapping (+ 3 Reserve Days)

**Schedule:** 16 Days × 6 Hours/Day (plus 3 Optional Reserve Days)  
**Target:** Beginner-level students working individually or in pairs on `C:\CodeWonders\CampusHelpdesk`.

| Day | Focus Area | Topics & Hands-On Project Milestone | Reference Files |
|---|---|---|---|
| **Day 1** | Setup & Python Basics | VS Code, terminal, `.venv`, `pip`, variables, strings, lists, dictionaries | `docs/installation_guide.md`, `config/settings.py` |
| **Day 2** | Functions & Validation | Writing clean functions, type hints, `try/except`, input validation | `services/request_service.py` (`validate_request_fields`) |
| **Day 3** | OOP Fundamentals | Classes, `@dataclass`, properties, `to_dict()`, `from_row()` | `models/service_request.py` |
| **Day 4** | DSA Part 1 (Lists & Search) | Lists, indexing, traversal, Linear Search vs Binary Search | `learning_examples/dsa/lists_and_traversal.py`, `linear_search.py`, `binary_search.py` |
| **Day 5** | DSA Part 2 (Sort & Hash Maps) | Bubble Sort vs `sorted()`, Dictionaries for `O(1)` lookup & counting | `learning_examples/dsa/sorting.py`, `dictionaries_hashmap.py`, `services/dashboard_service.py` |
| **Day 6** | DSA Part 3 (Stack, Queue, Linked List) | LIFO Stack, FIFO Queue (`deque`), Linked List nodes | `learning_examples/dsa/stack.py`, `queue.py`, `linked_list.py` |
| **Day 7** | DSA Part 4 (Recursion, Trees, Graphs) | Base/recursive cases, category tree, campus graph BFS | `learning_examples/dsa/recursion.py`, `tree_intro.py`, `graph_intro.py` |
| **Day 8** | Relational Databases & SQL | Tables, PK, FK, `CREATE`, `INSERT`, `SELECT`, `INNER JOIN`, `WHERE` | `docs/database_guide.md`, `database/schema_sqlite.sql` |
| **Day 9** | Repository Pattern & SQLite | Abstract `RequestRepository`, parameterized queries, CRUD in SQLite | `database/repository_interface.py`, `sqlite_repository.py` |
| **Day 10** | Business Services & Unit Testing | Wiring `RequestService` + `DashboardService`, writing `pytest` tests | `services/`, `tests/test_helpdesk.py` |
| **Day 11** | Flet Basics & Design System | `Page`, `Row`, `Column`, `Container`, CodeWonders colors, reusable badges/cards | `ui/components.py`, `app.py` |
| **Day 12** | Navigation & Welcome Popup | `NavigationRail`, switching views, `AlertDialog`, `page.session.store`, About view | `ui/navigation.py`, `ui/welcome_dialog.py`, `ui/about_view.py` |
| **Day 13** | Dashboard & Create/Edit Form | Live KPI cards, summary progress bars, shared Create/Edit form, validation UX | `ui/dashboard.py`, `ui/request_form.py` |
| **Day 14** | Directory, Search, Filter & Delete | `DataTable`, SQL search/filters, Details modal, Delete confirmation dialog | `ui/request_list.py` |
| **Day 15** | Git, GitHub & TiDB Cloud | `.gitignore`, commits, GitHub push, TiDB Serverless setup & TLS connection | `database/tidb_repository.py`, `schema_tidb.sql`, `docs/deployment_guide.md` |
| **Day 16** | Render Deployment & Final QA | Uvicorn ASGI, Render env vars, public URL testing, mock interview demos | `render.yaml`, `docs/deployment_guide.md`, `docs/student_developer_guide.md` |
| **Reserve 1** | Optional Login – Auth Foundation | `users` table, `argon2-cffi`/`bcrypt`, Login form, server-side session | `docs/deployment_guide.md` (Step 5) |
| **Reserve 2** | Optional Login – Data Isolation | Link `service_requests.user_id`, show only logged-in user's tickets | `docs/deployment_guide.md` (Step 5) |
| **Reserve 3** | Optional Login – Security Review | Security checklist, access-control tests, final Render + TiDB verification | `docs/deployment_guide.md` (Step 5) |
