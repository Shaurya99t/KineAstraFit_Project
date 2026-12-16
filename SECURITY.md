# Security Policy

## Implemented Controls
- **JWT Secret**: `backend/auth.py` uses `SECRET_KEY` from environment variables, with a per-process random fallback in local development (`secrets.token_urlsafe(32)`) instead of a hardcoded string.
- **Password Hashing**: `bcrypt` via `passlib`.
- **Email Normalization**: Emails are trimmed and lowercased during authentication.
- **User Isolation**: All profile, workout, nutrition, and chat endpoints scope queries to `current_user.id`.
- **Database Privacy**: `*.db`, `*.sqlite`, and `*.sqlite3` are excluded in `.gitignore`.
- **Nutrition Safety**: `nutrition_service.py` enforces a `1200 kcal` minimum floor; `groq_client.py` includes injury and medical-advice guardrails.
