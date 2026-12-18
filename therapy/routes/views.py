from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from therapy.models import ExerciseResult, Patient, VRExercise
from therapy.services.progress_prediction import analyze_trends


def dashboard(request):
    return JsonResponse(
        {
            "service": "VR-Based Cerebral Palsy Rehabilitation API",
            "patients_count": Patient.objects.count(),
            "exercises_count": VRExercise.objects.count(),
            "endpoints": ["/admin/", "/api/patients/", "/api/patients/<id>/analytics/"],
        }
    )


def api_patients(request):
    data = list(
        Patient.objects.values(
            "id", "full_name", "age", "cp_classification",
            "affected_limb", "current_points", "current_level", "rehabilitation_goal"
        )
    )
    return JsonResponse({"patients": data})


def api_patient_analytics(request, patient_id: int):
    patient = get_object_or_404(Patient, pk=patient_id)
    results = list(
        ExerciseResult.objects.filter(session__patient=patient).order_by("session_id")
    )
    trend = analyze_trends(results)
    return JsonResponse(
        {
            "patient": patient.full_name,
            "level": patient.current_level,
            "points": patient.current_points,
            "sessions": [
                {
                    "session_id": r.session_id,
                    "range_cm": r.movement_range_cm,
                    "accuracy_percent": r.accuracy_percent,
                    "speed_cm_s": r.average_speed_cm_s,
                    "smoothness_score": r.smoothness_score,
                    "completion_percent": r.completion_percent,
                }
                for r in results
            ],
            "trend": trend,
        }
    )
