from therapy.models import (
    Achievement,
    ExerciseResult,
    Patient,
    RehabilitationPlan,
    Therapist,
    VRExercise,
    VRSession,
)


def ensure_seed_data():
    if Therapist.objects.exists():
        return

    therapist = Therapist.objects.create(
        full_name="Dr. Sarah Mitchell, PT",
        email="s.mitchell@vrcprehab.org",
        specialization="Pediatric Neuro-Rehabilitation",
        license_number="PT-44891",
    )

    p1 = Patient.objects.create(
        full_name="Liam Carter",
        age=10,
        cp_classification="Spastic Hemiplegia",
        affected_limb="Right Upper Limb",
        rehabilitation_goal="Improve right-arm reaching range to 55 cm and grasp release timing",
        accessibility_notes="Seated VR mode; large high-contrast targets",
        current_points=420,
        current_level=3,
        therapist=therapist,
    )
    p2 = Patient.objects.create(
        full_name="Maya Patel",
        age=13,
        cp_classification="Ataxic Cerebral Palsy",
        affected_limb="Bilateral / Balance",
        rehabilitation_goal="Improve trunk stability and controlled weight-shifting accuracy",
        accessibility_notes="Support harness enabled; slow target cadence",
        current_points=280,
        current_level=2,
        therapist=therapist,
    )

    ex1 = VRExercise.objects.create(
        name="Virtual Arm Reaching",
        category="ARM_REACHING",
        description="Reach for glowing 3D spheres at varying elevations to train shoulder/elbow extension.",
        default_difficulty=2,
        target_duration_sec=120,
        target_range_cm=50.0,
        points_reward=100,
    )
    ex2 = VRExercise.objects.create(
        name="Virtual Hand Coordination",
        category="HAND_COORDINATION",
        description="Grab, hold, and release virtual objects into target zones using hand-tracking.",
        default_difficulty=2,
        target_duration_sec=150,
        target_range_cm=35.0,
        points_reward=120,
    )
    ex3 = VRExercise.objects.create(
        name="Virtual Balance Training",
        category="BALANCE_TRAINING",
        description="Shift center of mass toward virtual targets while maintaining upright posture.",
        default_difficulty=1,
        target_duration_sec=120,
        target_range_cm=25.0,
        points_reward=110,
    )
    VRExercise.objects.create(
        name="Interactive Movement Game",
        category="MOVEMENT_GAME",
        description="Gamified obstacle-clearing and target-catching challenge with adaptive pacing.",
        default_difficulty=2,
        target_duration_sec=180,
        target_range_cm=45.0,
        points_reward=150,
    )

    RehabilitationPlan.objects.create(
        patient=p1, therapist=therapist, exercise=ex1,
        approved_min_difficulty=1, approved_max_difficulty=4, current_difficulty=2,
        weekly_target_sessions=4, adaptive_enabled=True,
        clinical_notes="Focus on smooth elbow extension without compensatory trunk lean.",
    )
    RehabilitationPlan.objects.create(
        patient=p1, therapist=therapist, exercise=ex2,
        approved_min_difficulty=1, approved_max_difficulty=3, current_difficulty=2,
        weekly_target_sessions=3, adaptive_enabled=True,
        clinical_notes="Encourage controlled finger release.",
    )
    RehabilitationPlan.objects.create(
        patient=p2, therapist=therapist, exercise=ex3,
        approved_min_difficulty=1, approved_max_difficulty=3, current_difficulty=1,
        weekly_target_sessions=4, adaptive_enabled=True,
        clinical_notes="Keep lateral shift targets within safe comfort envelope.",
    )

    # Historical sessions for analytics
    for diff, rng, acc, spd, sm, comp, pts in [
        (1, 38.5, 71.0, 18.4, 74.0, 85.0, 110),
        (2, 43.2, 78.5, 21.2, 79.5, 92.0, 130),
        (2, 47.8, 84.0, 23.8, 83.0, 96.0, 150),
    ]:
        s = VRSession.objects.create(
            patient=p1, therapist=therapist, exercise=ex1,
            difficulty_level=diff, vr_mode="TKINTER_3D_SIM", duration_sec=118, status="COMPLETED"
        )
        ExerciseResult.objects.create(
            session=s, movement_range_cm=rng, accuracy_percent=acc,
            average_speed_cm_s=spd, smoothness_score=sm, completion_percent=comp, points_earned=pts
        )

    s4 = VRSession.objects.create(
        patient=p2, therapist=therapist, exercise=ex3,
        difficulty_level=1, vr_mode="TKINTER_3D_SIM", duration_sec=110, status="COMPLETED"
    )
    ExerciseResult.objects.create(
        session=s4, movement_range_cm=21.0, accuracy_percent=74.5,
        average_speed_cm_s=14.2, smoothness_score=76.0, completion_percent=88.0, points_earned=115
    )

    Achievement.objects.create(patient=p1, badge_name="First Reach", description="Completed first Virtual Arm Reaching session", points_bonus=50)
    Achievement.objects.create(patient=p1, badge_name="Steady Hand", description="Achieved 80%+ movement accuracy in a session", points_bonus=75)
    Achievement.objects.create(patient=p2, badge_name="Balance Explorer", description="Completed first Virtual Balance Training session", points_bonus=50)
