# Help Desk

A ticketing system: users raise tickets, support agents pick them up and resolve them.

**Stack:** Django, HTMX, Bootstrap, PostgreSQL (Neon), with SQLite as a local fallback.


**Live demo:** https://helpdesk-7hx4.onrender.com/

Demo logins: `demo_user` or `demo_agent`, password `demo-pass-123`.
The first load may take about a minute while the free server wakes up.

## Screenshots

### Landing page
![Landing page](screenshots/home.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Ticket page
![Ticket page](screenshots/ticket.png)

### Dark mode
![Dashboard in dark mode](screenshots/dark_mode.png)

## Features
- Sign up and log in
- Users see only their own tickets; agents see all
- Agents pick up and resolve tickets (two agents cannot claim the same one)
- Replies on each ticket
- Live search and status filter
- Django admin for administrators

## Run it

    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    # edit .env: set SECRET_KEY, and DATABASE_URL for Neon
    python manage.py makemigrations tickets
    python manage.py migrate
    python manage.py seed
    python manage.py runserver

Open http://127.0.0.1:8000



## Tests

    python manage.py test
