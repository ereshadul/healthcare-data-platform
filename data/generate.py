"""Build the synthetic source extract. Standard library only, seeded, so every run gives the same files.

Usage: python data/generate.py [output_folder]     (default: data/raw)
"""
import csv, json, random, sys
from datetime import datetime, timedelta
from pathlib import Path

random.seed(2026)
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
R, C = random.random, random.choice
COUNTIES = ["Travis", "Williamson", "Hays", "Bell", "McLennan", "Bastrop", "Burnet", "Caldwell", "Comal", "Coryell",
            "Falls", "Fayette", "Gillespie", "Guadalupe", "Hill", "Lampasas", "Lee", "Limestone", "Llano", "Milam"]
FIRST = "Maria James Ana Tom Li Grace Omar Ruth Luis Emma Noah Priya David Sofia Mark Elena Paul Nina Carl Rosa".split()
LAST = "Lopez Reed Cruz Hill Wei Patel Garcia Smith Nguyen Brown Davis Khan Moore Young Scott Rivera Hall Allen King Diaz".split()
COND = [("44054006", "E11.9", "Type 2 diabetes mellitus"), ("38341003", "I10", "Hypertension"),
        ("84114007", "I50.9", "Heart failure"), ("13645005", "J44.9", "COPD"), ("195967001", "J45.909", "Asthma"),
        ("233604007", "J18.9", "Pneumonia"), ("709044004", "N18.9", "Chronic kidney disease")]
MEDS = [("860975", "Metformin 500 MG"), ("314076", "Lisinopril 10 MG"), ("310798", "Hydrochlorothiazide 25 MG"),
        ("745679", "Albuterol inhaler"), ("313988", "Furosemide 40 MG")]
PROCS = [("710824005", "Health and social care assessment"), ("171207006", "Depression screening"),
         ("399208008", "Chest X-ray"), ("40701008", "Echocardiography")]
LABS = [("4548-4", "Hemoglobin A1c", "%", 4.8, 11), ("2160-0", "Creatinine", "mg/dL", .5, 3.5), ("2345-7", "Glucose", "mg/dL", 70, 280),
        ("8480-6", "Systolic blood pressure", "mm[Hg]", 95, 185), ("2951-2", "Sodium", "mmol/L", 128, 148)]
Z = "%Y-%m-%dT%H:%M:%SZ"
START, END = datetime(2021, 1, 1), datetime(2026, 11, 30, 23)
UTC_OFFSET = timedelta(hours=6)


def write(rel, header, rows):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f"{rel}: {len(rows):,}")


orgs = [(f"F{i:02d}", f"Pecan Creek {COUNTIES[i]} {'Hospital' if i < 5 else 'Clinic' if i < 11 else 'Urgent Care'}", COUNTIES[i],
         "hospital" if i < 5 else "clinic" if i < 11 else "urgent care") for i in range(15)]
write("history/organizations.csv", ["id", "name", "county", "type"], orgs)
spec = ["Internal Medicine", "Cardiology", "Family Medicine", "Emergency Medicine", "Pulmonology", "Nephrology"]
provs = [(f"D{i:03d}", C(orgs)[0], C(spec), str(1000000000 + i * 7919)) for i in range(120)]
write("history/providers.csv", ["id", "organization", "speciality", "npi"], provs)
payers = [("Y1", "Medicare", "government"), ("Y2", "Texas Medicaid", "government"), ("Y3", "Blue Prairie", "private"),
          ("Y4", "Lone Star Health", "private"), ("Y5", "Hill Country Mutual", "private"), ("Y6", "United Plains", "private"),
          ("Y7", "Capital Care", "private"), ("Y8", "Veterans Plan", "government"), ("Y9", "No Insurance", "none")]
write("history/payers.csv", ["id", "name", "ownership"], payers)

patients, info, names = [], {}, {}
for i in range(5000):
    pid, born = f"P{i:05d}", datetime(1935, 1, 1) + timedelta(days=int(R() * 32000))
    g, county = C("MF"), random.choices(COUNTIES, range(20, 0, -1))[0]
    dead = (datetime(2023, 1, 1) + timedelta(days=int(R() * 1300))) if born.year < 1950 and R() < .12 else None
    bd = born.strftime("%m/%d/%Y") if R() < .04 else born.strftime("%Y-%m-%d")
    gender = C([g, g, g, g, g.lower(), {"M": "male", "F": "Female"}[g]])
    row = [pid, bd, dead.strftime("%Y-%m-%d") if dead else "", C(FIRST), C(LAST), gender, f"999-{i % 90 + 10}-{i:04d}",
           f"512-555-{i % 10000:04d}", f"{int(R() * 9000) + 100} {C(LAST)} St", county if R() > .06 else f" {county.upper()} ",
           str(76500 + int(R() * 2300)), C(payers)[0] if R() > .03 else "", "2026-06-01T06:00:00Z"]
    patients.append(row); info[pid] = (born, dead, row[11], R()); names[pid] = row
for row in random.sample(patients, 60):
    d = row[:]; d[8] = f"{int(R() * 9000) + 100} {C(LAST)} Ave"; d[12] = "2026-10-15T06:00:00Z"
    patients.append(d)
random.shuffle(patients)
write("history/patients.csv", ["id", "birthdate", "deathdate", "first", "last", "gender", "ssn", "phone", "address", "county", "zip",
                               "payer_id", "updated_at"], patients)

enc, conds, meds, procs, obs, claims, notes, daily = [], [], [], [], [], [], [], {}
n = 0


def visit(pid, start, cls):
    """Add one encounter with its related records and return the end time."""
    global n
    n += 1
    eid = f"E{n:06d}"
    stop = start + (timedelta(days=1 + int(random.expovariate(1 / 3.5)), hours=int(R() * 9)) if cls == "inpatient"
                    else timedelta(minutes=20 + int(R() * 300)))
    org = C(orgs[:5]) if cls in ("inpatient", "emergency") else C(orgs)
    payer = info[pid][2]
    row = [eid, start, stop, pid, org[0], C(provs)[0], payer, cls]
    if start > END:
        daily.setdefault((start - UTC_OFFSET).date(), []).append(row)
        return stop
    shown = C([cls, cls, cls, cls.upper(), f" {cls}"])
    enc.append([eid, start.strftime(Z), stop.strftime(Z) if R() > .01 else "", *row[3:7], shown])
    s = start.strftime(Z)
    if R() < .35:
        c = random.choices(COND, [6, 7, 3, 2, 2, 2, 2])[0]
        icd = R() < .3
        conds.append([s[:10], "", pid, eid, "ICD-10-CM" if icd else "SNOMED-CT", c[1] if icd else c[0], c[2]])
        if cls == "inpatient" and len(notes) < 600:
            r = names[pid]
            notes.append({"note_id": f"N{len(notes):04d}", "encounter_id": eid, "patient_id": pid, "note_date": stop.strftime(Z), "text":
                          f"DISCHARGE SUMMARY. {r[3]} {r[4]} was admitted with {c[2].lower()}. Stay was {(stop - start).days} days. "
                          f"{C(['Condition improved with treatment.', 'Symptoms were stable at discharge.', 'Patient responded slowly to treatment.'])} "
                          f"{C(['Follow up in 7 days.', 'Follow up with primary care in 2 weeks.', 'Return if symptoms get worse.'])} Contact: {r[7]}."})
    if R() < .32:
        m = C(MEDS); meds.append([s, pid, eid, m[0] if R() > .02 else "", m[1], round(R() * 400, 2), C(COND)[0]])
    if R() < .3:
        procs.append([s, pid, eid, *C(PROCS), round(80 + R() * 1500, 2)])
    for l in random.sample(LABS, int(R() * 5)):
        obs.append([s, pid, eid, "vital-signs" if l[0] == "8480-6" else "laboratory", l[0], l[1],
                    round(l[3] + R() * (l[4] - l[3]), 1) if R() > .01 else "", l[2]])
    bill = round((9000 if cls == "inpatient" else 250) * (.5 + R() * 2), 2)
    st = random.choices(["PAID", "DENIED", "PENDING"], [80, 12, 8])[0]
    amount = f"${bill:,.2f}" if R() < .02 else bill
    claims.append([f"C{n:06d}", pid, eid, s, payer, amount, round(bill * (.5 + R() * .4), 2) if st == "PAID" else 0, st])
    return stop


LAST_DAY = datetime(2026, 12, 15, 5)
for pid, (born, dead, _, risk) in info.items():
    for _ in range(int(random.expovariate(1 / 7.5)) + 1):
        t = START + timedelta(seconds=int(R() * (LAST_DAY - START).total_seconds()))
        if t < born or (dead and t > dead):
            continue
        cls = random.choices(["ambulatory", "wellness", "emergency", "inpatient", "urgentcare"], [45, 20, 12, 12, 11])[0]
        stop = visit(pid, t, cls)
        if cls == "inpatient" and R() < .08 + risk * .15:
            again = stop + timedelta(days=1 + int(R() * 29), hours=3)
            if again < LAST_DAY and not (dead and again > dead):
                visit(pid, again, "inpatient")
write("history/encounters.csv", ["id", "start", "stop", "patient", "organization", "provider", "payer", "encounterclass"], enc)
write("history/conditions.csv", ["start", "stop", "patient", "encounter", "system", "code", "description"], conds)
write("history/medications.csv", ["start", "patient", "encounter", "code", "description", "totalcost", "reasoncode"], meds)
write("history/procedures.csv", ["start", "patient", "encounter", "code", "description", "base_cost"], procs)
write("history/observations.csv", ["date", "patient", "encounter", "category", "code", "description", "value", "units"], obs)
write("history/claims.csv", ["id", "patientid", "appointmentid", "service_date", "payer", "billed_amount", "paid_amount", "status"], claims)
(OUT / "clinical_notes").mkdir(parents=True, exist_ok=True)
(OUT / "clinical_notes/discharge_notes.jsonl").write_text("\n".join(map(json.dumps, notes)) + "\n", encoding="utf-8")
print(f"clinical_notes/discharge_notes.jsonl: {len(notes)}")

days = [datetime(2026, 12, 1) + timedelta(days=i) for i in range(14)]
held, sent = daily.pop(datetime(2026, 11, 30).date(), []), 0
for d in days:
    late, held, keep = held, [], []
    for r in daily.get(d.date(), []):
        (held if R() < .05 and d != days[-1] else keep).append(r)
    fmt = "%m/%d/%Y %H:%M"
    rows = [[r[0], (r[1] - UTC_OFFSET).strftime(fmt), (r[2] - UTC_OFFSET).strftime(fmt), *r[3:],
             (d + timedelta(hours=23, minutes=30)).strftime(fmt)] for r in keep + late]
    sent += len(rows)
    write(f"daily_encounters/encounters_{d:%Y%m%d}.csv", ["id", "start", "stop", "patient", "organization", "provider", "payer",
                                                           "encounterclass", "file_generated_at"], rows)
print("daily encounters:", sent)
total = 0
for i, d in enumerate(days):
    res = []
    for k in range(60):
        l, pid, at = C(LABS[:3] + LABS[4:]), f"P{int(R() * 5000):05d}", (d + timedelta(minutes=int(R() * 1400))).strftime(Z)
        val = round(l[3] + R() * (l[4] - l[3]), 1)
        o = {"resourceType": "Observation", "id": f"L{i:02d}{k:03d}", "status": "final",
             "code": {"coding": [{"system": "http://loinc.org", "code": l[0], "display": l[1]}]},
             "subject": {"reference": f"Patient/{pid}"}, "effectiveDateTime": at}
        if i < 9:
            o["valueQuantity"] = {"value": val, "unit": l[2]}
        else:
            o["component"] = [{"valueQuantity": {"value": str(val), "unit": l[2]}}]
            o["performer"] = [{"display": C(["Main Lab", "North Lab"])}]
            o["effectivePeriod"] = {"start": o.pop("effectiveDateTime")}
        res.append({"resource": o})
    res += random.sample(res, 3)
    p = OUT / f"lab_feed_fhir/{'v1' if i < 9 else 'v2'}/labs_{d:%Y%m%d}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"resourceType": "Bundle", "type": "collection", "entry": res}), encoding="utf-8")
    total += len(res)
print(f"lab_feed_fhir: {total}")
