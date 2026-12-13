# Cloud Deployment Guide (GitHub + TiDB Cloud + Render)

> **Important Note:** Local development uses **SQLite** and requires no cloud accounts. Follow this guide when the trainer is ready to publish the application to a public browser URL using **TiDB Cloud**, **GitHub**, and **Render**.

---

## Step 1: Set Up TiDB Cloud Serverless (Database)

1. Open [https://tidbcloud.com/](https://tidbcloud.com/) and sign in (or create a free TiDB Cloud Serverless account).
2. Click **Create Cluster** → choose **Serverless** (Free tier) → select a region close to your users (and close to your Render region).
3. Once the cluster is **Active**, open your cluster and click **Connect** (top right).
4. In the **Connect** popup:
   - Choose **General** or **PyMySQL** as the connection method.
   - Click **Generate Password** (copy and save this password safely; TiDB only shows it once).
   - Note down:
     - **Host** (e.g., `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`)
     - **Port** (`4000`)
     - **User** (e.g., `2xyzABC.root`)
     - **Password** (the generated password)
   - Optionally download the CA certificate if prompted; by default, this application uses `certifi`'s trusted CA bundle automatically (`TIDB_SSL_VERIFY_CERT=true`).
5. **Optional manual schema check**: Open **SQL Editor** inside TiDB Cloud and run the SQL inside `database/schema_tidb.sql`, OR let the app run `initialize_schema()` automatically on first startup.

*(Optional local test against TiDB before Render: copy `.env.example` to `.env`, set `DB_BACKEND=tidb`, fill in `TIDB_HOST`, `TIDB_USER`, `TIDB_PASSWORD`, `TIDB_DATABASE=campus_helpdesk`, and run `python app.py`.)*

---

## Step 2: Push Code to GitHub (Safely Without Secrets)

1. Open [https://github.com/](https://github.com/) → click **+** → **New repository**.
2. Name it e.g. `campus-service-helpdesk` (do **not** initialize with another README since this folder already has one).
3. Verify `.gitignore` excludes `.env`, `.venv/`, `data/`, `*.db`, and `*.pem`.
4. Check `git status` in PowerShell inside `C:\CodeWonders\CampusHelpdesk` to confirm `.env` is NOT listed.
5. Link and push:

```powershell
cd C:\CodeWonders\CampusHelpdesk
git remote add origin https://github.com/<your-username>/campus-service-helpdesk.git
git branch -M main
git push -u origin main
```

---

## Step 3: Deploy Web Service on Render

1. Open [https://dashboard.render.com/](https://dashboard.render.com/) and sign in with GitHub.
2. Click **New +** → **Web Service**.
3. Connect your `campus-service-helpdesk` GitHub repository.
4. Enter these exact settings:
   - **Name**: `codewonders-campus-helpdesk`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: `Free` (for classroom demo)
5. Under **Environment Variables**, add:
   - `APP_ENV` = `production`
   - `DB_BACKEND` = `tidb`
   - `TIDB_HOST` = *(your TiDB Host)*
   - `TIDB_PORT` = `4000`
   - `TIDB_USER` = *(your TiDB Username)*
   - `TIDB_PASSWORD` = *(your TiDB Password)*
   - `TIDB_DATABASE` = `campus_helpdesk`
   - `TIDB_SSL_VERIFY_CERT` = `true`
   - *(Optional if you want a specific Python version on Render)*: `PYTHON_VERSION` = `3.12.8` (or `3.13.5`)
6. Click **Create Web Service** and watch the build logs.

> **Important Note About Render Free Plan:**  
> Render's free Web Service automatically goes to sleep after ~15 minutes of inactivity. When someone visits the public URL after a pause, the first page load takes **30 to 60 seconds** while Render wakes up the server. Subsequent clicks are fast.

---

## Step 4: Post-Deployment Verification Checklist

Once Render reports **Live** and gives you a URL like `https://codewonders-campus-helpdesk.onrender.com`:

1. Open the public URL in a browser and verify the **Developer Credit** popup appears.
2. Click **Continue to Helpdesk** and check **About** → **System & Database Status** shows `Database Connectivity: Connected and Healthy` and `TiDB Cloud (MySQL-compatible)`.
3. Create a test service request and confirm it appears in **Requests** and updates **Dashboard** counters.
4. Refresh the browser (`F5`) and confirm the record stays visible.
5. Update and delete a test ticket to verify full CRUD on TiDB Cloud.
6. Trigger a **Manual Deploy** (or restart) on Render, wait for it to return, and confirm records created earlier are still present (proving cloud database persistence).
7. Check Render **Logs** to confirm zero passwords or secrets are printed.

---

## Step 5: Reserve Days (3-Day Optional Login Enhancement Plan)

Do **not** add login until the mandatory single-user deployment above is verified.

- **Reserve Day 1 (Auth Foundation)**: Add `users` table (`id`, `full_name`, `email`, `password_hash`, `created_at`), install `argon2-cffi` (or `bcrypt`), build login/signup UI form and `services/auth_service.py`, store `user_id` in `page.session.store`, add Logout button.
- **Reserve Day 2 (Per-User Data Isolation)**: Add `user_id` foreign key to `service_requests`, update `create_request` and `list_requests` to scope tickets to the logged-in user.
- **Reserve Day 3 (Security & QA)**: Verify zero plain-text passwords, test invalid logins, verify unauthorized users cannot read/edit/delete another user's tickets, re-deploy and test on Render + TiDB.

