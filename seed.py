from datetime import date

from app import create_app, db
from app.models import Exercise, Workout, WorkoutExercise

app = create_app()

with app.app_context():
    # Empty the tables first so this file can be run many times safely.
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    # ---- Exercises ----
    push_ups = Exercise(name="Push Ups", muscle_group="Chest")
    pull_ups = Exercise(name="Pull Ups", muscle_group="Back")
    squats = Exercise(name="Squats", muscle_group="Legs")
    plank = Exercise(name="Plank", muscle_group="Core")
    jumping_jacks = Exercise(name="Jumping Jacks", muscle_group="Cardio")

    db.session.add_all([push_ups, pull_ups, squats, plank, jumping_jacks])
    db.session.commit()

    # ---- Workouts ----
    monday_workout = Workout(
        name="Monday Strength",
        workout_date=date(2026, 1, 12),
        duration_minutes=45,
    )
    friday_workout = Workout(
        name="Friday Cardio Mix",
        workout_date=date(2026, 1, 16),
        duration_minutes=30,
    )

    db.session.add_all([monday_workout, friday_workout])
    db.session.commit()

    # ---- Connect exercises to workouts ----
    links = [
        WorkoutExercise(workout_id=monday_workout.id, exercise_id=push_ups.id,
                        sets=3, reps=12),
        WorkoutExercise(workout_id=monday_workout.id, exercise_id=pull_ups.id,
                        sets=3, reps=8),
        WorkoutExercise(workout_id=monday_workout.id, exercise_id=squats.id,
                        sets=4, reps=10),
        WorkoutExercise(workout_id=friday_workout.id, exercise_id=jumping_jacks.id,
                        sets=5, reps=20),
        WorkoutExercise(workout_id=friday_workout.id, exercise_id=plank.id,
                        sets=3, reps=1, duration_seconds=60),
    ]

    db.session.add_all(links)
    db.session.commit()

    print("Seed data added.")
    print(f"Workouts: {Workout.query.count()}")
    print(f"Exercises: {Exercise.query.count()}")
    print(f"Workout exercises: {WorkoutExercise.query.count()}")