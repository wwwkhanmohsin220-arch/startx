# Shaheer Local Admin

A small Flask admin app for saving members and employees with categories, call numbers, locations, and undo for deleted records.

## Local Setup

```powershell
cd "D:\shaheer dangu"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\start_server.ps1
```

Open:

```text
http://127.0.0.1:5000/admin
```

## Shared Database Setup

Run the app on one main laptop and let phones/other laptops open it in a browser.

On the main laptop:

```powershell
.\start_server.ps1
ipconfig
```

Find the Wi-Fi IPv4 address, then open this from other devices on the same Wi-Fi:

```text
http://YOUR-LAPTOP-IP:5000/admin
```

Example:

```text
http://192.168.0.114:5000/admin
```

The shared database file is created locally as `local_data.sqlite3`. It is ignored by git because it contains real app data.

## GitHub Notes

Do commit:

- `app.py`
- `models.py`
- `config.py`
- `requirements.txt`
- `templates/`
- `README.md`
- `.gitignore`
- `.env.example`
- `start_server.ps1`
- `SHARED_DATABASE_SETUP.txt`

Do not commit:

- `.venv/`
- `.tmp/`
- `__pycache__/`
- `local_data.sqlite3`
- `.env`

## Backup

Back up `local_data.sqlite3` regularly from the main laptop. That file contains the saved members and employees.
