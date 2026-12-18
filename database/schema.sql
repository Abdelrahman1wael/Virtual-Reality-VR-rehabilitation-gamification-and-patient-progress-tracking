-- ============================================================================
-- VR-Based Cerebral Palsy Rehabilitation and Interactive Therapy System
-- MySQL Database Schema (10 Core Tables)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS vr_cp_rehab;
USE vr_cp_rehab;

-- 1. Therapists
CREATE TABLE IF NOT EXISTS Therapists (
    therapist_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    specialization VARCHAR(120) DEFAULT 'Pediatric & Neurological Rehabilitation',
    license_number VARCHAR(60),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Patients
CREATE TABLE IF NOT EXISTS Patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    age INT NOT NULL,
    cp_classification VARCHAR(100) NOT NULL,
    affected_limb VARCHAR(60) NOT NULL,
    rehabilitation_goal TEXT,
    accessibility_notes TEXT,
    current_points INT DEFAULT 0,
    current_level INT DEFAULT 1,
    therapist_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (therapist_id) REFERENCES Therapists(therapist_id) ON DELETE SET NULL
);

-- 3. VRExercises
CREATE TABLE IF NOT EXISTS VRExercises (
    exercise_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(60) NOT NULL, -- ARM_REACHING, HAND_COORDINATION, BALANCE_TRAINING, MOVEMENT_GAME
    description TEXT,
    default_difficulty INT DEFAULT 1, -- 1 to 5
    target_duration_sec INT DEFAULT 180,
    target_range_cm DOUBLE DEFAULT 45.0,
    points_reward INT DEFAULT 100
);

-- 4. RehabilitationPlans
CREATE TABLE IF NOT EXISTS RehabilitationPlans (
    plan_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    therapist_id INT NOT NULL,
    exercise_id INT NOT NULL,
    approved_min_difficulty INT DEFAULT 1,
    approved_max_difficulty INT DEFAULT 5,
    current_difficulty INT DEFAULT 1,
    weekly_target_sessions INT DEFAULT 3,
    adaptive_enabled BOOLEAN DEFAULT TRUE,
    clinical_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (therapist_id) REFERENCES Therapists(therapist_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES VRExercises(exercise_id) ON DELETE CASCADE
);

-- 5. VRSessions
CREATE TABLE IF NOT EXISTS VRSessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    therapist_id INT NOT NULL,
    exercise_id INT NOT NULL,
    difficulty_level INT NOT NULL,
    vr_mode VARCHAR(40) DEFAULT 'SIMULATION', -- OPENXR_HEADSET or SIMULATION
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP NULL,
    duration_sec INT DEFAULT 0,
    status VARCHAR(30) DEFAULT 'COMPLETED',
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (therapist_id) REFERENCES Therapists(therapist_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES VRExercises(exercise_id) ON DELETE CASCADE
);

-- 6. MovementMeasurements
CREATE TABLE IF NOT EXISTS MovementMeasurements (
    measurement_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    timestamp_ms BIGINT NOT NULL,
    pos_x DOUBLE NOT NULL,
    pos_y DOUBLE NOT NULL,
    pos_z DOUBLE NOT NULL,
    target_x DOUBLE NOT NULL,
    target_y DOUBLE NOT NULL,
    target_z DOUBLE NOT NULL,
    grip_strength DOUBLE DEFAULT 0.0,
    balance_shift_x DOUBLE DEFAULT 0.0,
    FOREIGN KEY (session_id) REFERENCES VRSessions(session_id) ON DELETE CASCADE
);

-- 7. ExerciseResults
CREATE TABLE IF NOT EXISTS ExerciseResults (
    result_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    movement_range_cm DOUBLE NOT NULL,
    accuracy_percent DOUBLE NOT NULL,
    average_speed_cm_s DOUBLE NOT NULL,
    smoothness_score DOUBLE NOT NULL,
    completion_percent DOUBLE NOT NULL,
    points_earned INT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES VRSessions(session_id) ON DELETE CASCADE
);

-- 8. PatientProgress
CREATE TABLE IF NOT EXISTS PatientProgress (
    progress_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    recorded_date DATE NOT NULL,
    avg_accuracy DOUBLE NOT NULL,
    avg_range_cm DOUBLE NOT NULL,
    avg_speed_cm_s DOUBLE NOT NULL,
    total_sessions INT NOT NULL,
    trend_slope DOUBLE DEFAULT 0.0,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE
);

-- 9. Achievements
CREATE TABLE IF NOT EXISTS Achievements (
    achievement_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    badge_name VARCHAR(120) NOT NULL,
    description VARCHAR(255) NOT NULL,
    points_bonus INT DEFAULT 50,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE
);

-- 10. SessionReports
CREATE TABLE IF NOT EXISTS SessionReports (
    report_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    session_id INT,
    therapist_id INT NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    summary_notes TEXT,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES VRSessions(session_id) ON DELETE SET NULL,
    FOREIGN KEY (therapist_id) REFERENCES Therapists(therapist_id) ON DELETE CASCADE
);

-- Seed Data
INSERT INTO Therapists (full_name, email, specialization, license_number)
VALUES ('Dr. Sarah Mitchell, PT', 's.mitchell@vrcprehab.org', 'Pediatric Neuro-Rehabilitation', 'PT-44891');

INSERT INTO Patients (full_name, age, cp_classification, affected_limb, rehabilitation_goal, accessibility_notes, current_points, current_level, therapist_id)
VALUES
('Liam Carter', 10, 'Spastic Hemiplegia', 'Right Upper Limb', 'Improve right-arm reaching range to 55 cm and grasp release timing', 'Seated VR mode; large high-contrast targets', 420, 3, 1),
('Maya Patel', 13, 'Ataxic Cerebral Palsy', 'Bilateral / Balance', 'Improve trunk stability and controlled weight-shifting accuracy', 'Support harness enabled; slow target cadence', 280, 2, 1);

INSERT INTO VRExercises (name, category, description, default_difficulty, target_duration_sec, target_range_cm, points_reward)
VALUES
('Virtual Arm Reaching', 'ARM_REACHING', 'Reach for glowing 3D spheres at varying elevations to train shoulder/elbow extension.', 2, 120, 50.0, 100),
('Virtual Hand Coordination', 'HAND_COORDINATION', 'Grab, hold, and release virtual objects into target zones using hand-tracking.', 2, 150, 35.0, 120),
('Virtual Balance Training', 'BALANCE_TRAINING', 'Shift center of mass toward virtual targets while maintaining upright posture.', 1, 120, 25.0, 110),
('Interactive Movement Game', 'MOVEMENT_GAME', 'Gamified obstacle-clearing and target-catching challenge with adaptive pacing.', 2, 180, 45.0, 150);

INSERT INTO RehabilitationPlans (patient_id, therapist_id, exercise_id, approved_min_difficulty, approved_max_difficulty, current_difficulty, weekly_target_sessions, adaptive_enabled, clinical_notes)
VALUES
(1, 1, 1, 1, 4, 2, 4, TRUE, 'Focus on smooth elbow extension without compensatory trunk lean.'),
(1, 1, 2, 1, 3, 2, 3, TRUE, 'Encourage controlled finger release.'),
(2, 1, 3, 1, 3, 1, 4, TRUE, 'Keep lateral shift targets within safe comfort envelope.');
