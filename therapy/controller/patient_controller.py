from therapy.models import Patient


class PatientController:
    @staticmethod
    def list_all():
        return list(Patient.objects.select_related("therapist").all())

    @staticmethod
    def register(
        full_name: str,
        age: int,
        cp_classification: str,
        affected_limb: str,
        goal: str,
        accessibility_notes: str,
    ) -> Patient:
        return Patient.objects.create(
            full_name=full_name.strip(),
            age=age,
            cp_classification=cp_classification.strip(),
            affected_limb=affected_limb.strip() or "Upper Limb",
            rehabilitation_goal=goal.strip(),
            accessibility_notes=accessibility_notes.strip(),
            therapist_id=1,
        )
