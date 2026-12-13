# Windows Installation & Local Run Guide

This guide explains how to inspect, activate, and run the **CodeWonders Campus Helpdesk** application on Windows 10/11.

## 1. Prerequisites Verified on This Computer

- **Operating System**: Windows 10/11 (64-bit)
- **Python**: Python `3.14.5` (`python --version`)
- **Git**: Git `2.48.1` (`git --version`)
- **Editor**: Visual Studio Code (`code --version`)
- **Project Folder**: `C:\CodeWonders\CampusHelpdesk`
- **Virtual Environment**: `C:\CodeWonders\CampusHelpdesk\.venv`

## 2. What Is a Virtual Environment (`.venv`) and Why Do We Use It?

A Python virtual environment (`.venv`) is an isolated folder that holds the exact libraries (`flet`, `PyMySQL`, `python-dotenv`, `pytest`) needed by this project, without interfering with any other Python projects on your computer.

## 3. Opening the Project in VS Code

1. Open **Visual Studio Code**.
2. Click **File → Open Folder...**.
3. Select `C:\CodeWonders\CampusHelpdesk` and click **Select Folder**.
4. Open the integrated terminal inside VS Code (**Terminal → New Terminal** or press `` Ctrl + ` ``).

## 4. Activating the Virtual Environment

In the PowerShell terminal inside VS Code, run:

```powershell
cd C:\CodeWonders\CampusHelpdesk
.\.venv\Scripts\Activate.ps1
```

If PowerShell shows a script execution policy warning, run this once for your current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

When active, you will see `(.venv)` at the start of your terminal prompt.

*(If you ever need to recreate `.venv` from scratch:)*

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 5. Running the Application Locally

### Option A: Simple Python Runner (Opens Browser Automatically)

```powershell
python app.py
```

### Option B: Uvicorn Web Server (Matches Cloud Production)

```powershell
uvicorn app:app --host 127.0.0.1 --port 8000
```

Then open your web browser (Chrome or Edge) and visit:

`http://127.0.0.1:8000`

Press `Ctrl + C` in the terminal to stop the server when finished.

## 6. Running Tests & Educational DSA Scripts

```powershell
# Run all automated tests
pytest -v

# Run individual DSA learning scripts
python learning_examples\dsa\lists_and_traversal.py
python learning_examples\dsa\linear_search.py
python learning_examples\dsa\binary_search.py
python learning_examples\dsa\sorting.py
python learning_examples\dsa\dictionaries_hashmap.py
python learning_examples\dsa\stack.py
python learning_examples\dsa\queue.py
python learning_examples\dsa\linked_list.py
python learning_examples\dsa\recursion.py
python learning_examples\dsa\tree_intro.py
python learning_examples\dsa\graph_intro.py
```

