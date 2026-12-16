# Blog Management System API

A production-structured, role-based REST API for user and blog management built with **Django 5**, **Django REST Framework**, **SimpleJWT**, and **MySQL**. Every API response—including validation errors, pagination, and 404/500 handlers—follows a consistent JSON envelope (`{success, message, data | errors}`).

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Language** | Python 3.10+ |
| **Framework** | Django 5.2 LTS, Django REST Framework 3.18 |
| **Authentication** | JSON Web Tokens (`djangorestframework-simplejwt` with refresh rotation) |
| **Database** | MySQL 8 (`mysqlclient`, `utf8mb4`, `STRICT_TRANS_TABLES`) |
| **API Documentation** | OpenAPI 3 / Swagger UI (`drf-spectacular`) |
| **Media & Validation** | Pillow (image uploads with 5 MB size validation) |
| **Configuration & CORS** | `python-decouple`, `django-cors-headers` (React / Vite ready) |

---

## Key Features

* **Custom Email-Based User Model (`accounts`):** Authenticates via normalized email (`USERNAME_FIELD = "email"`), validates international phone numbers, and auto-creates a `UserProfile` via `post_save` signals.
* **JWT Authentication & Throttling:** Short-lived access tokens (`30 min`) with custom claims (`role`, `email`, `first_name`), rotating refresh tokens (`7 days`), and scoped rate limiting (`30/min`) on public auth endpoints.
* **Role-Based Access Control (RBAC):**
  * **Regular Users:** Register, log in, view/update their own profile and profile picture (with privilege-escalation protection on `is_active`, `is_staff`, and `is_superuser`), create blogs, edit or hard-delete their own posts, and view active blogs plus their own hidden posts.
  * **Super Admins:** Configurable cap (`MAX_SUPER_ADMINS = 2`) enforced at manager, serializer, and API levels; full user CRUD, account activation/blocking, role promotion (with self-lockout protection), and soft-delete moderation (`is_active`) across all blogs.
* **Standardized Response Envelope:** Centralized response helpers (`core/responses.py`), custom pagination (`core/pagination.py`), and a unified DRF + Django exception handler (`core/exceptions.py`, `core/views.py`).
* **Interactive API Docs:** Auto-generated OpenAPI schema and Swagger UI at `/api/docs/`.

---

## Project Structure

```text
blog_management/
├── core/                    # Project settings, URLs, WSGI/ASGI & core API utilities
│   ├── settings.py
│   ├── urls.py
│   ├── responses.py         # Standardized success_response & error_response helpers
│   ├── pagination.py        # Custom PageNumberPagination wrapper
│   ├── exceptions.py        # Unified DRF/Django JSON exception handler
│   ├── validators.py        # Shared validators (e.g. 5 MB image size limit)
│   └── views.py             # JSON 404 and 500 handlers
├── accounts/                # Custom User, UserProfile, JWT auth & admin user management
│   ├── models.py
│   ├── signals.py
│   ├── validators.py
│   └── api/
│       ├── permissions.py
│       ├── serializers.py
│       ├── views.py
│       └── urls.py
├── blogs/                   # Blog CRUD, unique slug generation & admin moderation
│   ├── models.py
│   └── api/
│       ├── permissions.py
│       ├── serializers.py
│       ├── views.py
│       └── urls.py
├── .env.example
├── .gitignore
├── manage.py
└── requirements.txt
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/vipinrajkv/django-blog-management-system-api.git
cd django-blog-management-system-api
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create the MySQL Database
Run the following SQL command in MySQL Workbench or the MySQL CLI:
```sql
CREATE DATABASE blog_management_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env` and update your local credentials:
```bash
cp .env.example .env
```
Generate a Django `SECRET_KEY`:
```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```
Update `.env`:
```ini
SECRET_KEY=your-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=mysql
DB_NAME=blog_management_db
DB_USER=root
DB_PASSWORD=your-mysql-password
DB_HOST=127.0.0.1
DB_PORT=3306

CORS_ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
MAX_SUPER_ADMINS=2
```

### 6. Run Migrations, Create a Super Admin & Start the Server
```bash
python manage.py makemigrations accounts blogs
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open **Swagger UI** at `[http://127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/)` to explore and test endpoints interactively.

---

## API Endpoints Overview

### Authentication & Profile (`/api/accounts/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/accounts/register/` | Public | Register a new regular user |
| `POST` | `/api/accounts/login/` | Public | Obtain `access` and `refresh` JWT tokens |
| `POST` | `/api/accounts/token/refresh/` | Public | Rotate refresh token and issue a new access token |
| `GET` | `/api/accounts/user/details/` | Authenticated | Retrieve current user's profile |
| `PATCH` | `/api/accounts/user/details/update/` | Authenticated | Update profile details and `profile_pic` |

### Admin User Management (`/api/accounts/admin/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/accounts/admin/users/` | Super Admin | Paginated user list with `?search=` |
| `POST` | `/api/accounts/admin/users/` | Super Admin | Create a regular user or super admin |
| `GET` | `/api/accounts/admin/users/<id>/` | Super Admin | Retrieve a single user |
| `PATCH` | `/api/accounts/admin/users/update/<id>/` | Super Admin | Update user details, active status, or role |
| `DELETE` | `/api/accounts/admin/users/delete/<id>/` | Super Admin | Permanently delete another user |

### Blogs (`/api/blogs/`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/blogs/` | Authenticated | List blogs (`?search=`, `?ordering=`, pagination) |
| `POST` | `/api/blogs/` | Authenticated | Create a new blog post (supports `cover_image`) |
| `GET` | `/api/blogs/<id>/` | Authenticated | Retrieve blog details |
| `PATCH` | `/api/blogs/<id>/` | Author / Super Admin | Update blog title, content, or cover image |
| `DELETE` | `/api/blogs/<id>/` | Author only | Permanently delete own blog and remove cover image |
| `PATCH` | `/api/blogs/admin/<id>/status/` | Super Admin | Activate or deactivate (`is_active`) any blog |

---

## Standard Response Format

**Success (`200` / `201`)**
```json
{
  "success": true,
  "message": "Action completed successfully.",
  "data": {}
}
```

**Error (`400` / `401` / `403` / `404` / `500`)**
```json
{
  "success": false,
  "message": "Validation failed.",
  "errors": {
    "email": ["A user with this email already exists."]
  }
}
```

---

## Running Tests

```bash
python manage.py test
```