-- ============================================================================
-- load_data.sql  -  bulk-load the generated CSVs into healthcare_project
-- Prerequisite: all 19 CSV files are in the MySQL Uploads folder (secure_file_priv):
--   C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/
-- Run the whole script in Workbench. The Output panel shows the time of each load
-- (write these down for the report). Parents are loaded before children.
-- ============================================================================
USE healthcare_project;

-- Speed-up settings for the load only (turned back on at the end).
SET foreign_key_checks = 0;
SET unique_checks = 0;
SET autocommit = 0;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/city.csv'
INTO TABLE City
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(city_id, city_name);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/specialty.csv'
INTO TABLE Specialty
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(specialty_id, specialty_name);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/clinic.csv'
INTO TABLE Clinic
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(clinic_id, city_id, clinic_name, address, phone);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/doctor.csv'
INTO TABLE Doctor
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(doctor_id, specialty_id, first_name, last_name, license_number, phone);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/doctorschedule.csv'
INTO TABLE DoctorSchedule
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(schedule_id, doctor_id, clinic_id, day_of_week, start_time, end_time);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/patient.csv'
INTO TABLE Patient
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(patient_id, emirates_id, first_name, last_name, date_of_birth, gender, phone);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/insuranceprovider.csv'
INTO TABLE InsuranceProvider
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(provider_id, provider_name, contact_phone, contact_email);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/patientinsurance.csv'
INTO TABLE PatientInsurance
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(patient_insurance_id, patient_id, provider_id, policy_number, valid_from, valid_until);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/diagnosis.csv'
INTO TABLE Diagnosis
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(diagnosis_id, diagnosis_code, diagnosis_name);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/medication.csv'
INTO TABLE Medication
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(medication_id, medication_name, strength, dosage_form);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/appointment.csv'
INTO TABLE Appointment
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(appointment_id, patient_id, doctor_id, clinic_id, appointment_start, appointment_end, status, booking_channel);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/visitdiagnosis.csv'
INTO TABLE VisitDiagnosis
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(appointment_id, diagnosis_id, is_primary);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/prescription.csv'
INTO TABLE Prescription
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(prescription_id, appointment_id, prescribed_at, notes);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/prescriptionitem.csv'
INTO TABLE PrescriptionItem
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(prescription_id, line_no, medication_id, dosage, frequency, duration_days, quantity);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/referral.csv'
INTO TABLE Referral
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(referral_id, appointment_id, referring_doctor_id, referred_doctor_id, referral_date, reason);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/invoice.csv'
INTO TABLE Invoice
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(invoice_id, appointment_id, invoice_date, total_amount, billing_type, invoice_status);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/invoiceline.csv'
INTO TABLE InvoiceLine
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(invoice_id, line_no, description, quantity, unit_price, line_amount);
COMMIT;

LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/payment.csv'
INTO TABLE Payment
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
(payment_id, invoice_id, payment_date, amount, payment_method, payment_status);
COMMIT;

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
