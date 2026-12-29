#!/usr/bin/env python3
"""
Healthcare project - Part 2: synthetic data generator
=====================================================
Writes one CSV per table (parents first) for the schema in Healthcare_Constraints.sql.

Usage (PowerShell):
    python generate_data.py --out C:\\ADB_Project\\csv
    python generate_data.py --out C:\\ADB_Project\\csv_test --scale 0.02     # quick test run

Everything is driven by a fixed random seed, so re-running gives identical data.
Memory-friendly: big tables are written in chunks and strings are only built per chunk.
"""
import argparse
import json
import os
import time

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# Global settings
# ----------------------------------------------------------------------------
TODAY = np.datetime64("2026-11-16", "D")       # "current date" of the dataset
START = np.datetime64("2025-01-06", "D")       # first appointment week (a Monday)
WEEKS = 104                                    # 2 years of appointments
SLOTS = 24                                     # 20-minute slots in an 8-hour shift
SLOT_SEC = 20 * 60

N_CITY, N_CLINIC, N_SPEC, N_DOCTOR, N_PROVIDER = 5, 40, 25, 2000, 12
N_DX, N_MED = 300, 300
BASE_PATIENTS, BASE_APPTS, BASE_REFERRALS = 250_000, 3_000_000, 100_000

# ----------------------------------------------------------------------------
# Lookup data
# ----------------------------------------------------------------------------
CITIES = ["Sharjah", "Dubai", "Abu Dhabi", "Ajman", "Ras Al Khaimah"]
SPECIALTIES = [
    "General Practice", "Family Medicine", "Pediatrics", "Internal Medicine", "Cardiology",
    "Dermatology", "Orthopedics", "Gynecology", "Obstetrics", "ENT", "Ophthalmology",
    "Neurology", "Psychiatry", "Urology", "Gastroenterology", "Endocrinology", "Pulmonology",
    "Nephrology", "Oncology", "Rheumatology", "Dentistry", "Physiotherapy", "Radiology",
    "Emergency Medicine", "General Surgery",
]
FIRST = ["Mohammed", "Ahmed", "Ali", "Omar", "Khalid", "Hassan", "Yousef", "Ibrahim", "Saeed", "Rashid",
         "Sultan", "Hamad", "Majid", "Faisal", "Tariq", "Zayed", "Nasser", "Salem", "Adel", "Karim",
         "Fatima", "Aisha", "Mariam", "Noura", "Hessa", "Latifa", "Shamsa", "Maitha", "Salma", "Layla",
         "Reem", "Dana", "Huda", "Amal", "Sara", "Rania", "Yasmin", "Nadia", "Lina", "Haya",
         "John", "David", "Michael", "Priya", "Anil", "Ravi", "Sunita", "Maria", "Elena", "Chen"]
LAST = ["Al Kadi", "Al Mansoori", "Al Nuaimi", "Al Shamsi", "Al Suwaidi", "Al Zaabi", "Al Falasi", "Al Hashimi",
        "Al Ketbi", "Al Dhaheri", "Al Mazrouei", "Al Qasimi", "Al Marri", "Al Muhairi", "Al Blooshi",
        "Khan", "Sharma", "Patel", "Nair", "Menon", "Hussain", "Rahman", "Siddiqui", "Farouk", "Haddad",
        "Khoury", "Nasr", "Saleh", "Mahmoud", "Abdullah", "Smith", "Johnson", "Garcia", "Santos", "Wang"]
STREETS = ["Corniche", "Al Wahda", "Sheikh Zayed", "Al Khan", "Al Majaz", "Rolla", "Muroor", "Al Nahda",
           "University City", "Al Qasba", "Khalid", "Airport"]
PROVIDERS = ["Daman", "Thiqa", "Neuron", "Sukoon", "AXA Gulf", "Allianz Care", "Cigna", "Bupa Global",
             "MetLife", "Orient Insurance", "Nextcare", "GIG Gulf"]

DX_REAL = [
    ("J06.9", "Acute upper respiratory infection"), ("I10", "Essential hypertension"),
    ("E11.9", "Type 2 diabetes mellitus"), ("J45.9", "Asthma"), ("K29.7", "Gastritis"),
    ("M54.5", "Low back pain"), ("R51", "Headache"), ("J02.9", "Acute pharyngitis"),
    ("N39.0", "Urinary tract infection"), ("L20.9", "Atopic dermatitis"), ("H10.9", "Conjunctivitis"),
    ("K21.9", "Gastro-oesophageal reflux disease"), ("E78.5", "Hyperlipidaemia"), ("F41.9", "Anxiety disorder"),
    ("F32.9", "Depressive episode"), ("G43.9", "Migraine"), ("M25.5", "Joint pain"), ("J30.4", "Allergic rhinitis"),
    ("A09", "Gastroenteritis"), ("B34.9", "Viral infection"), ("D50.9", "Iron deficiency anaemia"),
    ("E03.9", "Hypothyroidism"), ("R07.4", "Chest pain"), ("R10.4", "Abdominal pain"), ("L30.9", "Dermatitis"),
    ("H66.9", "Otitis media"), ("J20.9", "Acute bronchitis"), ("M79.1", "Myalgia"), ("S93.4", "Ankle sprain"),
    ("Z00.0", "General medical examination"), ("Z23", "Immunisation encounter"), ("N76.0", "Acute vaginitis"),
    ("K02.9", "Dental caries"), ("K04.7", "Dental abscess"), ("M17.9", "Osteoarthritis of knee"),
    ("I25.9", "Chronic ischaemic heart disease"), ("E66.9", "Obesity"), ("G47.0", "Insomnia"),
    ("L70.0", "Acne vulgaris"), ("R05", "Cough"),
]
DX_SYSTEMS = ["Cardiovascular", "Respiratory", "Digestive", "Musculoskeletal", "Skin", "Eye", "Ear",
              "Urinary", "Nervous system", "Endocrine", "Blood", "Mental health", "Reproductive"]
DX_QUALS = ["acute episode", "chronic condition", "unspecified", "follow-up", "mild", "moderate", "severe",
            "recurrent", "post-operative", "congenital", "infectious", "allergic", "inflammatory",
            "degenerative", "traumatic", "functional", "drug-induced", "idiopathic", "screening", "rehabilitation"]

MED_BASE = [
    ("Paracetamol", "Tablet"), ("Ibuprofen", "Tablet"), ("Metformin", "Tablet"), ("Atorvastatin", "Tablet"),
    ("Amlodipine", "Tablet"), ("Losartan", "Tablet"), ("Cetirizine", "Tablet"), ("Loratadine", "Tablet"),
    ("Azithromycin", "Tablet"), ("Ciprofloxacin", "Tablet"), ("Prednisolone", "Tablet"), ("Levothyroxine", "Tablet"),
    ("Aspirin", "Tablet"), ("Clopidogrel", "Tablet"), ("Bisoprolol", "Tablet"), ("Gliclazide", "Tablet"),
    ("Montelukast", "Tablet"), ("Pantoprazole", "Tablet"), ("Diclofenac", "Tablet"), ("Naproxen", "Tablet"),
    ("Sertraline", "Tablet"), ("Escitalopram", "Tablet"), ("Lisinopril", "Tablet"), ("Simvastatin", "Tablet"),
    ("Furosemide", "Tablet"), ("Metoprolol", "Tablet"), ("Hydroxyzine", "Tablet"),
    ("Amoxicillin", "Capsule"), ("Omeprazole", "Capsule"), ("Doxycycline", "Capsule"), ("Fluoxetine", "Capsule"),
    ("Esomeprazole", "Capsule"), ("Gabapentin", "Capsule"), ("Pregabalin", "Capsule"),
    ("Paracetamol Syrup", "Syrup"), ("Ibuprofen Syrup", "Syrup"), ("Amoxicillin Syrup", "Syrup"),
    ("Cough Syrup", "Syrup"), ("Lactulose", "Syrup"), ("Cetirizine Syrup", "Syrup"),
    ("Salbutamol Syrup", "Syrup"), ("Domperidone Syrup", "Syrup"),
    ("Hydrocortisone Cream", "Cream"), ("Clotrimazole Cream", "Cream"), ("Fusidic Acid Cream", "Cream"),
    ("Betamethasone Cream", "Cream"), ("Mupirocin Ointment", "Cream"),
    ("Salbutamol Inhaler", "Inhaler"), ("Budesonide Inhaler", "Inhaler"), ("Fluticasone Inhaler", "Inhaler"),
    ("Insulin Glargine", "Injection"), ("Ceftriaxone", "Injection"), ("Vitamin B12", "Injection"),
    ("Diclofenac Injection", "Injection"),
    ("Chloramphenicol Eye Drops", "Drops"), ("Ofloxacin Ear Drops", "Drops"),
    ("Xylometazoline Nasal Drops", "Drops"), ("Latanoprost Eye Drops", "Drops"),
    ("Tobramycin Eye Drops", "Drops"), ("Ketorolac Eye Drops", "Drops"),
]
FORMS = ["Tablet", "Capsule", "Syrup", "Cream", "Inhaler", "Injection", "Drops"]
STRENGTHS = {
    "Tablet": ["5 mg", "10 mg", "20 mg", "40 mg", "500 mg"],
    "Capsule": ["20 mg", "50 mg", "100 mg", "250 mg", "500 mg"],
    "Syrup": ["100 mg/5 ml", "125 mg/5 ml", "250 mg/5 ml", "5 mg/5 ml", "200 mg/5 ml"],
    "Cream": ["0.1%", "0.5%", "1%", "2%", "2.5%"],
    "Inhaler": ["50 mcg", "100 mcg", "200 mcg", "250 mcg", "400 mcg"],
    "Injection": ["1 g", "2 g", "10 mg/ml", "100 units/ml", "1000 mcg"],
    "Drops": ["0.3%", "0.5%", "1%", "0.05%", "0.1%"],
}
DOSAGE = {
    "Tablet": ["1 tablet", "2 tablets"], "Capsule": ["1 capsule", "2 capsules"], "Syrup": ["5 ml", "10 ml"],
    "Cream": ["Apply a thin layer", "Apply to affected area"], "Inhaler": ["1 puff", "2 puffs"],
    "Injection": ["1 injection", "1 dose"], "Drops": ["1 drop", "2 drops"],
}
FREQ = ["Once daily", "Twice daily", "Three times daily", "Every 8 hours", "As needed"]
FREQ_TIMES = np.array([1, 2, 3, 3, 1])
DURATIONS = np.array([3, 5, 7, 10, 14, 30])
RX_NOTES = ["Take after meals", "Complete the full course", "Avoid alcohol", "Drink plenty of fluids",
            "Review if symptoms persist", "Take with water", "Do not exceed the stated dose", "Store in a cool place"]
REFERRAL_REASONS = ["Specialist opinion required", "Further investigation needed", "Persistent symptoms",
                    "Second opinion requested", "Follow-up with specialist", "Surgical assessment",
                    "Complex case review", "Imaging and diagnostics"]
LINE_DESC = ["Consultation fee", "Laboratory test", "Imaging (X-ray / ultrasound)", "Medication dispensed",
             "Minor procedure", "Medical supplies"]
# consultation fee in cents, one value per specialty (25)
FEE_BY_SPEC = np.array([15000, 15000, 20000, 20000, 35000, 30000, 30000, 28000, 28000, 25000, 25000, 32000, 32000,
                        27000, 29000, 29000, 28000, 30000, 40000, 31000, 18000, 15000, 22000, 35000, 38000],
                       dtype=np.int64)
assert len(FEE_BY_SPEC) == N_SPEC
assert len(DX_REAL) + len(DX_SYSTEMS) * len(DX_QUALS) == N_DX


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def to_csv_compat(df, handle, date_format):
    kw = dict(header=False, index=False, na_rep="\\N", float_format="%.2f", date_format=date_format)
    try:
        df.to_csv(handle, lineterminator="\n", **kw)
    except TypeError:                      # old pandas
        df.to_csv(handle, line_terminator="\n", **kw)


class Writer:
    def __init__(self, folder):
        self.folder = folder
        self.counts = {}
        os.makedirs(folder, exist_ok=True)

    def table(self, name, cols, date_format=None, chunk=500_000):
        t0 = time.time()
        n = len(next(iter(cols.values())))
        with open(os.path.join(self.folder, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            for s in range(0, n, chunk):
                df = pd.DataFrame({k: v[s:s + chunk] for k, v in cols.items()})
                to_csv_compat(df, f, date_format)
        self.counts[name] = n
        print(f"  {name:<18}{n:>12,} rows   ({time.time() - t0:5.1f}s)", flush=True)


class Cat:
    """Lazy categorical column: stores small integer codes, builds the strings only per chunk (saves RAM)."""
    def __init__(self, options, codes):
        self.options = np.array(options, dtype=object)
        self.codes = np.asarray(codes)

    def __len__(self):
        return self.codes.size

    def __getitem__(self, sl):
        return self.options[self.codes[sl]]


def S(a):
    """numpy array -> pandas string Series (used for vectorised string building)."""
    return pd.Series(a).astype(str)


def pick(rng, options, n):
    arr = np.array(options, dtype=object)
    return arr[rng.integers(0, len(arr), n)]


def sample_unique(rng, space, n):
    keys = np.unique(rng.integers(0, space, int(n * 1.2) + 1000))
    while keys.size < n:
        keys = np.union1d(keys, rng.integers(0, space, n // 5 + 1000))
    rng.shuffle(keys)
    return keys[:n]


def money(cents):
    return cents.astype(np.int64) / 100.0


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="csv_out", help="output folder for the CSV files")
    ap.add_argument("--scale", type=float, default=1.0, help="1.0 = full size; 0.02 = quick test")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    assert (START.astype("int64") + 3) % 7 == 0, "START must be a Monday"
    rng = np.random.default_rng(args.seed)
    W = Writer(args.out)
    t_all = time.time()
    n_pat = max(int(BASE_PATIENTS * args.scale), 1000)
    n_appt = max(int(BASE_APPTS * args.scale), 10_000)
    print(f"Generating into {args.out}  (scale={args.scale}, seed={args.seed})\n", flush=True)

    # ---------------- City / Specialty / Clinic / Doctor ----------------
    W.table("city", {"city_id": np.arange(1, N_CITY + 1), "city_name": np.array(CITIES)})
    W.table("specialty", {"specialty_id": np.arange(1, N_SPEC + 1), "specialty_name": np.array(SPECIALTIES)})

    cl_id = np.arange(1, N_CLINIC + 1)
    cl_city = (cl_id - 1) // 8 + 1
    cl_name = ("HealthFirst " + S(np.array(CITIES)[cl_city - 1]) + " Clinic " + S((cl_id - 1) % 8 + 1)).to_numpy()
    cl_addr = ("Building " + S(rng.integers(1, 400, N_CLINIC)) + " " + S(pick(rng, STREETS, N_CLINIC)) + " Street "
               + S(np.array(CITIES)[cl_city - 1])).to_numpy()
    cl_phone = ("06" + S(rng.integers(5000000, 5999999, N_CLINIC))).to_numpy()
    W.table("clinic", {"clinic_id": cl_id, "city_id": cl_city, "clinic_name": cl_name,
                       "address": cl_addr, "phone": cl_phone})

    d_id = np.arange(1, N_DOCTOR + 1)
    d_spec = (d_id - 1) // (N_DOCTOR // N_SPEC) + 1                      # 80 doctors per specialty
    W.table("doctor", {
        "doctor_id": d_id, "specialty_id": d_spec,
        "first_name": pick(rng, FIRST, N_DOCTOR), "last_name": pick(rng, LAST, N_DOCTOR),
        "license_number": ("LIC-" + S(d_id).str.zfill(6)).to_numpy(),
        "phone": ("05" + S(rng.integers(0, 9, N_DOCTOR)) + S(rng.integers(1000000, 9999999, N_DOCTOR))).to_numpy(),
    })

    # ---------------- DoctorSchedule ----------------
    home = (d_id - 1) % N_CLINIC + 1                                      # 50 doctors per clinic
    perm = np.argsort(rng.random((N_DOCTOR, 7)), axis=1) + 1              # random order of days 1..7
    shift = rng.integers(0, 2, N_DOCTOR)                                  # 0 = 08-16, 1 = 12-20
    sh_start = np.where(shift == 0, 8, 12)
    s_doc = [np.repeat(d_id, 5)]
    s_cl = [np.repeat(home, 5)]
    s_dow = [perm[:, :5].reshape(-1)]
    s_hr = [np.repeat(sh_start, 5)]
    second = np.flatnonzero(rng.random(N_DOCTOR) < 0.30)                  # 30% also work one day elsewhere
    other = (home[second] - 1 + rng.integers(1, N_CLINIC, second.size)) % N_CLINIC + 1
    s_doc.append(d_id[second]); s_cl.append(other); s_dow.append(perm[second, 5]); s_hr.append(sh_start[second])
    s_doc = np.concatenate(s_doc); s_cl = np.concatenate(s_cl)
    s_dow = np.concatenate(s_dow); s_hr = np.concatenate(s_hr)
    o = np.lexsort((s_dow, s_cl, s_doc))
    s_doc, s_cl, s_dow, s_hr = s_doc[o], s_cl[o], s_dow[o], s_hr[o]
    n_sched = s_doc.size
    W.table("doctorschedule", {
        "schedule_id": np.arange(1, n_sched + 1), "doctor_id": s_doc, "clinic_id": s_cl, "day_of_week": s_dow,
        "start_time": np.array(["08:00:00", "12:00:00"])[(s_hr == 12).astype(int)],
        "end_time": np.array(["16:00:00", "20:00:00"])[(s_hr == 12).astype(int)],
    })

    # ---------------- Patient ----------------
    p_id = np.arange(1, n_pat + 1)
    age = np.clip(rng.normal(34, 20, n_pat), 0, 92).astype(int)
    b_year = 2026 - age
    dob = ((b_year - 1970).astype("datetime64[Y]").astype("datetime64[M]")
           + rng.integers(0, 12, n_pat).astype("timedelta64[M]")).astype("datetime64[D]") \
        + rng.integers(0, 28, n_pat).astype("timedelta64[D]")
    eid = ("784-" + S(b_year) + "-" + S(p_id).str.zfill(7) + "-" + S(p_id % 10)).to_numpy()
    prefix = np.array(["050", "052", "054", "055", "056", "058"])[p_id % 6]
    phone = (S(prefix) + S((p_id * 7919) % 10_000_000).str.zfill(7)).to_numpy()
    r = rng.random(n_pat)
    gender = np.where(r < 0.49, "M", np.where(r < 0.985, "F", np.where(r < 0.995, "O", None))).astype(object)
    W.table("patient", {
        "patient_id": p_id, "emirates_id": eid, "first_name": pick(rng, FIRST, n_pat),
        "last_name": pick(rng, LAST, n_pat), "date_of_birth": dob, "gender": gender, "phone": phone,
    }, date_format="%Y-%m-%d")
    del eid, phone, dob, gender

    # ---------------- InsuranceProvider / PatientInsurance ----------------
    pv_id = np.arange(1, N_PROVIDER + 1)
    W.table("insuranceprovider", {
        "provider_id": pv_id, "provider_name": np.array(PROVIDERS),
        "contact_phone": ("04" + S(rng.integers(3000000, 3999999, N_PROVIDER))).to_numpy(),
        "contact_email": ("claims" + S(pv_id) + "@insurer" + S(pv_id) + ".ae").to_numpy(),
    })
    NAT = np.datetime64("NaT", "D")
    has1 = rng.random(n_pat) < 0.75
    prov1 = np.zeros(n_pat + 1, dtype=np.int64); from1 = np.full(n_pat + 1, NAT); until1 = np.full(n_pat + 1, NAT)
    prov2 = np.zeros(n_pat + 1, dtype=np.int64); from2 = np.full(n_pat + 1, NAT); until2 = np.full(n_pat + 1, NAT)
    i1 = p_id[has1]
    prov1[i1] = rng.integers(1, N_PROVIDER + 1, i1.size)
    from1[i1] = np.datetime64("2023-01-01", "D") + rng.integers(0, 900, i1.size).astype("timedelta64[D]")
    dur1 = rng.choice([365, 730, 1095], i1.size, p=[0.3, 0.3, 0.4])
    until1[i1] = from1[i1] + (dur1 - 1).astype("timedelta64[D]")
    i2 = i1[rng.random(i1.size) < 0.10]                                   # 10% of insured have a 2nd policy
    prov2[i2] = (prov1[i2] - 1 + rng.integers(1, N_PROVIDER, i2.size)) % N_PROVIDER + 1
    from2[i2] = until1[i2] + np.timedelta64(1, "D")
    until2[i2] = from2[i2] + (rng.choice([365, 730], i2.size) - 1).astype("timedelta64[D]")
    pi_p = np.concatenate([i1, i2]); pi_prov = np.concatenate([prov1[i1], prov2[i2]])
    pi_from = np.concatenate([from1[i1], from2[i2]]); pi_until = np.concatenate([until1[i1], until2[i2]])
    o = np.argsort(pi_p, kind="stable")
    pi_p, pi_prov, pi_from, pi_until = pi_p[o], pi_prov[o], pi_from[o], pi_until[o]
    pi_id = np.arange(1, pi_p.size + 1)
    W.table("patientinsurance", {
        "patient_insurance_id": pi_id, "patient_id": pi_p, "provider_id": pi_prov,
        "policy_number": (S(pi_prov).str.zfill(2) + "-" + S(pi_id).str.zfill(8)).to_numpy(),
        "valid_from": pi_from, "valid_until": pi_until,
    }, date_format="%Y-%m-%d")
    del pi_p, pi_prov, pi_from, pi_until, pi_id

    # ---------------- Diagnosis / Medication ----------------
    dx_code = [c for c, _ in DX_REAL]; dx_name = [n for _, n in DX_REAL]
    k = 0
    for q in DX_QUALS:
        for sy in DX_SYSTEMS:
            k += 1
            dx_code.append(f"DX-{k:04d}"); dx_name.append(f"{sy} disorder - {q}")
    W.table("diagnosis", {"diagnosis_id": np.arange(1, N_DX + 1), "diagnosis_code": np.array(dx_code),
                          "diagnosis_name": np.array(dx_name)})

    med_name, med_str, med_form = [], [], []
    for j in range(N_MED):
        nm, fm = MED_BASE[j % len(MED_BASE)]
        med_name.append(nm); med_form.append(fm)
        med_str.append(STRENGTHS[fm][(j // len(MED_BASE)) % 5])
    med_form_code = np.array([FORMS.index(f) for f in med_form])
    W.table("medication", {"medication_id": np.arange(1, N_MED + 1), "medication_name": np.array(med_name),
                           "strength": np.array(med_str), "dosage_form": np.array(med_form)})

    # ---------------- Appointment ----------------
    print("  ... building appointments", flush=True)
    space = n_sched * WEEKS * SLOTS
    keys = sample_unique(rng, space, n_appt)                              # unique (doctor-shift, week, slot)
    slot = keys % SLOTS
    rest = keys // SLOTS
    week = rest % WEEKS
    srow = rest // WEEKS
    del keys, rest
    a_date = START + (week * 7 + (s_dow[srow] - 1)).astype("timedelta64[D]")
    a_start = a_date.astype("datetime64[s]") + (s_hr[srow] * 3600 + slot * SLOT_SEC).astype("timedelta64[s]")
    a_doc = s_doc[srow]; a_cl = s_cl[srow]
    del week, srow, slot, a_date
    o = np.argsort(a_start, kind="stable")                                # appointment_id follows time order
    a_start, a_doc, a_cl = a_start[o], a_doc[o], a_cl[o]
    del o
    a_id = np.arange(1, n_appt + 1)
    a_end = a_start + np.timedelta64(SLOT_SEC, "s")
    a_pat = np.where(rng.random(n_appt) < 0.40, rng.integers(1, n_pat // 5 + 1, n_appt),
                     rng.integers(1, n_pat + 1, n_appt))                  # 40% of visits from the 20% "frequent" patients
    day = a_start.astype("datetime64[D]")
    r = rng.random(n_appt)
    ST = np.array(["completed", "cancelled", "no_show", "scheduled"])
    st = np.where(r < 0.80, 0, np.where(r < 0.92, 1, 2))
    st = np.where(day <= TODAY, st, 3)                                    # future -> scheduled
    ch = rng.choice(3, n_appt, p=[0.45, 0.25, 0.30])
    W.table("appointment", {
        "appointment_id": a_id, "patient_id": a_pat, "doctor_id": a_doc, "clinic_id": a_cl,
        "appointment_start": a_start, "appointment_end": a_end, "status": Cat(ST, st),
        "booking_channel": Cat(["mobile_app", "call_centre", "front_desk"], ch),
    }, date_format="%Y-%m-%d %H:%M:%S")
    del a_end, ch, r

    comp = np.flatnonzero(st == 0)                                        # positions of completed appointments
    n_comp = comp.size
    c_id = a_id[comp]; c_pat = a_pat[comp]; c_doc = a_doc[comp]; c_start = a_start[comp]; c_day = day[comp]
    del a_id, a_pat, a_doc, a_cl, a_start, day, st, comp
    print(f"  ... completed appointments: {n_comp:,}", flush=True)

    # ---------------- VisitDiagnosis ----------------
    w = 1.0 / (np.arange(N_DX) + 3.0) ** 0.8
    cdf = np.cumsum(w / w.sum())
    dx1 = np.minimum(np.searchsorted(cdf, rng.random(n_comp)), N_DX - 1)
    two = rng.random(n_comp) < 0.30
    dx2 = (dx1[two] + rng.integers(1, N_DX, two.sum())) % N_DX            # always differs from dx1
    vd_app = np.concatenate([c_id, c_id[two]]); vd_dx = np.concatenate([dx1 + 1, dx2 + 1])
    vd_pri = np.concatenate([np.ones(n_comp, dtype=int), np.zeros(two.sum(), dtype=int)])
    o = np.lexsort((vd_dx, vd_app))
    W.table("visitdiagnosis", {"appointment_id": vd_app[o], "diagnosis_id": vd_dx[o], "is_primary": vd_pri[o]})
    del vd_app, vd_dx, vd_pri, o, dx1, dx2, two

    # ---------------- Prescription / PrescriptionItem ----------------
    has_rx = rng.random(n_comp) < 0.70
    rx_app = c_id[has_rx]
    n_rx = rx_app.size
    rx_id = np.arange(1, n_rx + 1)
    rx_at = c_start[has_rx] + rng.integers(300, 1200, n_rx).astype("timedelta64[s]")
    notes = np.where(rng.random(n_rx) < 0.40, None, pick(rng, RX_NOTES, n_rx)).astype(object)
    W.table("prescription", {"prescription_id": rx_id, "appointment_id": rx_app, "prescribed_at": rx_at,
                             "notes": notes}, date_format="%Y-%m-%d %H:%M:%S")
    del rx_app, rx_at, notes

    n_lines = rng.choice([1, 2, 3, 4], n_rx, p=[0.35, 0.35, 0.20, 0.10])
    tot = int(n_lines.sum())
    starts = np.cumsum(n_lines) - n_lines
    line_no = np.arange(tot) - np.repeat(starts, n_lines) + 1
    steps = np.array([s for s in range(1, N_MED) if s not in (100, 150, 200)])   # keeps meds in one Rx distinct
    m0 = rng.integers(0, N_MED, n_rx)
    stp = steps[rng.integers(0, steps.size, n_rx)]
    med = (np.repeat(m0, n_lines) + (line_no - 1) * np.repeat(stp, n_lines)) % N_MED
    form = med_form_code[med]
    dos_tab = np.array([DOSAGE[f] for f in FORMS], dtype=object)
    fidx = rng.choice(5, tot, p=[0.30, 0.35, 0.15, 0.05, 0.15])
    dur = DURATIONS[rng.integers(0, DURATIONS.size, tot)]
    W.table("prescriptionitem", {
        "prescription_id": np.repeat(rx_id, n_lines), "line_no": line_no, "medication_id": med + 1,
        "dosage": dos_tab[form, rng.integers(0, 2, tot)], "frequency": np.array(FREQ, dtype=object)[fidx],
        "duration_days": dur, "quantity": dur * FREQ_TIMES[fidx],
    })
    del n_lines, starts, line_no, med, form, fidx, dur, m0, stp

    # ---------------- Referral ----------------
    n_ref = min(int(BASE_REFERRALS * args.scale), n_comp // 3)
    ridx = np.sort(rng.choice(n_comp, n_ref, replace=False))
    ref_from = c_doc[ridx]
    ref_to = rng.integers(1, N_DOCTOR + 1, n_ref)
    same = ref_to == ref_from
    ref_to[same] = ref_to[same] % N_DOCTOR + 1
    W.table("referral", {
        "referral_id": np.arange(1, n_ref + 1), "appointment_id": c_id[ridx], "referring_doctor_id": ref_from,
        "referred_doctor_id": ref_to, "referral_date": c_day[ridx], "reason": pick(rng, REFERRAL_REASONS, n_ref),
    }, date_format="%Y-%m-%d")
    del ridx, ref_from, ref_to, same

    # ---------------- Invoice / InvoiceLine ----------------
    inv_id = np.arange(1, n_comp + 1)
    ln = rng.choice([1, 2, 3, 4], n_comp, p=[0.40, 0.30, 0.20, 0.10])
    L = int(ln.sum())
    l_start = np.cumsum(ln) - ln
    l_no = np.arange(L) - np.repeat(l_start, ln) + 1
    first = l_no == 1
    l_desc = np.where(first, 0, rng.integers(1, len(LINE_DESC), L)).astype(np.int8)
    l_qty = np.where(first, 1, rng.integers(1, 4, L))
    fee = FEE_BY_SPEC[(c_doc - 1) // (N_DOCTOR // N_SPEC)]
    l_price = np.where(first, np.repeat(fee, ln), rng.integers(2000, 50001, L)).astype(np.int64)
    l_amt = l_qty * l_price
    inv_total = np.add.reduceat(l_amt, l_start)                           # total = sum of its lines (cents)
    W.table("invoiceline", {
        "invoice_id": np.repeat(inv_id, ln), "line_no": l_no, "description": Cat(LINE_DESC, l_desc),
        "quantity": l_qty, "unit_price": money(l_price), "line_amount": money(l_amt),
    })
    del ln, L, l_start, l_no, first, l_desc, l_qty, l_price, l_amt

    # insurance coverage on the visit date -> billing type
    cov1 = (from1[c_pat] <= c_day) & (c_day <= until1[c_pat])
    cov2 = (from2[c_pat] <= c_day) & (c_day <= until2[c_pat])
    covered = (cov1 | cov2) & (rng.random(n_comp) < 0.92)
    ins_prov = np.where(cov1, prov1[c_pat], prov2[c_pat])
    r = rng.random(n_comp)
    ist = np.where(r < 0.78, 0, np.where(r < 0.86, 1, np.where(r < 0.96, 2, 3)))   # paid/partial/unpaid/cancelled
    W.table("invoice", {
        "invoice_id": inv_id, "appointment_id": c_id, "invoice_date": c_day, "total_amount": money(inv_total),
        "billing_type": Cat(["self_pay", "insurance"], covered.astype(np.int8)),
        "invoice_status": Cat(["paid", "partially_paid", "unpaid", "cancelled"], ist),
    }, date_format="%Y-%m-%d")

    # ---------------- Payment ----------------
    SELF_M = np.array(["cash", "card", "bank_transfer"])

    def self_method(n):
        return SELF_M[rng.choice(3, n, p=[0.35, 0.50, 0.15])]

    def pay_dt(idx, delay):
        secs = rng.integers(8 * 3600, 20 * 3600, idx.size)
        dt = c_day[idx].astype("datetime64[s]") + delay.astype("timedelta64[D]") + secs.astype("timedelta64[s]")
        same_day = c_day[idx].astype("datetime64[s]") + secs.astype("timedelta64[s]")
        return np.where(dt >= (TODAY + np.timedelta64(1, "D")).astype("datetime64[s]"), same_day, dt)

    pidx, pamt, pmeth, pstat, pdt, pord = [], [], [], [], [], []
    paid = np.flatnonzero(ist == 0)
    two = rng.random(paid.size) < 0.15
    first_amt = np.where(two, np.clip(np.round(inv_total[paid] * rng.uniform(0.3, 0.7, paid.size)), 1,
                                      inv_total[paid] - 1).astype(np.int64), inv_total[paid])
    d1 = rng.integers(0, 21, paid.size)
    # A: first/only payment of paid invoices
    pidx.append(paid); pamt.append(first_amt); pstat.append(np.full(paid.size, "completed", dtype=object))
    pmeth.append(np.where(covered[paid], "insurance", self_method(paid.size))); pdt.append(pay_dt(paid, d1))
    # B: second installment (patient co-pay) for 15% of paid
    pb = paid[two]
    pidx.append(pb); pamt.append(inv_total[pb] - first_amt[two]); pstat.append(np.full(pb.size, "completed", dtype=object))
    pmeth.append(self_method(pb.size)); pdt.append(pay_dt(pb, d1[two] + rng.integers(1, 31, pb.size)))
    # C: partially paid invoices
    part = np.flatnonzero(ist == 1)
    pidx.append(part)
    pamt.append(np.clip(np.round(inv_total[part] * rng.uniform(0.2, 0.8, part.size)), 1, inv_total[part] - 1).astype(np.int64))
    pstat.append(np.full(part.size, "completed", dtype=object))
    pmeth.append(np.where(covered[part], "insurance", self_method(part.size))); pdt.append(pay_dt(part, rng.integers(0, 21, part.size)))
    # D: half of cancelled invoices had a payment that was refunded
    canc = np.flatnonzero(ist == 3); canc = canc[rng.random(canc.size) < 0.5]
    pidx.append(canc); pamt.append(inv_total[canc]); pstat.append(np.full(canc.size, "refunded", dtype=object))
    pmeth.append(self_method(canc.size)); pdt.append(pay_dt(canc, rng.integers(0, 10, canc.size)))
    # E: 30% of unpaid invoices have a failed payment attempt
    unp = np.flatnonzero(ist == 2); unp = unp[rng.random(unp.size) < 0.3]
    pidx.append(unp); pamt.append(inv_total[unp]); pstat.append(np.full(unp.size, "failed", dtype=object))
    pmeth.append(self_method(unp.size)); pdt.append(pay_dt(unp, rng.integers(0, 10, unp.size)))

    pidx = np.concatenate(pidx); o = np.argsort(pidx, kind="stable")      # group payments by invoice
    pidx = pidx[o]
    n_pay = pidx.size
    W.table("payment", {
        "payment_id": np.arange(1, n_pay + 1), "invoice_id": inv_id[pidx],
        "payment_date": np.concatenate(pdt)[o], "amount": money(np.concatenate(pamt)[o]),
        "payment_method": np.concatenate(pmeth)[o], "payment_status": np.concatenate(pstat)[o],
    }, date_format="%Y-%m-%d %H:%M:%S")
    del pidx, pamt, pmeth, pstat, pdt, o

    # ---------------- InsuranceClaim ----------------
    cl = np.flatnonzero(covered & (ist != 3))
    n_cl = cl.size
    cdate = np.minimum(c_day[cl] + rng.integers(1, 11, n_cl).astype("timedelta64[D]"), TODAY)
    claimed = np.maximum(np.round(inv_total[cl] * 0.8).astype(np.int64), 1)
    recent = cdate > (TODAY - np.timedelta64(45, "D"))
    old_status = np.array(["approved", "rejected", "paid"])[rng.choice(3, n_cl, p=[0.12, 0.10, 0.78])]
    new_status = np.array(["submitted", "under_review"])[rng.integers(0, 2, n_cl)]
    cstat = np.where(recent, new_status, old_status)
    approved = np.where(np.isin(cstat, ["approved", "paid"]),
                        np.minimum(np.round(claimed * rng.uniform(0.85, 1.0, n_cl)), claimed),
                        np.where(cstat == "rejected", 0, np.nan))
    W.table("insuranceclaim", {
        "claim_id": np.arange(1, n_cl + 1), "invoice_id": inv_id[cl], "provider_id": ins_prov[cl],
        "claim_date": cdate, "claimed_amount": money(claimed),
        "approved_amount": approved.astype(float) / 100.0, "claim_status": cstat,
    }, date_format="%Y-%m-%d")

    # ---------------- Summary ----------------
    with open(os.path.join(args.out, "row_counts.json"), "w") as f:
        json.dump(W.counts, f, indent=2)
    print(f"\nDone in {(time.time() - t_all) / 60:.1f} min. Total rows: {sum(W.counts.values()):,}")
    ok = n_comp >= 2_000_000 * args.scale and n_pay >= 2_000_000 * args.scale
    print(f"Completed appointments {n_comp:,} | invoices {n_comp:,} | payments {n_pay:,} "
          f"| prescriptions {n_rx:,} | claims {n_cl:,}")
    if args.scale >= 1.0 and not ok:
        print("WARNING: invoice or payment count is below the 2,000,000 minimum!")


if __name__ == "__main__":
    main()
