# VR-Based Cerebral Palsy Rehabilitation and Interactive Therapy System (Django + ROS 2)

A Python desktop and backend system built with **Django** (ORM, Admin, REST JSON API), **PyQt6** (Desktop Therapist Dashboard, 3D-projected VR Viewport, Charts, and PDF Reports), and **ROS 2 (`rclpy`)** (VR hardware/simulation bridge).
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
