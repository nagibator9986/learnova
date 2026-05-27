# CLAUDE.md — Learnova

> Operational guide for Claude (or any engineer) working on this codebase.
> Read this before making changes.

## What this is

**Learnova** is a production-grade educational web platform built with Flask 3 + SQLite. Three roles (Admin / Instructor / Student) interact around courses, lessons, enrollments, and reviews. The project is a diploma deliverable — code quality, modularity, and visual polish matter.

## Tech stack

- **Backend:** Flask 3, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate
- **DB:** SQLite (via SQLAlchemy ORM)
- **Auth:** session cookies, password hashing via Werkzeug, CSRF via Flask-WTF
- **Frontend:** Jinja2 templates + custom CSS design system (no Bootstrap/Tailwind), vanilla JS
- **Fonts:** Google Fonts (Inter for body, Sora for display)
- **Uploads:** local filesystem under `app/static/uploads/{avatars,courses}`

## Project layout

```
devochka/
├── run.py                    # Entry point + shell context
├── seed.py                   # Demo data (admin/instructor/student accounts)
├── requirements.txt
├── .env.example              # Copy to .env for local dev
├── instance/                 # SQLite DB lives here (auto-created)
├── app/
│   ├── __init__.py           # App factory, blueprint registration, error handlers
│   ├── config.py             # Config class (env-driven secrets, paths)
│   ├── extensions.py         # db, login_manager, csrf, migrate singletons
│   ├── models/               # Domain models (one file per aggregate)
│   ├── auth/                 # Blueprint: /auth/login, /auth/register, /auth/logout
│   ├── main/                 # Blueprint: / (landing), /about
│   ├── courses/              # Blueprint: /courses, /courses/<slug>, /enroll, /learn
│   ├── profile/              # Blueprint: /profile (student dashboard, settings)
│   ├── instructor/           # Blueprint: /instructor (course/lesson CRUD)
│   ├── admin/                # Blueprint: /admin (users, courses, categories)
│   ├── utils/
│   │   ├── decorators.py     # @admin_required, @instructor_required, role_required
│   │   └── helpers.py        # slugify(), ensure_unique_slug(), save_uploaded_image()
│   ├── templates/
│   │   ├── base.html         # Master layout (navbar + footer + flash messages)
│   │   ├── _navbar.html, _footer.html, _course_card.html, _pagination.html
│   │   ├── auth/, main/, courses/, profile/, instructor/, admin/, errors/
│   └── static/
│       ├── css/main.css      # Whole design system in ONE file (tokens at the top)
│       ├── js/main.js        # ~30 lines: mobile nav, flash auto-dismiss, confirm-delete
│       ├── uploads/          # User-uploaded avatars + course covers
│       └── images/
```

## Run / dev

```bash
# 1. Setup
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# 2. Seed demo data (creates tables + sample users/courses)
python seed.py            # or `python seed.py --reset` to wipe first

# 3. Run
python run.py             # http://localhost:5000
```

**Demo accounts** (created by `seed.py`):
| Role       | Email                          | Password    |
|------------|--------------------------------|-------------|
| Admin      | admin@learnova.edu             | admin123    |
| Instructor | max.ivanov@learnova.edu        | password123 |
| Student    | alex.student@gmail.com         | password123 |

## Domain model

```
User (admin | instructor | student)
  ├─ courses_taught → Course        (instructor only)
  ├─ enrollments    → Enrollment    (student only, in practice)
  └─ reviews        → Review

Category (1) ─── (N) Course (N) ─── (1) Instructor (User)
                       │
                       └─ lessons → Lesson (ordered, has video_url + content)

Enrollment (User × Course, unique) ─── lesson_progress → LessonProgress
                                                              │
                                                              └─ lesson_id
Review (User × Course, unique, 1–5 stars)
```

Key invariants:
- `Enrollment` has `UniqueConstraint(user_id, course_id)` — a user can't enroll twice.
- `LessonProgress` has `UniqueConstraint(enrollment_id, lesson_id)`.
- `Review` has `UniqueConstraint(user_id, course_id)`.
- `Course.slug` is unique and auto-generated from title via `slugify()` + `ensure_unique_slug()`.
- `Course.is_published=False` hides the course from catalog/detail unless viewer is admin or owning instructor.

## Authorization model

Decorators live in `app/utils/decorators.py`:
- `@login_required` (from Flask-Login) — any authenticated user
- `@instructor_required` — accepts instructor OR admin
- `@admin_required` — admin only
- `role_required(*roles)` — generic builder

**Always use the decorators**; don't inline role checks in routes.

Instructor routes also verify ownership: `_owned_course_or_404(course_id)` returns 403 if the requesting instructor doesn't own the course (admins bypass).

## Design system

All styling lives in `app/static/css/main.css`. **Do not add a second CSS file.** Design tokens at the top of the file:
- Brand palette: `--brand-50` to `--brand-700` (purple), `--accent-pink`, `--accent-amber`, etc.
- Gradient hero: `var(--gradient-hero)` — purple → magenta → pink (used in CTAs, brand mark, auth-side, gradient text)
- Radii: `--radius-sm/-/lg/-xl` (8 / 14 / 22 / 32)
- Typography: `--font-body` (Inter), `--font-display` (Sora)

Reusable component classes:
- `.btn` + modifiers (`-primary`, `-gradient`, `-ghost`, `-outline`, `-danger`, `-sm`, `-lg`, `-block`)
- `.card`, `.card-hover`, `.card-flat`
- `.course-card` (rich) — used via `_course_card.html` partial
- `.dash` + `.dash-sidebar` + `.dash-main` — dashboard layout shared by profile/instructor/admin
- `.stats-grid` + `.stat-card`
- `.table-wrap` + `.table`
- `.chip` + `chip-success/-warning/-danger/-neutral`
- `.alert` + variants (rendered by `base.html` from Flask flash messages)

When adding new UI: prefer composing existing classes over writing new CSS. If you must add styles, put them in `main.css` next to the related section and reuse the design tokens.

## Templates pattern

- `base.html` provides navbar, flash messages container, footer
- Auth pages override `{% block footer %}{% endblock %}` to suppress the footer (full-bleed split layout)
- Dashboard pages extend `profile/_layout.html` (NOT `base.html`) — that template provides the sidebar nav and is shared across profile/instructor/admin (sidebar shows extra sections based on `current_user.role`)
- The lesson viewer (`courses/learn.html`) suppresses footer for an immersive layout
- Use the `_course_card.html` partial wherever you list courses
- Use `_pagination.html` partial after any `paginate()`-driven list

## Forms

- All forms are Flask-WTF (CSRF enforced globally via `csrf.init_app(app)`)
- Forms live next to their blueprint (e.g. `app/auth/forms.py`)
- Render labels + fields + per-field errors manually for design control (see existing templates)
- `data-confirm="..."` attribute on a `<form>` triggers a JS confirm dialog (handled by `main.js`)

## Common tasks

**Add a new course field:**
1. Add the column to `app/models/course.py`
2. Add the field to `app/instructor/forms.py:CourseForm`
3. Render it in `app/templates/instructor/course_form.html`
4. (If displayed publicly) render it in `app/templates/courses/detail.html`
5. Delete `instance/learnova.db` and run `python seed.py --reset` (no migrations configured for SQLite dev DB; the app does `db.create_all()` on startup)

**Add a new blueprint:**
1. Create `app/<name>/__init__.py` with `Blueprint(...)` and `from app.<name> import routes`
2. Create `routes.py` (and `forms.py` if needed)
3. Register in `app/__init__.py:create_app()` with `url_prefix`
4. Add templates under `app/templates/<name>/`
5. If it's a dashboard area, extend `profile/_layout.html` and add a sidebar link in that file

**Add a navbar link visible only to a role:**
Edit `app/templates/_navbar.html` and wrap with `{% if current_user.is_authenticated and current_user.is_admin %}`.

## Things to AVOID

- ❌ Adding Bootstrap, Tailwind, or any second CSS framework — the design system is already complete
- ❌ Inline `<style>` blocks for anything reusable — extend `main.css` instead
- ❌ Writing migrations for trivial dev-only schema changes — drop the DB and re-seed
- ❌ Skipping CSRF on POST forms — every POST form must include `{{ form.hidden_tag() }}` or `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`
- ❌ Hardcoded role strings (`"admin"`) in routes — use `UserRole.ADMIN.value` or the decorators
- ❌ Mutating `course.slug` directly — always go through `ensure_unique_slug(Course, slugify(...))`
- ❌ Storing plaintext passwords or comparing passwords without `check_password()`

## Things to keep doing

- ✅ Use the existing flash categories: `success`, `error`, `info`, `warning` (CSS already styles them)
- ✅ Return `redirect(url_for(...))` after POST (Post/Redirect/Get)
- ✅ Use `first_or_404()` / `get_or_404()` for lookups in routes
- ✅ Keep route functions thin: validate → mutate → flash → redirect
- ✅ Prefer Russian copy for user-facing strings (the platform is Russian-speaking)

## Known limitations / future work

- No payment integration (price field exists but enroll is free in code)
- No email verification on registration
- No file storage abstraction — uploads are local-filesystem only (won't survive container restarts)
- No background task queue (all work is request-bound)
- No tests yet — when adding tests, use pytest + a separate SQLite test config
