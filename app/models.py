from datetime import date

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates

from app import db

# The muscle groups the database is allowed to store.
MUSCLE_GROUPS = ("Chest", "Back", "Legs", "Arms", "Core", "Cardio")


class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    workout_date = db.Column(db.Date, nullable=False, default=date.today)
    duration_minutes = db.Column(db.Integer, nullable=False)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )

    # Table constraint: duration must be a positive number.
    __table_args__ = (
        CheckConstraint("duration_minutes > 0",
                        name="check_workout_duration_positive"),
    )

    # Model validation 1: name cannot be empty.
    @validates("name")
    def validate_name(self, key, value):
        if value is None or value.strip() == "":
            raise ValueError("Workout name cannot be empty.")
        if len(value.strip()) > 80:
            raise ValueError("Workout name must be 80 characters or less.")
        return value.strip()

    # Model validation 2: duration must be sensible.
    @validates("duration_minutes")
    def validate_duration(self, key, value):
        if value is None or value <= 0:
            raise ValueError("Workout duration must be more than 0 minutes.")
        if value > 300:
            raise ValueError("Workout duration cannot be more than 300 minutes.")
        return value

    def __repr__(self):
        return f"<Workout {self.id} {self.name}>"


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    # unique=True is a table constraint: no two exercises share a name.
    name = db.Column(db.String(80), nullable=False, unique=True)
    muscle_group = db.Column(db.String(30), nullable=False)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )

    # Table constraint: only these muscle groups are allowed.
    __table_args__ = (
        CheckConstraint(
            "muscle_group IN ('Chest', 'Back', 'Legs', 'Arms', 'Core', 'Cardio')",
            name="check_exercise_muscle_group",
        ),
    )

    # Model validation 1: name must be real text.
    @validates("name")
    def validate_name(self, key, value):
        if value is None or value.strip() == "":
            raise ValueError("Exercise name cannot be empty.")
        if len(value.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters.")
        return value.strip()

    # Model validation 2: muscle group must be in our list.
    @validates("muscle_group")
    def validate_muscle_group(self, key, value):
        if value not in MUSCLE_GROUPS:
            raise ValueError(
                "Muscle group must be one of: " + ", ".join(MUSCLE_GROUPS)
            )
        return value

    def __repr__(self):
        return f"<Exercise {self.id} {self.name}>"


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    # Optional, because cardio is tracked by time, not reps.
    duration_seconds = db.Column(db.Integer, nullable=True)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # Table constraints:
    # 1. same exercise cannot be added twice to same workout
    # 2. sets must be positive
    # 3. reps must be positive
    __table_args__ = (
        UniqueConstraint("workout_id", "exercise_id",
                         name="unique_exercise_per_workout"),
        CheckConstraint("sets > 0", name="check_sets_positive"),
        CheckConstraint("reps > 0", name="check_reps_positive"),
    )

    # Model validation 1: sets and reps must be sensible numbers.
    @validates("sets", "reps")
    def validate_sets_and_reps(self, key, value):
        if value is None or value <= 0:
            raise ValueError(f"{key} must be more than 0.")
        if value > 100:
            raise ValueError(f"{key} cannot be more than 100.")
        return value

    # Model validation 2: duration cannot be negative.
    @validates("duration_seconds")
    def validate_duration_seconds(self, key, value):
        if value is not None and value < 0:
            raise ValueError("Duration in seconds cannot be negative.")
        return value

    def __repr__(self):
        return f"<WorkoutExercise workout={self.workout_id} exercise={self.exercise_id}>"