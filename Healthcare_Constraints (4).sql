CREATE DATABASE IF NOT EXISTS healthcare_project;
USE healthcare_project;

SET SESSION default_storage_engine = InnoDB;

CREATE TABLE City (
    city_id TINYINT UNSIGNED PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Clinic (
    clinic_id SMALLINT UNSIGNED PRIMARY KEY,
    city_id TINYINT UNSIGNED NOT NULL,
    clinic_name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    FOREIGN KEY (city_id) REFERENCES City(city_id)
);

CREATE TABLE Specialty (
    specialty_id TINYINT UNSIGNED PRIMARY KEY,
    specialty_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Doctor (
    doctor_id SMALLINT UNSIGNED PRIMARY KEY,
    specialty_id TINYINT UNSIGNED NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    license_number VARCHAR(30) NOT NULL UNIQUE,
    phone VARCHAR(20),
    FOREIGN KEY (specialty_id) REFERENCES Specialty(specialty_id)
);

CREATE TABLE DoctorSchedule (
    schedule_id INT UNSIGNED PRIMARY KEY,
    doctor_id SMALLINT UNSIGNED NOT NULL,
    clinic_id SMALLINT UNSIGNED NOT NULL,
    day_of_week TINYINT UNSIGNED NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (clinic_id) REFERENCES Clinic(clinic_id),
    CHECK (day_of_week BETWEEN 1 AND 7),
    CHECK (end_time > start_time),
    UNIQUE (doctor_id, clinic_id, day_of_week, start_time)
);

CREATE TABLE Patient (
    patient_id INT UNSIGNED PRIMARY KEY,
    emirates_id CHAR(18) NOT NULL UNIQUE,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender CHAR(1),
    phone VARCHAR(20) NOT NULL UNIQUE,
    CHECK (REGEXP_LIKE(emirates_id, '^784-[0-9]{4}-[0-9]{7}-[0-9]$')),
    CHECK (gender IN ('M','F','O') OR gender IS NULL)
);

CREATE TABLE InsuranceProvider (
    provider_id SMALLINT UNSIGNED PRIMARY KEY,
    provider_name VARCHAR(100) NOT NULL UNIQUE,
    contact_phone VARCHAR(20),
    contact_email VARCHAR(100)
);

CREATE TABLE PatientInsurance (
    patient_insurance_id INT UNSIGNED PRIMARY KEY,
    patient_id INT UNSIGNED NOT NULL,
    provider_id SMALLINT UNSIGNED NOT NULL,
    policy_number VARCHAR(50) NOT NULL,
    valid_from DATE NOT NULL,
    valid_until DATE NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (provider_id) REFERENCES InsuranceProvider(provider_id),
    UNIQUE (provider_id, policy_number),
    CHECK (valid_until >= valid_from)
);

CREATE TABLE Appointment (
    appointment_id BIGINT UNSIGNED PRIMARY KEY,
    patient_id INT UNSIGNED NOT NULL,
    doctor_id SMALLINT UNSIGNED NOT NULL,
    clinic_id SMALLINT UNSIGNED NOT NULL,
    appointment_start DATETIME NOT NULL,
    appointment_end DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL,
    booking_channel VARCHAR(20) NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (clinic_id) REFERENCES Clinic(clinic_id),
    CHECK (appointment_end > appointment_start),
    CHECK (status IN ('scheduled','completed','cancelled','no_show')),
    CHECK (booking_channel IN ('mobile_app','call_centre','front_desk'))
);

CREATE TABLE Diagnosis (
    diagnosis_id INT UNSIGNED PRIMARY KEY,
    diagnosis_code VARCHAR(20) NOT NULL UNIQUE,
    diagnosis_name VARCHAR(150) NOT NULL
);

CREATE TABLE VisitDiagnosis (
    appointment_id BIGINT UNSIGNED NOT NULL,
    diagnosis_id INT UNSIGNED NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (appointment_id, diagnosis_id),
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id),
    FOREIGN KEY (diagnosis_id) REFERENCES Diagnosis(diagnosis_id)
);

CREATE TABLE Medication (
    medication_id INT UNSIGNED PRIMARY KEY,
    medication_name VARCHAR(100) NOT NULL,
    strength VARCHAR(30),
    dosage_form VARCHAR(30)
);

CREATE TABLE Prescription (
    prescription_id BIGINT UNSIGNED PRIMARY KEY,
    appointment_id BIGINT UNSIGNED NOT NULL,
    prescribed_at DATETIME NOT NULL,
    notes VARCHAR(255),
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id)
);

CREATE TABLE PrescriptionItem (
    prescription_id BIGINT UNSIGNED NOT NULL,
    line_no SMALLINT UNSIGNED NOT NULL,
    medication_id INT UNSIGNED NOT NULL,
    dosage VARCHAR(100) NOT NULL,
    frequency VARCHAR(50) NOT NULL,
    duration_days SMALLINT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    PRIMARY KEY (prescription_id, line_no),
    FOREIGN KEY (prescription_id) REFERENCES Prescription(prescription_id),
    FOREIGN KEY (medication_id) REFERENCES Medication(medication_id),
    CHECK (line_no > 0),
    CHECK (duration_days > 0),
    CHECK (quantity > 0)
);

CREATE TABLE Referral (
    referral_id BIGINT UNSIGNED PRIMARY KEY,
    appointment_id BIGINT UNSIGNED NOT NULL,
    referring_doctor_id SMALLINT UNSIGNED NOT NULL,
    referred_doctor_id SMALLINT UNSIGNED NOT NULL,
    referral_date DATE NOT NULL,
    reason VARCHAR(255),
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id),
    FOREIGN KEY (referring_doctor_id) REFERENCES Doctor(doctor_id),
    FOREIGN KEY (referred_doctor_id) REFERENCES Doctor(doctor_id),
    CHECK (referring_doctor_id <> referred_doctor_id)
);

CREATE TABLE Invoice (
    invoice_id BIGINT UNSIGNED PRIMARY KEY,
    appointment_id BIGINT UNSIGNED NOT NULL UNIQUE,
    invoice_date DATE NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    billing_type VARCHAR(20) NOT NULL,
    invoice_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id),
    CHECK (total_amount >= 0),
    CHECK (billing_type IN ('self_pay','insurance')),
    CHECK (invoice_status IN ('unpaid','partially_paid','paid','cancelled'))
);

CREATE TABLE InvoiceLine (
    invoice_id BIGINT UNSIGNED NOT NULL,
    line_no SMALLINT UNSIGNED NOT NULL,
    description VARCHAR(150) NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_amount DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (invoice_id, line_no),
    FOREIGN KEY (invoice_id) REFERENCES Invoice(invoice_id),
    CHECK (line_no > 0),
    CHECK (quantity > 0),
    CHECK (unit_price >= 0),
    CHECK (line_amount = ROUND(quantity * unit_price, 2))
);

CREATE TABLE Payment (
    payment_id BIGINT UNSIGNED PRIMARY KEY,
    invoice_id BIGINT UNSIGNED NOT NULL,
    payment_date DATETIME NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(20) NOT NULL,
    payment_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES Invoice(invoice_id),
    CHECK (amount > 0),
    CHECK (payment_method IN ('cash','card','bank_transfer','insurance')),
    CHECK (payment_status IN ('pending','completed','failed','refunded'))
);

CREATE TABLE InsuranceClaim (
    claim_id BIGINT UNSIGNED PRIMARY KEY,
    invoice_id BIGINT UNSIGNED NOT NULL,
    provider_id SMALLINT UNSIGNED NOT NULL,
    claim_date DATE NOT NULL,
    claimed_amount DECIMAL(10,2) NOT NULL,
    approved_amount DECIMAL(10,2),
    claim_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES Invoice(invoice_id),
    FOREIGN KEY (provider_id) REFERENCES InsuranceProvider(provider_id),
    CHECK (claimed_amount > 0),
    CHECK (approved_amount IS NULL OR (approved_amount >= 0 AND approved_amount <= claimed_amount)),
    CHECK (claim_status IN ('submitted','under_review','approved','rejected','paid'))
);


-- BUSINESS RULES THAT REQUIRE MORE THAN CHECK CONSTRAINTS
-- 1. Only completed appointments should have prescriptions and invoices.
-- 2. Prevent overlapping bookings and check that the doctor works at the clinic.
-- 3. Keep Invoice.total_amount equal to the sum of its InvoiceLine amounts.
-- 4. Check valid insurance coverage before submitting claims.
-- These need application logic, triggers, or procedures.
