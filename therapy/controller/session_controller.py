from therapy.models import ExerciseResult, MovementMeasurement, Patient, VRExercise, VRSession
from therapy.services.adaptive_difficulty import evaluate_and_adjust
from therapy.services.gamification import process_session_rewards
from therapy.services.motion_analysis import analyze_motion


class SessionController:
    @staticmethod
    def complete_session(
        patient: Patient,
        exercise: VRExercise,
        difficulty: int,
        duration_sec: int,
        samples,
        targets_hit: int,
        target_goal: int,
    ) -> dict:
        session = VRSession.objects.create(
            patient=patient,
            therapist_id=patient.therapist_id or 1,
            exercise=exercise,
            difficulty_level=difficulty,
            vr_mode="TKINTER_3D_SIM",
            duration_sec=duration_sec,
            status="COMPLETED",
        )

        MovementMeasurement.objects.bulk_create([
            MovementMeasurement(
                session=session,
                timestamp_ms=s.timestamp_ms,
                pos_x=s.pos_x,
                pos_y=s.pos_y,
                pos_z=s.pos_z,
                target_x=s.target_x,
                target_y=s.target_y,
                target_z=s.target_z,
                grip_strength=s.grip_strength,
                balance_shift_x=s.balance_shift_x,
            )
            for s in samples
        ])

        metrics = analyze_motion(samples, targets_hit, target_goal, exercise.points_reward)
        result = ExerciseResult.objects.create(session=session, **metrics)
        adjustment = evaluate_and_adjust(patient.id, exercise.id, result)
        unlocked = process_session_rewards(patient, result)

        return {
            "session": session,
            "result": result,
            "adjustment": adjustment,
            "unlocked": unlocked,
        }
