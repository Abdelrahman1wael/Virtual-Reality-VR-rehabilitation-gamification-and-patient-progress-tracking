from django.db import models
from .clinical import Patient, Therapist


class VRExercise(models.Model):
    CATEGORY_CHOICES = [
        ("ARM_REACHING", "Virtual Arm Reaching"),
        ("HAND_COORDINATION", "Virtual Hand Coordination"),
        ("BALANCE_TRAINING", "Virtual Balance Training"),
        ("MOVEMENT_GAME", "Interactive Movement Game"),
    ]

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=60, choices=CATEGORY_CHOICES, default="ARM_REACHING")
    description = models.TextField(blank=True, default="")
    default_difficulty = models.PositiveSmallIntegerField(default=1)
    target_duration_sec = models.PositiveIntegerField(default=180)
    target_range_cm = models.FloatField(default=45.0)
    points_reward = models.PositiveIntegerField(default=100)

    class Meta:
        app_label = "therapy"

    def __str__(self) -> str:
        return f"{self.name} (Diff {self.default_difficulty})"


class VRSession(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="sessions")
    therapist = models.ForeignKey(Therapist, on_delete=models.CASCADE, related_name="sessions")
    exercise = models.ForeignKey(VRExercise, on_delete=models.CASCADE, related_name="sessions")
    difficulty_level = models.PositiveSmallIntegerField(default=1)
    vr_mode = models.CharField(max_length=40, default="TKINTER_3D_SIM")
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_sec = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=30, default="COMPLETED")

    class Meta:
        app_label = "therapy"

    def __str__(self) -> str:
        return f"Session #{self.id} - {self.patient.full_name} ({self.exercise.name})"


class MovementMeasurement(models.Model):
    session = models.ForeignKey(VRSession, on_delete=models.CASCADE, related_name="measurements")
    timestamp_ms = models.BigIntegerField()
    pos_x = models.FloatField()
    pos_y = models.FloatField()
    pos_z = models.FloatField()
    target_x = models.FloatField()
    target_y = models.FloatField()
    target_z = models.FloatField()
    grip_strength = models.FloatField(default=0.0)
    balance_shift_x = models.FloatField(default=0.0)

    class Meta:
        app_label = "therapy"


class ExerciseResult(models.Model):
    session = models.OneToOneField(VRSession, on_delete=models.CASCADE, related_name="result")
    movement_range_cm = models.FloatField()
    accuracy_percent = models.FloatField()
    average_speed_cm_s = models.FloatField()
    smoothness_score = models.FloatField()
    completion_percent = models.FloatField()
    points_earned = models.IntegerField()

    class Meta:
        app_label = "therapy"


class PatientProgress(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="progress_records")
    recorded_date = models.DateField(auto_now_add=True)
    avg_accuracy = models.FloatField()
    avg_range_cm = models.FloatField()
    avg_speed_cm_s = models.FloatField()
    total_sessions = models.PositiveIntegerField()
    trend_slope = models.FloatField(default=0.0)

    class Meta:
        app_label = "therapy"


class Achievement(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="achievements")
    badge_name = models.CharField(max_length=120)
    description = models.CharField(max_length=255)
    points_bonus = models.IntegerField(default=50)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "therapy"

    def __str__(self) -> str:
        return f"{self.badge_name} ({self.patient.full_name})"


class SessionReport(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="reports")
    session = models.ForeignKey(VRSession, on_delete=models.SET_NULL, null=True, blank=True)
    therapist = models.ForeignKey(Therapist, on_delete=models.CASCADE)
    file_path = models.CharField(max_length=500)
    summary_notes = models.TextField(blank=True, default="")
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "therapy"
