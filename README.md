# Freelance-Hub

Freelance-Hub is a full-stack freelance marketplace connecting clients with freelancers. It supports job and service listings, proposals, orders, deliveries, revisions, disputes, reviews, saved listings, wallet transactions, real-time chat, notifications, profile verification, and an administrator portal.

## Technology

- React 19 and Vite frontend
- Tailwind CSS
- Node.js and Express REST API
- MongoDB
- Socket.io real-time chat
- Django 5+ server-side application
- SQLite
- Google OAuth
- JWT authentication
- Stripe, Cloudinary, SendGrid/Nodemailer, and Google AI integration hooks

## Structure

- `client/` - React frontend
- `server/` - Express API and Socket.io server
- `accounts/`, `marketplace/`, `chat/` - Django applications
- `templates/` and `static/` - Django templates and assets
- `Freelance_Hub_SRS.docx` - software requirements specification

## Django setup

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Set `DJANGO_SECRET_KEY` in the environment before production deployment.

## Express setup

```bash
cd server
npm install
npm start
```

Configure the required variables in `server/.env`. This file is intentionally ignored by Git.
