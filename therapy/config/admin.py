from django.contrib import admin
from therapy.models import (
    Achievement,
    ExerciseResult,
    MovementMeasurement,
    Patient,
    PatientProgress,
    RehabilitationPlan,
    SessionReport,
    Therapist,
    VRExercise,
    VRSession,
)

for model in (
    Therapist,
    Patient,
    VRExercise,
    RehabilitationPlan,
    VRSession,
    MovementMeasurement,
    ExerciseResult,
    PatientProgress,
    Achievement,
    SessionReport,
):
    if not admin.site.is_registered(model):
        admin.site.register(model)
