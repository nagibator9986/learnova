# Learnova

Learnova is a Flask-based online learning platform for a diploma project. It includes student, instructor, and administrator roles; course catalog filtering; lesson progress; reviews; course management; and an admin dashboard.

## Features

- Authentication and registration with Flask-Login.
- Student cabinet with enrolled courses and progress tracking.
- Course catalog with search, categories, levels, sorting, and pagination.
- Course detail pages with lessons, ratings, reviews, and enrollment.
- Instructor dashboard for creating courses and lessons.
- Admin dashboard for users, courses, categories, and platform statistics.
- SQLite database by default, configured through environment variables.
- CSRF protection, password hashing, validated uploads, and sanitized lesson/course HTML.

## Tech Stack

- Python 3.10+
- Flask 3
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- Flask-Migrate
- SQLite
- Jinja2
- Vanilla CSS and JavaScript

## Local Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py --reset
python run.py
```

Open:

```text
http://127.0.0.1:5000
```

If port `5000` is busy:

```bash
PORT=5059 python run.py
```

## Environment

Create `.env` from `.env.example`.

Required for production:

```env
SECRET_KEY=replace-with-a-long-random-secret
FLASK_DEBUG=0
```

Optional:

```env
DATABASE_URL=sqlite:////absolute/path/to/instance/learnova.db
```

If `DATABASE_URL` is not set, the app uses:

```text
instance/learnova.db
```

Generate a production secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Demo Data

Create or refresh the database:

```bash
python seed.py --reset
```

Demo accounts:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@learnova.edu` | `admin123` |
| Instructor | `max.ivanov@learnova.edu` | `password123` |
| Instructor | `anna.levina@learnova.edu` | `password123` |
| Student | `alex.student@gmail.com` | `password123` |
| Student | `maria.k@gmail.com` | `password123` |

## PythonAnywhere Deployment

Upload or clone this repository into your PythonAnywhere account, for example:

```bash
git clone https://github.com/nagibator9986/learnova.git ~/learnova
cd ~/learnova
```

Create a virtual environment and install dependencies:

```bash
mkvirtualenv --python=/usr/bin/python3.13 learnova-env
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `SECRET_KEY`.

Initialize the database:

```bash
python seed.py --reset
```

In the PythonAnywhere **Web** tab:

1. Create a new web app.
2. Choose **Manual configuration**.
3. Choose the same Python version used for the virtualenv.
4. Set **Virtualenv** to:

```text
/home/<username>/.virtualenvs/learnova-env
```

5. Open the WSGI configuration file and use:

```python
import sys

path = "/home/<username>/learnova"
if path not in sys.path:
    sys.path.insert(0, path)

from wsgi import application
```

6. Add a static files mapping:

| URL | Directory |
| --- | --- |
| `/static/` | `/home/<username>/learnova/app/static` |

7. Click **Reload**.

Do not run `python run.py` on PythonAnywhere for the public site. PythonAnywhere imports the Flask app through `wsgi.py`.

## Project Structure

```text
app/
  auth/         login and registration
  main/         homepage and about page
  courses/      catalog, course pages, learning flow, reviews
  profile/      student cabinet and settings
  instructor/   course and lesson management
  admin/        administration dashboard
  models/       SQLAlchemy models
  templates/    Jinja2 templates
  static/       CSS, JS, uploaded media folders
run.py          local development entry point
wsgi.py         PythonAnywhere/WSGI entry point
seed.py         demo data loader
```

## Useful Commands

```bash
flask --app run routes
python -m compileall -q app run.py seed.py wsgi.py
python -m pip check
```

## Notes

- `.env`, local databases, uploads, virtual environments, and diploma documents are ignored by git.
- Uploaded media is stored in `app/static/uploads/`.
- Empty upload folders are kept with `.gitkeep` files.
