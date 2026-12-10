from marshmallow import Schema, fields, validate

MUSCLE_GROUPS = ["Chest", "Back", "Legs", "Arms", "Core", "Cardio"]


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    # Schema validation 1: name length.
    name = fields.Str(required=True, validate=validate.Length(min=2, max=80))
    # Schema validation 2: muscle group must be one of the allowed values.
    muscle_group = fields.Str(required=True, validate=validate.OneOf(MUSCLE_GROUPS))


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(required=True)
    # Schema validation 3: sets and reps must be between 1 and 100.
    sets = fields.Int(required=True, validate=validate.Range(min=1, max=100))
    reps = fields.Int(required=True, validate=validate.Range(min=1, max=100))
    # Schema validation 4: duration optional, 0 to 7200 seconds.
    duration_seconds = fields.Int(
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=0, max=7200),
    )
    exercise = fields.Nested(ExerciseSchema, dump_only=True)


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2, max=80))
    workout_date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True,
                                  validate=validate.Range(min=1, max=300))
    workout_exercises = fields.List(
        fields.Nested(WorkoutExerciseSchema), dump_only=True
    )