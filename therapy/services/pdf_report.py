from datetime import datetime
from pathlib import Path
from therapy.models import Patient, SessionReport


def generate_patient_report(patient: Patient, therapist_name: str, results, trend_summary: dict) -> Path:
    reports_dir = Path("reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c if c.isalnum() else "_" for c in patient.full_name)

    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

        out_file = reports_dir / f"RehabReport_{safe_name}_{timestamp}.pdf"
        doc = SimpleDocTemplate(str(out_file), pagesize=A4)
        styles = getSampleStyleSheet()
        elements = [
            Paragraph("VR-Based Cerebral Palsy Rehabilitation Report", styles["Title"]),
            Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M} | Therapist: {therapist_name}", styles["Normal"]),
            Spacer(1, 12),
            Paragraph("Patient Profile", styles["Heading2"]),
            Paragraph(
                f"Name: {patient.full_name} | Age: {patient.age} | CP: {patient.cp_classification}<br/>"
                f"Affected Limb: {patient.affected_limb} | Level {patient.current_level} ({patient.current_points} pts)<br/>"
                f"Goal: {patient.rehabilitation_goal}<br/>Accessibility: {patient.accessibility_notes}",
                styles["Normal"],
            ),
            Spacer(1, 12),
            Paragraph("Recorded VR Exercise Sessions", styles["Heading2"]),
        ]

        table_data = [["Session #", "Range (cm)", "Accuracy (%)", "Speed (cm/s)", "Smoothness", "Points"]]
        for r in results:
            table_data.append([
                str(r.session_id),
                f"{r.movement_range_cm:.1f}",
                f"{r.accuracy_percent:.1f}%",
                f"{r.average_speed_cm_s:.1f}",
                f"{r.smoothness_score:.1f}",
                str(r.points_earned),
            ])

        table = Table(table_data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        elements.extend([
            table,
            Spacer(1, 12),
            Paragraph("Performance Trend Summary", styles["Heading2"]),
            Paragraph(trend_summary["summary_text"], styles["Normal"]),
            Spacer(1, 14),
            Paragraph(
                "Clinical Supervision Notice: Supervised research & training system only; "
                "not an autonomous medical treatment device.",
                styles["Italic"],
            ),
        ])
        doc.build(elements)
    except ImportError:
        out_file = reports_dir / f"RehabReport_{safe_name}_{timestamp}.txt"
        lines = [
            "VR-Based Cerebral Palsy Rehabilitation Report",
            f"Generated: {datetime.now():%Y-%m-%d %H:%M} | Therapist: {therapist_name}",
            f"Patient: {patient.full_name} (Age {patient.age}, {patient.cp_classification})",
            f"Level {patient.current_level} ({patient.current_points} pts)",
            "",
            "Sessions:",
        ]
        for r in results:
            lines.append(
                f"  Session #{r.session_id}: Range={r.movement_range_cm:.1f} cm, "
                f"Acc={r.accuracy_percent:.1f}%, Speed={r.average_speed_cm_s:.1f} cm/s, Pts={r.points_earned}"
            )
        lines.extend(["", "Trend Summary:", trend_summary["summary_text"]])
        out_file.write_text("\n".join(lines), encoding="utf-8")

    SessionReport.objects.create(
        patient=patient,
        session=results[-1].session if results else None,
        therapist_id=patient.therapist_id or 1,
        file_path=str(out_file.resolve()),
        summary_notes=trend_summary["summary_text"],
    )
    return out_file
