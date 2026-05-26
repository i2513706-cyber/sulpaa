## Why

When a user registers on the Sulpa virtual store, the system only redirects to login — there is no welcome email. This misses the opportunity to engage new users, confirm their registration, and drive them back to the site.

## What Changes

- Add automated welcome email sent to the user's registered Gmail upon successful registration
- Include user details (name, email) and a link back to the site in the email
- Store Gmail SMTP configuration securely (environment variables or config file)
- Create a reusable email utility module
- Add `Flask-Mail` dependency to requirements.txt
- Modify the `registro()` route in `app.py` to trigger the email after DB insert

## Capabilities

### New Capabilities
- `registration-email`: Send a welcome email with user details and site link when a new user registers

### Modified Capabilities
*(None — no existing specs to modify)*

## Impact

- **app.py**: Add email sending call in the `registro()` route after successful user insert
- **New file `email_utils.py`**: Encapsulate email configuration and sending logic
- **New file `templates/emails/bienvenida.html`**: HTML email template for the welcome message
- **requirements.txt**: Add `Flask-Mail`
- **.env or config**: Store Gmail SMTP credentials (host, port, user, password)
