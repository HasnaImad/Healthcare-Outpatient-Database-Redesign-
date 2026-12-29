-- ============================================================================
-- load_data_rest.sql  -  resume the load from Appointment onward
-- (City ... Medication were already loaded successfully by load_data.sql)
-- Safe to re-run: each table is emptied first, so a half-finished load never leaves duplicates.
-- ============================================================================
USE healthcare_project;

SET foreign_key_checks = 0;
SET unique_checks = 0;
SET autocommit = 0;


TRUNCATE TABLE Appointment;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/appointment.csv'
INTO TABLE Appointment
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(appointment_id, patient_id, doctor_id, clinic_id, appointment_start, appointment_end, status, booking_channel);
COMMIT;

TRUNCATE TABLE VisitDiagnosis;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/visitdiagnosis.csv'
INTO TABLE VisitDiagnosis
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(appointment_id, diagnosis_id, is_primary);
COMMIT;

TRUNCATE TABLE Prescription;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/prescription.csv'
INTO TABLE Prescription
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(prescription_id, appointment_id, prescribed_at, notes);
COMMIT;

TRUNCATE TABLE PrescriptionItem;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/prescriptionitem.csv'
INTO TABLE PrescriptionItem
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(prescription_id, line_no, medication_id, dosage, frequency, duration_days, quantity);
COMMIT;

TRUNCATE TABLE Referral;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/referral.csv'
INTO TABLE Referral
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(referral_id, appointment_id, referring_doctor_id, referred_doctor_id, referral_date, reason);
COMMIT;

TRUNCATE TABLE Invoice;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/invoice.csv'
INTO TABLE Invoice
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(invoice_id, appointment_id, invoice_date, total_amount, billing_type, invoice_status);
COMMIT;

TRUNCATE TABLE InvoiceLine;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/invoiceline.csv'
INTO TABLE InvoiceLine
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(invoice_id, line_no, description, quantity, unit_price, line_amount);
COMMIT;

TRUNCATE TABLE Payment;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/payment.csv'
INTO TABLE Payment
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(payment_id, invoice_id, payment_date, amount, payment_method, payment_status);
COMMIT;

TRUNCATE TABLE InsuranceClaim;
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/insuranceclaim.csv'
INTO TABLE InsuranceClaim
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(claim_id, invoice_id, provider_id, claim_date, claimed_amount, approved_amount, claim_status);
COMMIT;

SET unique_checks = 1;
SET foreign_key_checks = 1;
SET autocommit = 1;

SELECT 'Load finished - now run validate.sql' AS next_step;
