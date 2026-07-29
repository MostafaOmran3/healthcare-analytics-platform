-- ============================================================
-- Healthcare Analytics Platform — KPI Queries
-- SQL Server Express | Database: HealthcareAnalytics
-- ============================================================

-- 1. TOTAL ADMISSIONS
-- Note: equals COUNT(DISTINCT patient_id) always, because patient_id
-- is visit-level, not a true unique patient identifier (see README).
SELECT COUNT(*) AS total_admissions
FROM admissions;


-- 2. TOTAL REVENUE (full period)
SELECT SUM(billing_amount) AS total_revenue
FROM billing;


-- 2b. REVENUE BY YEAR (example: 2023)
SELECT SUM(billing_amount) AS revenue_2023
FROM billing
JOIN admissions ON billing.admission_id = admissions.admission_id
WHERE YEAR(admissions.date_of_admission) = 2023;


-- 3. AVERAGE LENGTH OF STAY
-- IMPORTANT: SQL Server's AVG() on an INT column truncates decimals.
-- CAST to FLOAT first to preserve precision (discovered via mismatch
-- with the Power BI DAX AVERAGE() measure — see README).
SELECT AVG(CAST(length_of_stay AS FLOAT)) AS avg_length_of_stay
FROM admissions;


-- 4. DOCTOR UTILIZATION (top 10 by case count)
-- Note: doctor_name is not a verified unique identifier — repeated
-- names (e.g. "Michael Smith") likely represent multiple different
-- synthetic doctors, not one doctor seeing that many cases.
SELECT TOP 10 d.doctor_name, COUNT(*) AS number_of_cases
FROM admissions a
JOIN doctors d ON a.doctor_id = d.doctor_id
GROUP BY d.doctor_name
ORDER BY number_of_cases DESC;


-- 5. DEPARTMENT PERFORMANCE
-- Note: Internal Medicine aggregates two medical conditions (Obesity,
-- Diabetes), so its totals are not directly comparable to other
-- departments which map to a single condition.
SELECT
    dept.department_name,
    COUNT(*) AS total_cases,
    AVG(CAST(a.length_of_stay AS FLOAT)) AS avg_length_of_stay,
    SUM(b.billing_amount) AS total_revenue
FROM admissions a
JOIN departments dept ON a.department_id = dept.department_id
JOIN billing b ON a.admission_id = b.admission_id
GROUP BY dept.department_name
ORDER BY total_revenue DESC;


-- 6. MONTHLY ADMISSIONS TREND
-- Note: the final month in the dataset is a partial month
-- (data was pulled mid-month) — flag this when visualizing.
SELECT
    YEAR(date_of_admission) AS admission_year,
    MONTH(date_of_admission) AS admission_month,
    COUNT(*) AS total_admissions
FROM admissions
GROUP BY YEAR(date_of_admission), MONTH(date_of_admission)
ORDER BY admission_year, admission_month;


-- 7. ROOM UTILIZATION (replaces Bed Occupancy Rate)
-- Note: the standard Occupancy Rate formula
-- (patient-days / (rooms x period days)) produced 117.9%, which is
-- mathematically impossible — room_number doesn't represent a real
-- booking system with no time overlap. Replaced with this simpler,
-- defensible metric instead. See README for the full reasoning.
SELECT
    COUNT(*) AS total_cases,
    COUNT(DISTINCT room_number) AS total_rooms,
    CAST(COUNT(*) AS FLOAT) / COUNT(DISTINCT room_number) AS avg_cases_per_room
FROM admissions;


-- 8. PATIENT SATISFACTION BY DEPARTMENT
-- Note: satisfaction_score is synthetic (see README), and is
-- near-identical across departments because it's derived from
-- length_of_stay, which itself doesn't vary meaningfully by
-- department in this synthetic dataset.
SELECT
    dept.department_name,
    AVG(a.satisfaction_score) AS avg_satisfaction,
    COUNT(*) AS total_cases
FROM admissions a
JOIN departments dept ON a.department_id = dept.department_id
GROUP BY dept.department_name
ORDER BY avg_satisfaction DESC;
