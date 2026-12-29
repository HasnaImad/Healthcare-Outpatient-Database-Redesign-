-- ============================================================================
-- validate.sql  -  run after load_data.sql
-- Foreign-key checks were OFF during the load, so we verify integrity ourselves.
-- Every check below should return 0 (the "expected" column says so), except the
-- row counts and distributions, which are for the report.
-- Run each numbered block on its own and screenshot the results.
-- ============================================================================
USE healthcare_project;

-- 1. ROW COUNTS (assignment minimums: Patient 250k, Appointment 3M, Invoice 2M, Payment 2M, Prescription 1.5M)

SELECT 'City' AS table_name, COUNT(*) AS row_count FROM City
UNION ALL
SELECT 'Specialty' AS table_name, COUNT(*) AS row_count FROM Specialty
UNION ALL
SELECT 'Clinic' AS table_name, COUNT(*) AS row_count FROM Clinic
UNION ALL
SELECT 'Doctor' AS table_name, COUNT(*) AS row_count FROM Doctor
UNION ALL
SELECT 'DoctorSchedule' AS table_name, COUNT(*) AS row_count FROM DoctorSchedule
UNION ALL
SELECT 'Patient' AS table_name, COUNT(*) AS row_count FROM Patient
UNION ALL
SELECT 'InsuranceProvider' AS table_name, COUNT(*) AS row_count FROM InsuranceProvider
UNION ALL
SELECT 'PatientInsurance' AS table_name, COUNT(*) AS row_count FROM PatientInsurance
UNION ALL
SELECT 'Diagnosis' AS table_name, COUNT(*) AS row_count FROM Diagnosis
UNION ALL
SELECT 'Medication' AS table_name, COUNT(*) AS row_count FROM Medication
UNION ALL
SELECT 'Appointment' AS table_name, COUNT(*) AS row_count FROM Appointment
UNION ALL
SELECT 'VisitDiagnosis' AS table_name, COUNT(*) AS row_count FROM VisitDiagnosis
UNION ALL
SELECT 'Prescription' AS table_name, COUNT(*) AS row_count FROM Prescription
UNION ALL
SELECT 'PrescriptionItem' AS table_name, COUNT(*) AS row_count FROM PrescriptionItem
UNION ALL
SELECT 'Referral' AS table_name, COUNT(*) AS row_count FROM Referral
UNION ALL
SELECT 'Invoice' AS table_name, COUNT(*) AS row_count FROM Invoice
UNION ALL
SELECT 'InvoiceLine' AS table_name, COUNT(*) AS row_count FROM InvoiceLine
UNION ALL
SELECT 'Payment' AS table_name, COUNT(*) AS row_count FROM Payment
UNION ALL
SELECT 'InsuranceClaim' AS table_name, COUNT(*) AS row_count FROM InsuranceClaim;

-- 2. ORPHAN ROWS (expected: 0 for every line)

SELECT 'Clinic.city_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Clinic x LEFT JOIN City y ON y.city_id = x.city_id WHERE y.city_id IS NULL
UNION ALL
SELECT 'Doctor.specialty_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Doctor x LEFT JOIN Specialty y ON y.specialty_id = x.specialty_id WHERE y.specialty_id IS NULL
UNION ALL
SELECT 'DoctorSchedule.doctor_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM DoctorSchedule x LEFT JOIN Doctor y ON y.doctor_id = x.doctor_id WHERE y.doctor_id IS NULL
UNION ALL
SELECT 'DoctorSchedule.clinic_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM DoctorSchedule x LEFT JOIN Clinic y ON y.clinic_id = x.clinic_id WHERE y.clinic_id IS NULL
UNION ALL
SELECT 'PatientInsurance.patient_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM PatientInsurance x LEFT JOIN Patient y ON y.patient_id = x.patient_id WHERE y.patient_id IS NULL
UNION ALL
SELECT 'PatientInsurance.provider_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM PatientInsurance x LEFT JOIN InsuranceProvider y ON y.provider_id = x.provider_id WHERE y.provider_id IS NULL
UNION ALL
SELECT 'Appointment.patient_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Appointment x LEFT JOIN Patient y ON y.patient_id = x.patient_id WHERE y.patient_id IS NULL
UNION ALL
SELECT 'Appointment.doctor_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Appointment x LEFT JOIN Doctor y ON y.doctor_id = x.doctor_id WHERE y.doctor_id IS NULL
UNION ALL
SELECT 'Appointment.clinic_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Appointment x LEFT JOIN Clinic y ON y.clinic_id = x.clinic_id WHERE y.clinic_id IS NULL
UNION ALL
SELECT 'VisitDiagnosis.appointment_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM VisitDiagnosis x LEFT JOIN Appointment y ON y.appointment_id = x.appointment_id WHERE y.appointment_id IS NULL
UNION ALL
SELECT 'VisitDiagnosis.diagnosis_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM VisitDiagnosis x LEFT JOIN Diagnosis y ON y.diagnosis_id = x.diagnosis_id WHERE y.diagnosis_id IS NULL
UNION ALL
SELECT 'Prescription.appointment_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Prescription x LEFT JOIN Appointment y ON y.appointment_id = x.appointment_id WHERE y.appointment_id IS NULL
UNION ALL
SELECT 'PrescriptionItem.prescription_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM PrescriptionItem x LEFT JOIN Prescription y ON y.prescription_id = x.prescription_id WHERE y.prescription_id IS NULL
UNION ALL
SELECT 'PrescriptionItem.medication_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM PrescriptionItem x LEFT JOIN Medication y ON y.medication_id = x.medication_id WHERE y.medication_id IS NULL
UNION ALL
SELECT 'Referral.appointment_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Referral x LEFT JOIN Appointment y ON y.appointment_id = x.appointment_id WHERE y.appointment_id IS NULL
UNION ALL
SELECT 'Referral.referring_doctor_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Referral x LEFT JOIN Doctor y ON y.doctor_id = x.referring_doctor_id WHERE y.doctor_id IS NULL
UNION ALL
SELECT 'Referral.referred_doctor_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Referral x LEFT JOIN Doctor y ON y.doctor_id = x.referred_doctor_id WHERE y.doctor_id IS NULL
UNION ALL
SELECT 'Invoice.appointment_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Invoice x LEFT JOIN Appointment y ON y.appointment_id = x.appointment_id WHERE y.appointment_id IS NULL
UNION ALL
SELECT 'InvoiceLine.invoice_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM InvoiceLine x LEFT JOIN Invoice y ON y.invoice_id = x.invoice_id WHERE y.invoice_id IS NULL
UNION ALL
SELECT 'Payment.invoice_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM Payment x LEFT JOIN Invoice y ON y.invoice_id = x.invoice_id WHERE y.invoice_id IS NULL
UNION ALL
SELECT 'InsuranceClaim.invoice_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM InsuranceClaim x LEFT JOIN Invoice y ON y.invoice_id = x.invoice_id WHERE y.invoice_id IS NULL
UNION ALL
SELECT 'InsuranceClaim.provider_id' AS foreign_key, COUNT(*) AS orphans, 0 AS expected FROM InsuranceClaim x LEFT JOIN InsuranceProvider y ON y.provider_id = x.provider_id WHERE y.provider_id IS NULL;

-- 3. BUSINESS RULES (expected: 0 for every line)
SELECT 'invoice for a non-completed appointment' AS rule_check, COUNT(*) AS violations FROM Invoice i JOIN Appointment a ON a.appointment_id = i.appointment_id WHERE a.status <> 'completed'
UNION ALL SELECT 'prescription for a non-completed appointment', COUNT(*) FROM Prescription p JOIN Appointment a ON a.appointment_id = p.appointment_id WHERE a.status <> 'completed'
UNION ALL SELECT 'diagnosis for a non-completed appointment', COUNT(*) FROM VisitDiagnosis v JOIN Appointment a ON a.appointment_id = v.appointment_id WHERE a.status <> 'completed'
UNION ALL SELECT 'referral for a non-completed appointment', COUNT(*) FROM Referral r JOIN Appointment a ON a.appointment_id = r.appointment_id WHERE a.status <> 'completed'
UNION ALL SELECT 'completed appointment without an invoice', COUNT(*) FROM Appointment a LEFT JOIN Invoice i ON i.appointment_id = a.appointment_id WHERE a.status = 'completed' AND i.invoice_id IS NULL
UNION ALL SELECT 'invoice without lines', COUNT(*) FROM Invoice i LEFT JOIN InvoiceLine l ON l.invoice_id = i.invoice_id WHERE l.invoice_id IS NULL
UNION ALL SELECT 'invoice total <> sum of its lines', COUNT(*) FROM Invoice i JOIN (SELECT invoice_id, SUM(line_amount) AS s FROM InvoiceLine GROUP BY invoice_id) l ON l.invoice_id = i.invoice_id WHERE i.total_amount <> l.s
UNION ALL SELECT 'paid invoice whose completed payments <> total', COUNT(*) FROM Invoice i LEFT JOIN (SELECT invoice_id, SUM(amount) AS s FROM Payment WHERE payment_status = 'completed' GROUP BY invoice_id) p ON p.invoice_id = i.invoice_id WHERE i.invoice_status = 'paid' AND (p.s IS NULL OR p.s <> i.total_amount)
UNION ALL SELECT 'claim without valid policy on visit date', COUNT(*) FROM InsuranceClaim c JOIN Invoice i ON i.invoice_id = c.invoice_id JOIN Appointment a ON a.appointment_id = i.appointment_id LEFT JOIN PatientInsurance pi ON pi.patient_id = a.patient_id AND pi.provider_id = c.provider_id AND i.invoice_date BETWEEN pi.valid_from AND pi.valid_until WHERE pi.patient_insurance_id IS NULL
UNION ALL SELECT 'doctor double-booked at the same start time', COUNT(*) FROM (SELECT doctor_id, appointment_start FROM Appointment GROUP BY doctor_id, appointment_start HAVING COUNT(*) > 1) d
UNION ALL SELECT 'appointment outside the doctor schedule (clinic/weekday)', COUNT(*) FROM Appointment a LEFT JOIN DoctorSchedule s ON s.doctor_id = a.doctor_id AND s.clinic_id = a.clinic_id AND s.day_of_week = WEEKDAY(a.appointment_start) + 1 WHERE s.schedule_id IS NULL;

-- 4. DISTRIBUTIONS (for the report)
SELECT status, COUNT(*) AS appointments, ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM Appointment), 1) AS pct FROM Appointment GROUP BY status;
SELECT invoice_status, billing_type, COUNT(*) AS invoices FROM Invoice GROUP BY invoice_status, billing_type ORDER BY invoice_status, billing_type;
SELECT MIN(appointment_start) AS first_appointment, MAX(appointment_start) AS last_appointment FROM Appointment;

-- 5. REFRESH OPTIMISER STATISTICS (do this once before any Part 4 timing)
ANALYZE TABLE City;
ANALYZE TABLE Specialty;
ANALYZE TABLE Clinic;
ANALYZE TABLE Doctor;
ANALYZE TABLE DoctorSchedule;
ANALYZE TABLE Patient;
ANALYZE TABLE InsuranceProvider;
ANALYZE TABLE PatientInsurance;
ANALYZE TABLE Diagnosis;
ANALYZE TABLE Medication;
ANALYZE TABLE Appointment;
ANALYZE TABLE VisitDiagnosis;
ANALYZE TABLE Prescription;
ANALYZE TABLE PrescriptionItem;
ANALYZE TABLE Referral;
ANALYZE TABLE Invoice;
ANALYZE TABLE InvoiceLine;
ANALYZE TABLE Payment;
ANALYZE TABLE InsuranceClaim;

-- 6. TABLE SIZES (data + index, in MB) - useful for Part 3 and Part 5 of the report
SELECT table_name, table_rows AS approx_rows, ROUND(data_length / 1048576) AS data_mb, ROUND(index_length / 1048576) AS index_mb
FROM information_schema.tables WHERE table_schema = 'healthcare_project' ORDER BY data_length DESC;
