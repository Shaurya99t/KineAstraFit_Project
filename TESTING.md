# Testing Guide

## Backend (`pytest`)
```powershell
python -m pytest backend/tests/test_api.py -v
```
Covers:
- `/health`
- `/signup`, `/login`, invalid credentials, and `401` unauthorized access
- User isolation (`/profile` between two separate users)
- `/nutrition-plan` safe calorie floor (`>= 1200`)
- `/workout-log`, `/workout-progress`, `/workout-progression`, `/progress-report`
- `/chat` fallback response

## Frontend (`vite build`)
```powershell
cd frontend
npm run build
```

## CI
GitHub Actions workflow at `.github/workflows/ci.yml` runs both `pytest` and `npm run build` on pushes to `main` or `dev/**` and on pull requests.
