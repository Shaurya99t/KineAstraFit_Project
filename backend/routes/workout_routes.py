"""
Workout logging and progress routes.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import User, UserHistory, WorkoutLog
from schemas import WorkoutLogCreate, WorkoutLogResponse, WorkoutProgressResponse
from services.profile_service import get_profile_or_404, sync_adherence_metrics, sync_profile_defaults
from services.workout_service import (
    build_calories_progress,
    build_weekly_consistency,
    build_weight_progress,
    calculate_fatigue,
    calculate_streak_days,
    calculate_workout_intensity,
    generate_daily_plan,
    generate_weekly_plan,
    get_completion_rate,
)

router = APIRouter(tags=["Workouts"])


@router.post("/workout-log", response_model=WorkoutLogResponse)
async def create_workout_log(
    log_data: WorkoutLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    log = WorkoutLog(
        user_id=current_user.id,
        exercise_name=log_data.exercise_name,
        sets=log_data.sets,
        reps=log_data.reps,
        weight=log_data.weight,
        date=log_data.date,
        intensity=calculate_workout_intensity(log_data.sets, log_data.reps, log_data.weight),
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    profile = sync_profile_defaults(get_profile_or_404(db, current_user.id), current_user, db)
    all_logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id)
        .order_by(WorkoutLog.date.asc(), WorkoutLog.id.asc())
        .all()
    )
    profile.last_active_date = log.date
    sync_adherence_metrics(profile, all_logs, db)

    return log


@router.get("/workout-log", response_model=list[WorkoutLogResponse])
async def get_workout_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id)
        .order_by(WorkoutLog.date.desc(), WorkoutLog.id.desc())
        .limit(100)
        .all()
    )


@router.get("/workout-progress", response_model=WorkoutProgressResponse)
async def get_workout_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = sync_profile_defaults(get_profile_or_404(db, current_user.id), current_user, db)
    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id)
        .order_by(WorkoutLog.date.asc(), WorkoutLog.id.asc())
        .all()
    )
    history = (
        db.query(UserHistory)
        .filter(UserHistory.user_id == current_user.id)
        .order_by(UserHistory.log_date.asc(), UserHistory.id.asc())
        .all()
    )

    profile = sync_adherence_metrics(profile, logs, db)
    fatigue = calculate_fatigue(profile, logs)
    return WorkoutProgressResponse(
        fatigue=fatigue,
        completion_rate=get_completion_rate(profile),
        streak_days=calculate_streak_days(logs),
        completed_workouts=profile.completed_workouts or 0,
        skipped_workouts=profile.skipped_workouts or 0,
        daily_plan=generate_daily_plan(profile, history, fatigue),
        weekly_plan=generate_weekly_plan(profile, fatigue),
        weight_progress=build_weight_progress(history),
        weekly_consistency=build_weekly_consistency(logs),
        calories_progress=build_calories_progress(history),
    )


@router.get("/workout-progression")
async def get_workout_progression(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id)
        .order_by(WorkoutLog.date.desc(), WorkoutLog.id.desc())
        .limit(50)
        .all()
    )
    latest_by_exercise = {}
    for log in logs:
        name = getattr(log, "exercise", None) or getattr(log, "workout_type", None) or "Workout"
        if name not in latest_by_exercise:
            weight = getattr(log, "weight", 0) or 0
            reps = getattr(log, "reps", 0) or 0
            sets = getattr(log, "sets", 0) or 0
            next_weight = round(weight + 2.5, 1) if reps >= 10 and weight > 0 else weight
            suggestion = (
                f"Increase to {next_weight} kg for 8-10 reps"
                if next_weight > weight
                else "Aim for +1-2 reps with clean form before increasing weight"
            )
            latest_by_exercise[name] = {
                "exercise": name,
                "last_weight": weight,
                "last_reps": reps,
                "last_sets": sets,
                "suggestion": suggestion,
            }
    return {"progressions": list(latest_by_exercise.values())}


@router.get("/progress-report")
async def get_progress_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = sync_profile_defaults(get_profile_or_404(db, current_user.id), current_user, db)
    logs = db.query(WorkoutLog).filter(WorkoutLog.user_id == current_user.id).all()
    completed = profile.completed_workouts or len(logs)
    skipped = profile.skipped_workouts or 0
    streak = calculate_streak_days(logs)
    return {
        "completed_workouts": completed,
        "skipped_workouts": skipped,
        "streak_days": streak,
        "summary": (
            f"You have logged {completed} workouts with a {streak}-day streak "
            f"and {skipped} missed sessions. "
            + ("Keep building consistency!" if completed > 0 else "Log your first workout to unlock trend insights.")
        ),
    }
