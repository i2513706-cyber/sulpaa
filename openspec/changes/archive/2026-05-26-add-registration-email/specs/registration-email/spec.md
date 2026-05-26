## ADDED Requirements

### Requirement: Send welcome email on registration
The system SHALL send a welcome email to the user's registered email address immediately after a successful registration INSERT into the `usuarios` table. The email SHALL include the user's first name, a welcome message, and a link to the site homepage.

#### Scenario: Successful welcome email delivery
- **WHEN** a new user completes registration with a valid email address
- **THEN** the system sends an email to that address with subject "¡Bienvenido a Sulpa!" containing the user's name and a link to `https://sulpa.alwaysdata.net`

#### Scenario: Email delivery failure does not block registration
- **WHEN** the email service is unreachable or SMTP authentication fails
- **THEN** the registration SHALL still succeed, the user SHALL be redirected to `/login`, and the error SHALL be logged

#### Scenario: Email contains correct user details
- **WHEN** user registers with name "Juan", email "juan@example.com"
- **THEN** the email body SHALL include "Juan" in the greeting and be addressed to "juan@example.com"
