# Nahanak

**Nahanak** is a secure Django-based password and account manager for teams and organizations.  
It supports user registration, personal assistants, admin-level secret access with permission control,  
and encrypted storage of passwords using Fernet encryption.  
The project is production-ready with Docker and PostgreSQL.

---

## 🔐 Key Features

- 🔸 **User Account Management** — Registration, login, profile & avatar upload  
- 🔸 **Secure Password Vault** — Each user can store encrypted credentials for accounts  
- 🔸 **Export System** — CSV / Excel / PDF export **requires password re-authentication**  
- 🔸 **Role-based Secret Access**
  - Superusers can view all stored passwords
  - Fine-grained permission: `accounts.can_view_all_secrets`
  - Fully auditable via `SecretViewLog`
- 🔸 **Audit Logging**
  - Logs every secret reveal/export (user & admin)
  - Logs account creation, updates, and password changes
- 🔸 **Admin Panel Integration** — Full Django admin for logs and accounts  
- 🔸 **Customizable via `.env`** — Environment-specific secrets and toggles  
- 🔸 **Dockerized Deployment** — With PostgreSQL + Nginx reverse proxy

---

## 🏗 Project Structure
- 🔸 **accounts** - Core app: models, forms, views, signals, permissions
- 🔸 **nahanak** - Django project: settings, URLs, WSGI/ASGI
- 🔸 **templates** - HTML templates (Bootstrap 5)
- 🔸 **static** - CSS, JS, and illustrations
- 🔸 **media** - CSS, JS, and illustrations
- 🔸 **deploy** - CSS, JS, and illustrations
- 🔸 **requirements.txt** - CSS, JS, and illustrations
- 🔸 **docker-compose.yml** - Docker orchestration
- 🔸 **manage.py** - Django management CLI

---

## ⚙️ Installation (Local Dev)

### Prerequisites
- Python **3.12+**
- PostgreSQL (local or Docker)
- `pip`, `venv`

### Steps
```bash
git clone https://github.com/<your-username>/nahanak.git
cd nahanak
python -m venv .venv
source .venv/bin/activate  # (on Windows: .venv\Scripts\activate)
pip install -r requirements.txt

# Configure your .env file
cp .env.example .env
# edit DB credentials, SECRET_KEY, FERNET_SECRET_KEY

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
Access at → http://127.0.0.1:8000/

🐳 Docker Deployment (Production)
Ensure Docker & docker-compose are installed.

Copy your .env file (see .env.example for variables).

Build and launch the stack:

bash
Copy code
docker compose up -d --build
Create an admin account:

bash
Copy code
docker compose exec web python manage.py createsuperuser
The site will be available on port 80 via Nginx.

⚙️ Important .env Variables
Key	Description
DJANGO_SECRET_KEY	Django core secret
FERNET_SECRET_KEY	Encryption key for stored passwords
POSTGRES_DB, USER, PASSWORD, HOST, PORT	DB settings
NAHANAK_ALLOW_ADMIN_SECRET_VIEW	Enable/disable admin viewing user passwords
DJANGO_SETTINGS_MODULE	Set to nahanak.settings or nahanak.settings.prod

🧩 Admin Capabilities
Manage users, stored accounts, and tags

View logs in SecretViewLog and AccountAuditLog

Grant can_view_all_secrets permission selectively

Export data securely with authentication

🧠 Security Highlights
Fernet AES encryption for all secrets

Double-authentication for any export or reveal

Full IP + user agent tracking in logs

Configurable toggle to disable admin password visibility

📦 Update / Maintenance
bash
Copy code
git pull
docker compose build web
docker compose up -d
🪪 License
MIT License © 2025 — Maintained by Pouria Parhami

🧩 Contact / Support
For feature requests or bug reports, open an issue on GitHub
or contact the maintainer directly at p.parhami@gmail.com.
