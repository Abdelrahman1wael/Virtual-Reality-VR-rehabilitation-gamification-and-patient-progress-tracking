from django.contrib import admin
from django.urls import path
from therapy.routes import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("api/patients/", views.api_patients, name="api_patients"),
    path("api/patients/<int:patient_id>/analytics/", views.api_patient_analytics, name="api_patient_analytics"),
]
