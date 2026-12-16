# KineAstraFit AI

A full-stack, personalized AI fitness & nutrition web application built with **FastAPI**, **PostgreSQL / SQLite**, **React (Vite + Tailwind CSS)**, and **multi-provider AI fallback** (Groq, Google Gemini, OpenRouter).

## Live Deployment
- **Frontend (Vercel)**: https://kineastrafit-ai.vercel.app/
- **Backend (Render)**: https://kineastrafit-app.onrender.com

## Implemented Features
- **Authentication**: JWT-secured `/signup` and `/login` with bcrypt password hashing.
- **Guided Onboarding & Profile**: Quick setup for fitness goal, weight, height, age, and diet preference.
- **Dashboard**: Macro progress rings (Calories, Protein, Workouts), weekly overview charts, quick actions, and history records.
- **Workout Logger & Rest Timer**: Exercise flow, weight/rep logging, weekly progress tracking, and interactive 30s/60s/90s rest timer.
- **Nutrition Planner**: BMR/TDEE calculation with safe calorie floors, macro targets, food search, and meal logging.
- **AI Fitness Coach**: Context-aware coaching with automatic multi-provider fallback (`GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`) and safety guardrails for injuries and extreme deficits.

## Tech Stack
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL (`psycopg2-binary`) / SQLite, Passlib (bcrypt), Python-JOSE (JWT)
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Framer Motion, Lucide Icons, Axios
- **Hosting**: Render (Backend + Free PostgreSQL) & Vercel (Frontend)

## Local Setup

### 1. Backend
```powershell
cd backend
pip install -r requirements.txt
copy .env.example .env   # Add GROQ_API_KEY / GEMINI_API_KEY / OPENROUTER_API_KEY
uvicorn app:app --reload --port 8000
```

### 2. Frontend
```powershell
cd frontend
npm install
$env:VITE_API_URL="http://localhost:8000"
npm run dev -- --port 5173
```

## Environment Variables (`backend/.env`)
- `DATABASE_URL` — PostgreSQL connection string (or `sqlite:///./fitness_v2.db` for local dev)
- `SECRET_KEY` — JWT signing secret
- `GROQ_API_KEY` — (Optional) Groq API key
- `GEMINI_API_KEY` — (Optional) Google Gemini API key
- `OPENROUTER_API_KEY` — (Optional) OpenRouter API key
