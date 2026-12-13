# Student Developer Learning Guide

Welcome to the **CodeWonders Campus Service Request & Helpdesk Management System**!  
This guide explains every concept used in the project in plain English so you can study the code, understand *why* each piece exists, and explain it confidently in college vivas and job interviews.

---

## 1. How the Application Works (Big Picture)

When you click **"Submit Service Request"** in the browser:
1. **UI Layer (`ui/request_form.py`)** reads the text you typed and calls `request_service.create_request(...)`.
2. **Business Logic Layer (`services/request_service.py`)** checks that the title is not empty, the priority is valid (`Low`, `Medium`, `High`, `Critical`), and wraps the data into a `ServiceRequest` object (`models/service_request.py`).
3. **Data Access Layer (`database/sqlite_repository.py` or `tidb_repository.py`)** runs a safe parameterized SQL `INSERT` statement so the ticket is saved permanently.
4. The UI refreshes from the database and shows your new ticket with an automatic ID like `REQ-0001`.

---

## 2. Python Concepts Used

- **Modules & Packages**: Splitting code into folders (`config/`, `models/`, `services/`, `database/`, `ui/`) keeps each file small and easy to understand.
- **Type Hints**: Writing `title: str` or `-> Optional[ServiceRequest]` tells both programmers and VS Code what type of data a function expects.
- **Exceptions (`try / except / raise`)**: When input is invalid, `ValidationError` is raised cleanly so the UI shows a red error message instead of crashing.
- **Environment Variables (`os.getenv` + `python-dotenv`)**: Keeps passwords out of source code.

---

## 3. Object-Oriented Programming (OOP) Concepts

- **Classes & Dataclasses (`ServiceRequest`, `AppSettings`)**: A blueprint grouping related fields (`title`, `priority`, `status`) and helper methods (`formatted_id`) into one object.
- **Abstraction & Polymorphism (`RequestRepository` ABC)**: `SQLiteRepository` and `TiDBRepository` both inherit from `RequestRepository` and implement the exact same method names. That is why the rest of the app works with both databases without changing a single line of UI or service code!
- **Dependency Injection**: `RequestService(repository)` receives the database object from outside instead of creating it internally—making automated testing with temporary databases effortless.

---

## 4. Data Structures & Algorithms (DSA) Used

Study and run every script inside `learning_examples/dsa/`:

| Concept | Where in App / Learning Folder | Why It Matters |
|---|---|---|
| **Lists & Traversal** | `services/`, `lists_and_traversal.py` | Stores collections of retrieved `ServiceRequest` objects (`O(n)` traversal). |
| **Linear Search** | `linear_search.py` | Checks items one-by-one (`O(n)`). Used for teaching; SQL `WHERE` + indexes is used for real DB searches. |
| **Binary Search** | `binary_search.py` | Splits sorted IDs in half each step (`O(log n)`). |
| **Sorting** | `services/request_service.py`, `sorting.py` | Teaches Bubble Sort (`O(n^2)`) vs Python's `sorted()` Timsort (`O(n log n)`) used in production. |
| **Dictionaries / Hash Maps** | `services/dashboard_service.py`, `dictionaries_hashmap.py` | Counts tickets by status/priority/category and maps priority ranks in `O(1)` lookup time. |
| **Stack (LIFO)** | `services/request_service.py`, `stack.py` | Tracks recent session actions (Last In, First Out). |
| **Queue (FIFO)** | `services/request_service.py`, `queue.py` | Orders pending tickets fairly from oldest to newest using `collections.deque` (`O(1)` popleft). |
| **Linked List** | `linked_list.py` | Teaches nodes and `next` pointers as a standalone exercise. |
| **Recursion** | `recursion.py` | Function calling itself with a clear base case to count nested campus folders. |
| **Trees & Graphs** | `tree_intro.py`, `graph_intro.py` | Models category hierarchies (Tree) and campus building routes with BFS (Graph). |

---

## 5. SQL & Database Concepts

- **Relational Tables**: `categories` (parent lookup) and `service_requests` (child tickets).
- **Primary Key (`id`)** and **Foreign Key (`category_id`)**: Prevent invalid categories and connect tables cleanly.
- **`INNER JOIN`**: Combines ticket details with the human-readable category name.
- **Parameterized Queries (`?` / `%s`)**: Protects against SQL Injection attacks.

---

## 6. Flet UI Concepts

- **Server-Side Python UI**: Flet builds Material UI controls (`Container`, `Row`, `Column`, `DataTable`, `TextField`, `Dropdown`, `AlertDialog`, `NavigationRail`) in Python and syncs updates to the browser.
- **Events**: `on_click`, `on_select`, `on_submit`, `on_change` trigger Python handler functions.
- **Session Storage (`page.session.store`)**: Remembers that the Developer Credit popup was already shown during the current browser session.

---

## 7. Git, GitHub & Cloud Deployment

- **Git** tracks your code snapshots (`git status`, `git add`, `git commit`).
- **`.gitignore`** protects `.env` (secrets), `.venv/` (local libraries), and `*.db` (local test databases) from ever being uploaded to **GitHub**.
- **Render** pulls your code from GitHub, installs `requirements.txt`, and runs `uvicorn app:app --host 0.0.0.0 --port $PORT`, connecting securely to **TiDB Cloud** using Render Environment Variables.

---

## 8. How to Explain This Project in an Interview (30-Second Pitch)

> *"I built a browser-based Campus Service Request & Helpdesk Management System in Python using Flet for the UI and a three-layer architecture. I applied the Repository Pattern so the exact same business logic and UI run locally on SQLite during development and deploy to Render connected to TiDB Cloud (MySQL-compatible) over TLS using parameterized SQL queries. Alongside full CRUD, search/filtering, and live dashboard aggregations using dictionaries and queues, I built 11 runnable DSA learning modules and automated `pytest` tests covering validation, persistence, and error handling."*

