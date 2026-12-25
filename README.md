# Hatbazar: Single Vendor Ecommerce (Django + SSLCommerz)

## Features
Registration with mandatory email verification, Google login, product list with search and pagination, cart, checkout, SSLCommerz sandbox payment with server-side validation, user dashboard, Django Admin for products and orders.

## Run (Windows PowerShell)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    python manage.py migrate
    python manage.py seed
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000 (admin: /admin/).

## Setup
- Email: without SMTP settings the verification link prints in the terminal. For real mail use a Gmail App Password in `.env`.
- Google: create an OAuth Web client, add redirect URI `http://127.0.0.1:8000/accounts/google/login/callback/`, put ID and secret in `.env`.
- SSLCommerz: register a sandbox store at developer.sslcommerz.com and put the credentials in `.env`. IPN needs a public URL.
