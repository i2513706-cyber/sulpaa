## Context

Sulpa is a Flask-based e-commerce application using MySQL on Always Data. User registration currently inserts user data into the `usuarios` table and redirects to `/login` — no email is sent. There is no email functionality in the project yet. Gmail SMTP will be used to send welcome emails, requiring an App Password for authentication.

## Goals / Non-Goals

**Goals:**
- Send a welcome email to the user after successful registration
- Include user's name, email, and a link to the site in the email body
- Store SMTP credentials securely via environment variables
- Fail gracefully: registration succeeds even if email delivery fails
- Use Flask-Mail as the email library for Flask integration

**Non-Goals:**
- Email queue or background job system (emails sent synchronously for now)
- Multiple email templates beyond the welcome email
- Email tracking, opens, or analytics
- Password reset or transactional emails beyond registration

## Decisions

- **Flask-Mail over raw smtplib**: Flask-Mail provides clean Flask integration, config via `app.config`, and template rendering support. It is the standard choice for Flask email.
- **Gmail SMTP with App Password**: Using Gmail's SMTP (smtp.gmail.com:587, TLS) with an App Password avoids storing the primary account password in code/config.
- **Environment variables via `.env`**: SMTP credentials (email, password) stored in a `.env` file loaded with `python-dotenv`. This keeps secrets out of version control.
- **Try/except around email sending**: Registration `INSERT` succeeds first; email is attempted after. If email fails, the registration is not rolled back — the user still gets access.
- **HTML email template**: Use Jinja2 to render `templates/emails/bienvenida.html` with user data and site URL, keeping the design consistent with the rest of the app.

## Risks / Trade-offs

- **Synchronous email blocks the HTTP response** → For now acceptable at low traffic. Can be moved to a background thread or Celery later if needed.
- **Gmail SMTP rate limits** → Gmail limits ~500 emails/day. Fine for early stage. Monitor as users grow.
- **`.env` file not in version control** → Must document setup steps so new devs know to create it.
- **Email delivery failures are silent** → Logged but not shown to user. Consider admin notification if failure rate grows.
