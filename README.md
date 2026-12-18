# VR-Based Cerebral Palsy Rehabilitation and Interactive Therapy System (Django + PyQt6 + ROS 2)

A Python desktop and backend system built with **Django** (ORM, Admin, REST JSON API), **PyQt6** (Desktop Therapist Dashboard, 3D-projected VR Viewport, Charts, and PDF Reports), and **ROS 2 (`rclpy`)** (VR hardware/simulation bridge).

## Project Structure
- `therapy/` — Django backend app organized into:
  - `config/` (`settings.py`, `wsgi.py`, `admin.py`, `app_config.py`)
  - `models/` (`clinical.py`, `session.py` — 10 database tables)
  - `modules/` (`ArmTherapyModule`, `HandCoordinationModule`, `BalanceTrainingModule`, `MovementGameModule`)
  - `controller/` (`patient_controller.py`, `session_controller.py`)
  - `services/` (`motion_analysis.py`, `adaptive_difficulty.py`, `gamification.py`, `progress_prediction.py`, `pdf_report.py`, `seed_data.py`)
  - `routes/` (`urls.py`, `views.py` — JSON API & Django Admin)
  - `tests/` (`test_services.py`)
- `pyqt6_app/` — PyQt6 Desktop Application (`main_window.py`, `vr_viewport.py`, `therapist_plan_widget.py`, `analytics_widget.py`)
- `ros2_bridge/` — ROS 2 (`rclpy`) VR bridge (`vr_ros2_node.py`):
  - Publishes `/vr_therapy/target_pose` (`geometry_msgs/PoseStamped`) & `/vr_therapy/session_command` (`std_msgs/String`)
  - Subscribes to `/vr_therapy/hand_pose` (`PoseStamped`), `/vr_therapy/grip_strength` (`Float32`), `/vr_therapy/balance_shift` (`Float32`)
  - Includes automatic Simulation Fallback when `rclpy` is not sourced.
- `run_gui.py` — Launches the PyQt6 Desktop App + ROS 2 Bridge + Django ORM.
- `manage.py` — Django CLI for API server, migrations, admin, and tests.

## Setup & Running
1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. *(Optional)* Source your ROS 2 environment (`setup.bat` / `setup.bash`) for live ROS 2 VR hardware topics.
3. Launch the **PyQt6 Desktop GUI**:
   ```bash
   python run_gui.py
   ```
4. Or run the **Django API & Admin Server**:
   ```bash
   python manage.py runserver
   ```
5. Run unit tests:
   ```bash
   python manage.py test therapy
   ```
