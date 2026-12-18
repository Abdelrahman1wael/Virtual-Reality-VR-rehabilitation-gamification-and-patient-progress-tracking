from django.db import models


class Therapist(models.Model):
    full_name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    specialization = models.CharField(max_length=120, default="Pediatric & Neurological Rehabilitation")
    license_number = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "therapy"

    def __str__(self) -> str:
        return self.full_name


class Patient(models.Model):
    full_name = models.CharField(max_length=120)
    age = models.PositiveIntegerField()
    cp_classification = models.CharField(max_length=100)
    affected_limb = models.CharField(max_length=60)
    rehabilitation_goal = models.TextField(blank=True, default="")
    accessibility_notes = models.TextField(blank=True, default="")
    current_points = models.IntegerField(default=0)
    current_level = models.IntegerField(default=1)
    therapist = models.ForeignKey(Therapist, on_delete=models.SET_NULL, null=True, related_name="patients")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "therapy"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.cp_classification} - Lvl {self.current_level})"


class RehabilitationPlan(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="plans")
    therapist = models.ForeignKey(Therapist, on_delete=models.CASCADE, related_name="plans")
    exercise = models.ForeignKey("therapy.VRExercise", on_delete=models.CASCADE, related_name="plans")
    approved_min_difficulty = models.PositiveSmallIntegerField(default=1)
    approved_max_difficulty = models.PositiveSmallIntegerField(default=5)
    current_difficulty = models.PositiveSmallIntegerField(default=1)
    weekly_target_sessions = models.PositiveSmallIntegerField(default=3)
    adaptive_enabled = models.BooleanField(default=True)
    clinical_notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "therapy"
        unique_together = ("patient", "exercise")

    def __str__(self) -> str:
        return f"Plan: {self.patient.full_name} - {self.exercise.name}"
