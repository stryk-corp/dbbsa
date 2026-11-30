# DBBSA / Neural Village

Django application for DBBSA admissions and student, instructor, parent, and school administration portals.

## Local development

Create a virtual environment, install dependencies, and configure `.env`:

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The local default database is SQLite. Set `DJANGO_SECRET_KEY`, `DEBUG=False`, and `DATABASE_URL` before running production checks.

## Render deployment

The included `render.yaml` provisions a Render PostgreSQL database and Docker web service. Render uses the Python version in `.python-version`; the Docker image uses the same Python 3.12 runtime. Render supplies `DATABASE_URL` automatically. To use Supabase instead, set `SUPABASE_DATABASE_URL` in the Render web service environment; it takes precedence over Render's `DATABASE_URL` and requires SSL. The Render database remains available as a fallback.

For a new, empty Supabase database:

1. Create a Supabase project and open **Connect** in its dashboard.
2. Select the **Session pooler** connection string and copy its URI. Do not use the transaction pooler for this Django deployment.
3. In Render, open the web service's **Environment** settings and add `SUPABASE_DATABASE_URL` with that URI. Keep the URI private.
4. To create a Django admin account on the new database, add `DEPLOY_SUPERUSER_USERNAME` and `DEPLOY_SUPERUSER_PASSWORD` (and optionally `DEPLOY_SUPERUSER_EMAIL`) in Render's environment settings.
5. Redeploy. The startup script applies Django migrations; the configured superuser is created if it does not already exist.

This switches the app to an empty database; it does not copy users or records from the Render database.

Required or recommended environment variables:

- `DJANGO_SECRET_KEY`: generated for new deployments; replace with a stable secret if recreating the service.
- `DEBUG=False`
- `ALLOWED_HOSTS`: service and public domains
- `BASE_PUBLIC_URL`: public HTTPS origin used in payment redirects
- `PAYSTACK_SECRET_KEY` and `PAYSTACK_PUBLIC_KEY`: live payment credentials
- `DEFAULT_FROM_EMAIL`, `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, and `EMAIL_HOST_PASSWORD`: outbound email
- `DEPLOY_SUPERUSER_USERNAME`, `DEPLOY_SUPERUSER_PASSWORD`, and `DEPLOY_SUPERUSER_EMAIL`: optional one-time administrator bootstrap

After deployment, verify:

```powershell
python manage.py check --deploy
python manage.py migrate --check
```

## Admin and course setup

- Sign in as a Django superuser at `/admin/`, or open the command centre at `/system-admin/`.
- In **Roles & school access**, link each school administrator profile to its school. School administrators only see their assigned school's cohorts, onboarding applications, and hardware; the global Django admin is superuser-only.
- Create and publish learning content under **Modules**.
- Create a **Cohort**, select its school, track, instructor, dates, capacity, and assigned modules, then save it as active.
- Student applications collect school, date of birth, and learning track. Approving a complete student application creates the student's portal profile. The student can sign in and join an available matching cohort from **Courses**.

The application and cohort migrations run during deployment; no manual SQL is required.
