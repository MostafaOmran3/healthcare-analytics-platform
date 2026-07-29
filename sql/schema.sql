-- ============================================================
-- Healthcare Analytics Platform — Database Schema
-- SQL Server Express | Database: HealthcareAnalytics
-- ============================================================
-- Note: Tables were originally created via pandas .to_sql() during
-- the Python cleaning pipeline. This file documents the resulting
-- schema explicitly, and can be used to recreate the structure
-- from scratch if needed.
-- ============================================================

CREATE TABLE departments (
    department_id   INT PRIMARY KEY,
    department_name VARCHAR(50) NOT NULL
);

CREATE TABLE doctors (
    doctor_id   INT PRIMARY KEY,
    doctor_name VARCHAR(100) NOT NULL
    -- Note: name-based, not a verified unique identifier.
    -- See README "Known data limitations".
);

CREATE TABLE patients (
    patient_id  INT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    age         INT,
    gender      VARCHAR(10),
    blood_type  VARCHAR(5)
    -- Note: visit-level, not a true unique patient identifier.
    -- See README "Known data limitations".
);

CREATE TABLE admissions (
    admission_id        INT PRIMARY KEY,
    patient_id           INT REFERENCES patients(patient_id),
    doctor_id            INT REFERENCES doctors(doctor_id),
    department_id         INT REFERENCES departments(department_id),
    date_of_admission     DATE NOT NULL,
    discharge_date        DATE NOT NULL,
    length_of_stay        INT,
    admission_type        VARCHAR(20),
    room_number           INT,
    satisfaction_score    FLOAT
    -- satisfaction_score is synthetic, seeded from length_of_stay.
    -- See README for generation method.
);

CREATE TABLE billing (
    billing_id        INT PRIMARY KEY,
    admission_id       INT REFERENCES admissions(admission_id),
    billing_amount      FLOAT NOT NULL,
    insurance_provider  VARCHAR(50)
);
