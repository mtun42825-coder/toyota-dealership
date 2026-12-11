# Northstar Motors — Toyota marketplace starter

A functional Django dealership marketplace for an independent Toyota-focused business. The project uses Django templates, Django authentication and ORM, SQLite for local development, PostgreSQL-ready settings, Bootstrap 5, local uploaded vehicle photography, and the Django admin.

**Branding note:** Northstar Motors is a customizable example business identity. This is not an official Toyota corporate website or an authorized Toyota dealership. Update the business name and contact details in the staff admin before publishing.

## Included workflows

- Database-backed vehicle inventory with keyword search, filters, sorting and pagination.
- Individual vehicle pages, image galleries, specifications, related listings and inquiry/test-drive calls to action.
- Customer registration, sign-in/out, profile editing, password change, saved vehicles, session-based comparison (up to three cars), and account history.
- Test-drive requests (login required) with past-date validation and staff status management.
- Vehicle and general enquiries with staff status management.
- Staff-only dashboard with live inventory/customer/booking/inquiry counts. Vehicle, customer profile, FAQ, testimonial, dealership settings, booking and inquiry CRUD is available through Django admin.
- Installment estimate calculator, contact form and configurable map/contact details.
- Automated tests for the principal customer and staff paths.

## Requirements

- Python 3.10 or newer (tested with Python 3.12)
- Internet connection to load the Bootstrap 5 / Bootstrap Icons CDN and Google Fonts in the default templates. The app’s custom CSS, JavaScript, and vehicle images are local.

## Run locally

From this directory:

```bash
python3 -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_dealership
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Staff dashboard: sign in with a staff account and visit `/staff/`. Django content administration: `/django-admin/`.

The seed command is idempotent and creates a sample inventory for common Toyota models and starter FAQs. Its sample prices/specifications are illustrative and must be verified or replaced before publishing. The five supplied vehicle photos are reused for some sample listings; replace them with accurate, authorized images for real inventory. The command prints this reminder each time it runs. It intentionally does **not** create fictitious customer testimonials.

## Configure the dealership

Open `/django-admin/` as a superuser. In **Dealership settings**, change the sample business name, tagline, hero text, currency code/symbol, address, phone, email, hours, map query, and social URLs. Add verified testimonials and update FAQs. Add/edit/remove vehicles from **Vehicles**; vehicle gallery images can be managed inline. Use the vehicle feature selector to manage equipment. Mark featured vehicles from the listing or edit page. Update availability to Available, Reserved, or Sold.

Customers can manage their own profile, but cannot access `/staff/` or `/django-admin/`. Grant staff access only to trusted dealership personnel. The stock Django admin uses Django’s built-in permission checks.

## Environment variables

Copy `.env.example` to `.env`; project settings load it automatically through `python-dotenv`. Shell and platform environment variables take precedence. Do not commit real secrets. `DJANGO_DEBUG` should be `False` in production, with a unique `DJANGO_SECRET_KEY` and restricted `DJANGO_ALLOWED_HOSTS`.

To use PostgreSQL, set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and optionally `POSTGRES_PORT`. Without `POSTGRES_DB`, SQLite is used. PostgreSQL is supported via psycopg 3.

## Tests and checks

```bash
python manage.py check
python manage.py test
```

The project includes CSRF middleware, Django’s password hashing and password validators, staff access controls, server-side form validation, and image extension/size validation. Keep Django and dependencies patched, configure HTTPS, review uploaded-media serving and backups, and test restore procedures for a real production deployment.

## Production deployment checklist

1. Use a supported PostgreSQL service and configure the `POSTGRES_*` environment variables.
2. Set a strong secret in `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and the actual hostname in `DJANGO_ALLOWED_HOSTS`.
3. Set `SECURE_SSL_REDIRECT=True`; terminate TLS at the platform proxy and configure any proxy-related security settings appropriately.
4. Run `python manage.py migrate` and `python manage.py collectstatic --noinput` as release steps; run `python manage.py seed_dealership` only if sample listings are wanted.
5. Use a production WSGI/ASGI server, persistent media/object storage for uploads, HTTPS, monitored email delivery, database backups, logging, and a restore plan. Do not use Django’s `runserver` in production.
6. Replace sample contact data, example prices/specifications, and reused sample photos; get authorization for all brand assets and vehicle photography.
7. Review privacy notices, consent, retention, consumer/finance disclosures, and local Myanmar legal requirements with qualified advisers before accepting real customer data.

This repository is a tested application starter, not a substitute for production infrastructure, operational hardening, or legal review.
