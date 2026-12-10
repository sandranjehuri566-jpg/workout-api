from flask import jsonify, request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Exercise, Workout, WorkoutExercise
from app.schemas import ExerciseSchema, WorkoutExerciseSchema, WorkoutSchema

# One schema object for each thing we need to convert.
exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_exercise_schema = WorkoutExerciseSchema()


def register_routes(app):
    """Add every API route to the Flask app."""

    # ---------------- Workouts ----------------

    @app.route("/workouts", methods=["GET"])
    def get_all_workouts():
        workouts = Workout.query.all()
        return jsonify(workouts_schema.dump(workouts)), 200

    @app.route("/workouts/<int:workout_id>", methods=["GET"])
    def get_one_workout(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found"}), 404
        return jsonify(workout_schema.dump(workout)), 200

    @app.route("/workouts", methods=["POST"])
    def create_workout():
        data = request.get_json(silent=True) or {}

        try:
            clean_data = workout_schema.load(data)
        except ValidationError as errors:
            return jsonify({"errors": errors.messages}), 400

        try:
            new_workout = Workout(
                name=clean_data["name"],
                workout_date=clean_data["workout_date"],
                duration_minutes=clean_data["duration_minutes"],
            )
            db.session.add(new_workout)
            db.session.commit()
        except ValueError as error:
            db.session.rollback()
            return jsonify({"error": str(error)}), 400
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Database rejected this workout."}), 400

        return jsonify(workout_schema.dump(new_workout)), 201

    @app.route("/workouts/<int:workout_id>", methods=["DELETE"])
    def delete_workout(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found"}), 404

        db.session.delete(workout)
        db.session.commit()
        return jsonify({"message": "Workout deleted"}), 200

    # ---------------- Exercises ----------------

    @app.route("/exercises", methods=["GET"])
    def get_all_exercises():
        exercises = Exercise.query.all()
        return jsonify(exercises_schema.dump(exercises)), 200

    @app.route("/exercises/<int:exercise_id>", methods=["GET"])
    def get_one_exercise(exercise_id):
        exercise = db.session.get(Exercise, exercise_id)
        if exercise is None:
            return jsonify({"error": "Exercise not found"}), 404
        return jsonify(exercise_schema.dump(exercise)), 200

    @app.route("/exercises", methods=["POST"])
    def create_exercise():
        data = request.get_json(silent=True) or {}

        try:
            clean_data = exercise_schema.load(data)
        except ValidationError as errors:
            return jsonify({"errors": errors.messages}), 400

        # strip the name so "Push Ups" and "Push Ups " are treated as the same
        clean_name = clean_data["name"].strip()

        same_name = Exercise.query.filter_by(name=clean_name).first()
        if same_name is not None:
            return jsonify({"error": "An exercise with that name already exists"}), 400

        try:
            new_exercise = Exercise(
                name=clean_name,
                muscle_group=clean_data["muscle_group"],
            )
            db.session.add(new_exercise)
            db.session.commit()
        except ValueError as error:
            db.session.rollback()
            return jsonify({"error": str(error)}), 400
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "That exercise name is already taken."}), 400

        return jsonify(exercise_schema.dump(new_exercise)), 201

    @app.route("/exercises/<int:exercise_id>", methods=["DELETE"])
    def delete_exercise(exercise_id):
        exercise = db.session.get(Exercise, exercise_id)
        if exercise is None:
            return jsonify({"error": "Exercise not found"}), 404

        db.session.delete(exercise)
        db.session.commit()
        return jsonify({"message": "Exercise deleted"}), 200

    # ---------------- Add exercise to a workout ----------------

    @app.route("/workouts/<int:workout_id>/exercises", methods=["GET"])
    def get_workout_exercises(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found"}), 404
        return jsonify(
            workout_exercise_schema.dump(workout.workout_exercises, many=True)
        ), 200

    @app.route("/workouts/<int:workout_id>/exercises", methods=["POST"])
    def add_exercise_to_workout(workout_id):
        workout = db.session.get(Workout, workout_id)
        if workout is None:
            return jsonify({"error": "Workout not found"}), 404

        data = request.get_json(silent=True) or {}

        try:
            clean_data = workout_exercise_schema.load(data)
        except ValidationError as errors:
            return jsonify({"errors": errors.messages}), 400

        exercise = db.session.get(Exercise, clean_data["exercise_id"])
        if exercise is None:
            return jsonify({"error": "Exercise not found"}), 404

        already_added = WorkoutExercise.query.filter_by(
            workout_id=workout_id, exercise_id=exercise.id
        ).first()
        if already_added is not None:
            return jsonify({"error": "That exercise is already in this workout"}), 400

        try:
            new_link = WorkoutExercise(
                workout_id=workout_id,
                exercise_id=exercise.id,
                sets=clean_data["sets"],
                reps=clean_data["reps"],
                duration_seconds=clean_data["duration_seconds"],
            )
            db.session.add(new_link)
            db.session.commit()
        except ValueError as error:
            db.session.rollback()
            return jsonify({"error": str(error)}), 400
        except IntegrityError:
            db.session.rollback()
            return jsonify({"error": "Database rejected this entry."}), 400

        return jsonify(workout_exercise_schema.dump(new_link)), 201