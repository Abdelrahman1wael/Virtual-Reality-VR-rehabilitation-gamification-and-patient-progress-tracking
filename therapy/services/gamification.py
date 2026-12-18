from typing import List
from therapy.models import Achievement, ExerciseResult, Patient

POINTS_PER_LEVEL = 200


def process_session_rewards(patient: Patient, result: ExerciseResult) -> List[Achievement]:
    unlocked: List[Achievement] = []
    bonus_points = 0

    def maybe_unlock(badge_name: str, description: str, bonus: int):
        nonlocal bonus_points
        if not Achievement.objects.filter(patient=patient, badge_name=badge_name).exists():
            a = Achievement.objects.create(
                patient=patient,
                badge_name=badge_name,
                description=description,
                points_bonus=bonus,
            )
            unlocked.append(a)
            bonus_points += bonus

    if result.completion_percent >= 80.0:
        maybe_unlock("Session Finisher", "Completed a VR rehabilitation session with >=80% target completion", 50)

    if result.accuracy_percent >= 80.0:
        maybe_unlock("Steady Hand", "Achieved 80%+ movement accuracy in a session", 75)

    if result.movement_range_cm >= 45.0:
        maybe_unlock("Full Range Explorer", "Reached 45 cm or greater movement range in VR therapy", 100)

    total_points = patient.current_points + result.points_earned + bonus_points
    new_level = max(1, (total_points // POINTS_PER_LEVEL) + 1)

    if new_level >= 5:
        maybe_unlock("Level 5 Champion", "Reached Rehabilitation Level 5 through consistent practice", 150)
        total_points = patient.current_points + result.points_earned + bonus_points
        new_level = max(1, (total_points // POINTS_PER_LEVEL) + 1)

    patient.current_points = total_points
    patient.current_level = new_level
    patient.save(update_fields=["current_points", "current_level"])
    return unlocked
