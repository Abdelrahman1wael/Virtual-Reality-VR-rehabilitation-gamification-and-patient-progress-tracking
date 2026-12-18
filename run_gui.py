"""
One-command launcher for the Django + PyQt6 + ROS 2 VR Therapy Desktop App.
"""

import os
import sys
import django


def main():
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "therapy.config.settings")
    django.setup()

    from django.core.management import call_command
    from therapy.services.seed_data import ensure_seed_data

    call_command("makemigrations", "therapy", interactive=False, verbosity=0)
    call_command("migrate", interactive=False, verbosity=0)
    ensure_seed_data()

    from PyQt6.QtWidgets import QApplication
    from pyqt6_app.main_window import TherapyMainWindow
    from ros2_bridge.vr_ros2_node import VRROS2Bridge

    ros2_bridge = VRROS2Bridge()
    ros2_bridge.start()

    app = QApplication(sys.argv)
    window = TherapyMainWindow(ros2_bridge)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
