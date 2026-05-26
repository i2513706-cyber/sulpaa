## 1. Setup & Dependencies

- [x] 1.1 Install `Flask-Mail` and `python-dotenv` via pip and update requirements.txt
- [x] 1.2 Create `.env` file with SMTP credentials (MAIL_USERNAME, MAIL_PASSWORD, MAIL_DEFAULT_SENDER)
- [x] 1.3 Create `.env.example` documenting required env vars (without real secrets)

## 2. Email Utility Module

- [x] 2.1 Create `email_utils.py` with Flask-Mail initialization and `send_welcome_email(recipient, name)` function
- [x] 2.2 Configure Flask-Mail in `email_utils.py` using `app.config` (MAIL_SERVER, MAIL_PORT, MAIL_USE_TLS, MAIL_USERNAME, MAIL_PASSWORD, MAIL_DEFAULT_SENDER)

## 3. Email Template

- [x] 3.1 Create `templates/emails/bienvenida.html` with welcome message, user name, and HTML styling consistent with the site

## 4. Modify Registration Route

- [x] 4.1 Import and initialize email utility in `app.py`
- [x] 4.2 Load `.env` file at app startup
- [x] 4.3 After successful INSERT in `registro()`, call `send_welcome_email(correo, nombre)` inside a try/except block
- [x] 4.4 Log any email errors without breaking the registration flow

## 5. Verify

- [x] 5.1 Run the app and register a test user; confirm email arrives at the registered address
- [x] 5.2 Temporarily use invalid SMTP credentials to verify registration still succeeds on delivery failure
