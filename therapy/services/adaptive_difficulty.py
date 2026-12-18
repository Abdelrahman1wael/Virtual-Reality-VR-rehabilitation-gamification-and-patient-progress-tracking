from therapy.models import ExerciseResult, RehabilitationPlan


def evaluate_and_adjust(patient_id: int, exercise_id: int, result: ExerciseResult) -> dict:
    plan = RehabilitationPlan.objects.filter(patient_id=patient_id, exercise_id=exercise_id).first()
    if not plan:
        return {
            "previous_difficulty": 1,
            "new_difficulty": 1,
            "rationale": "No therapist plan found; kept default difficulty.",
        }

    current = plan.current_difficulty
    if not plan.adaptive_enabled:
        return {
            "previous_difficulty": current,
            "new_difficulty": current,
            "rationale": "Adaptive difficulty disabled by therapist.",
        }

    nxt = current
    if result.accuracy_percent >= 82.0 and result.completion_percent >= 90.0:
        if current < plan.approved_max_difficulty:
            nxt = current + 1
            rationale = f"High accuracy (>=82%) & completion (>=90%): stepped up to therapist-approved level {nxt}."
        else:
            rationale = f"High performance maintained at therapist-approved maximum level ({current})."
    elif result.accuracy_percent < 60.0 or result.completion_percent < 65.0:
        if current > plan.approved_min_difficulty:
            nxt = current - 1
            rationale = f"Lower accuracy/completion: eased to level {nxt} for accessible pacing."
        else:
            rationale = f"Maintained at therapist-approved minimum level ({current})."
    else:
        rationale = f"Performance in optimal challenge zone; maintained level {current}."

    if nxt != current:
        plan.current_difficulty = nxt
        plan.save(update_fields=["current_difficulty"])

    return {
        "previous_difficulty": current,
        "new_difficulty": nxt,
        "rationale": rationale,
    }
