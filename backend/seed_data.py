"""Generate synthetic civic data for CivicLens: air quality + citizen complaints + docs.

Deterministic (seeded) so the demo is reproducible. Injects a couple of obvious
anomalies (Ward 7 waste spike, Ward 3 AQI spike) so detection/forecast features
have something real to find.
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "civiclens.db")

WARDS = [
    "Ward 1 - Riverside", "Ward 2 - Old Town", "Ward 3 - Industrial East",
    "Ward 4 - University", "Ward 5 - Harbor", "Ward 6 - Greenfield",
    "Ward 7 - Market District", "Ward 8 - Hillview",
]

COMPLAINT_CATEGORIES = {
    "Waste Management": ["Missed pickup", "Overflowing bin", "Illegal dumping", "Dead animal"],
    "Water Supply": ["No water", "Low pressure", "Contaminated water", "Leak"],
    "Roads": ["Pothole", "Broken signal", "Faded markings", "Waterlogging"],
    "Streetlights": ["Light not working", "Flickering", "Damaged pole"],
    "Noise": ["Loud construction", "Late-night party", "Traffic noise"],
    "Air Pollution": ["Smoke", "Dust", "Industrial emission"],
    "Parks & Public Spaces": ["Broken equipment", "Littering", "Unsafe area"],
    "Public Safety": ["Poor lighting", "Stray animals", "Vandalism"],
}

DESCRIPTIONS = {
    "Missed pickup": "Garbage was not collected on the scheduled day. Bins overflowing near {ward}.",
    "Overflowing bin": "Public bin at {ward} is full and waste is spilling onto the street.",
    "Illegal dumping": "Someone dumped construction debris in an empty lot in {ward}.",
    "Dead animal": "Dead animal on the roadside in {ward}, needs removal.",
    "No water": "No water supply since morning in {ward}. Several households affected.",
    "Low pressure": "Water pressure is very low in {ward}, especially on upper floors.",
    "Contaminated water": "Tap water in {ward} smells bad and looks discolored.",
    "Leak": "Water pipeline leaking on the main road in {ward}, wasting water.",
    "Pothole": "Large pothole on the main road in {ward}, damaging vehicles.",
    "Broken signal": "Traffic signal not working at a busy junction in {ward}.",
    "Faded markings": "Zebra crossing markings faded in {ward}, unsafe for pedestrians.",
    "Waterlogging": "Road in {ward} floods every time it rains, drainage blocked.",
    "Light not working": "Streetlight has been off for a week in {ward}, area is dark at night.",
    "Flickering": "Streetlight keeps flickering in {ward}.",
    "Damaged pole": "Streetlight pole is bent and looks dangerous in {ward}.",
    "Loud construction": "Construction noise starts very early in {ward}, disturbing residents.",
    "Late-night party": "Loud music late at night from a venue in {ward}.",
    "Traffic noise": "Constant heavy traffic noise near residential area in {ward}.",
    "Smoke": "Thick smoke from burning waste near {ward}.",
    "Dust": "Heavy dust from a construction site in {ward} affecting air.",
    "Industrial emission": "Factory in {ward} releasing smoke, hard to breathe.",
    "Broken equipment": "Playground equipment broken in the park at {ward}.",
    "Littering": "Park in {ward} is full of litter, no cleanup.",
    "Unsafe area": "Overgrown and unsafe corner of the park in {ward}.",
    "Poor lighting": "Street corner in {ward} is very dark, feels unsafe.",
    "Stray animals": "Pack of stray dogs in {ward}, residents worried.",
    "Vandalism": "Bus stop in {ward} vandalized with graffiti.",
}

STATUSES = ["Open", "In Progress", "Resolved"]
PRIORITIES = ["Low", "Medium", "High"]

DOCUMENTS = [
    ("Municipal Solid Waste Management Policy 2024",
     "The city collects household waste daily in residential wards and on alternate days in "
     "industrial zones. Wards must report missed pickups within 24 hours. Illegal dumping carries "
     "a fine of up to 5000 rupees. Households are required to segregate wet and dry waste. "
     "The target is 90 percent door-to-door collection coverage and 60 percent waste processed "
     "at compost or recycling facilities. Escalation: any ward with more than 30 open waste "
     "complaints in a week is flagged for a special sanitation drive.",
     "City Sanitation Department"),
    ("Air Quality Action Plan",
     "Air Quality Index (AQI) above 200 is considered Poor and above 300 is Very Poor. When a "
     "ward records AQI above 300 for two consecutive days, the plan requires water sprinkling on "
     "roads, halting non-essential construction, and issuing a public health advisory for "
     "sensitive groups. Industrial East (Ward 3) is a monitored hotspot due to factory density. "
     "The safe target for PM2.5 is below 60 micrograms per cubic meter.",
     "Environmental Protection Cell"),
    ("Citizen Grievance Redressal Charter",
     "All citizen complaints must be acknowledged within 4 hours and resolved based on priority: "
     "High priority within 48 hours, Medium within 5 days, Low within 10 days. Complaints about "
     "water contamination and non-functional traffic signals are always treated as High priority. "
     "Citizens can track complaints by ward. Wards are ranked monthly by resolution rate.",
     "Office of the City Commissioner"),
    ("Water Supply Standards",
     "Every household should receive at least 135 litres of water per person per day. Reported "
     "leaks must be repaired within 72 hours to reduce non-revenue water loss, which currently "
     "stands near 30 percent. Contaminated water complaints trigger immediate testing by the "
     "public health lab. Harbor (Ward 5) has aging pipelines scheduled for replacement.",
     "City Water Board"),
    ("Community Wellbeing and Engagement Framework",
     "The city measures wellbeing through service responsiveness, environmental quality, and "
     "citizen participation. Wards with rising complaint volumes and worsening air quality are "
     "prioritized for community outreach and infrastructure investment. Data-driven decisions "
     "should combine complaint trends, environmental sensors, and citizen feedback.",
     "Urban Planning Office"),
]


def _rand_time(day, rng):
    return day + timedelta(hours=rng.randint(6, 22), minutes=rng.randint(0, 59))


def build(db_path=DB_PATH, days=90, seed=42):
    rng = random.Random(seed)
    if os.path.exists(db_path):
        os.remove(db_path)
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    cur.executescript(
        """
        CREATE TABLE air_quality (
            id INTEGER PRIMARY KEY, ts TEXT, ward TEXT,
            pm25 REAL, pm10 REAL, aqi INTEGER, no2 REAL, temperature REAL
        );
        CREATE TABLE complaints (
            id INTEGER PRIMARY KEY, ts TEXT, ward TEXT, category TEXT,
            subcategory TEXT, description TEXT, status TEXT, priority TEXT
        );
        CREATE TABLE documents (
            id INTEGER PRIMARY KEY, title TEXT, content TEXT, source TEXT
        );
        CREATE TABLE dispatches (
            id INTEGER PRIMARY KEY, created_at TEXT, source_type TEXT, ward TEXT,
            action TEXT, status TEXT, detail TEXT
        );
        CREATE TABLE notifications (
            id INTEGER PRIMARY KEY, created_at TEXT, channel TEXT, recipient TEXT, message TEXT
        );
        """
    )

    start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days)

    # ---- Air quality: 4 readings/day/ward ----
    aq_rows = []
    ward_base = {w: rng.randint(70, 160) for w in WARDS}
    ward_base["Ward 3 - Industrial East"] = 190  # hotspot
    for d in range(days):
        day = start + timedelta(days=d)
        seasonal = 25 * (0.5 - abs((d % 40) - 20) / 40.0)  # slow wave
        for w in WARDS:
            base = ward_base[w] + seasonal
            for hour in (7, 12, 17, 21):
                aqi = int(max(20, rng.gauss(base, 25)))
                # Injected AQI spike: Ward 3 last 6 days
                if w == "Ward 3 - Industrial East" and d >= days - 6:
                    aqi = int(rng.gauss(340, 20))
                pm25 = round(aqi * rng.uniform(0.45, 0.6), 1)
                pm10 = round(pm25 * rng.uniform(1.4, 1.8), 1)
                no2 = round(rng.uniform(15, 70), 1)
                temp = round(rng.uniform(22, 38), 1)
                ts = (day + timedelta(hours=hour)).isoformat(timespec="seconds")
                aq_rows.append((ts, w, pm25, pm10, aqi, no2, temp))
    cur.executemany(
        "INSERT INTO air_quality (ts, ward, pm25, pm10, aqi, no2, temperature) VALUES (?,?,?,?,?,?,?)",
        aq_rows,
    )

    # ---- Complaints ----
    c_rows = []
    for d in range(days):
        day = start + timedelta(days=d)
        n = rng.randint(18, 34)
        # Injected waste spike: Ward 7, last 10 days
        spike = d >= days - 10
        for _ in range(n):
            if spike and rng.random() < 0.45:
                ward = "Ward 7 - Market District"
                category = "Waste Management"
            else:
                ward = rng.choice(WARDS)
                category = rng.choice(list(COMPLAINT_CATEGORIES.keys()))
            sub = rng.choice(COMPLAINT_CATEGORIES[category])
            desc = DESCRIPTIONS[sub].format(ward=ward.split(" - ")[1])
            if category in ("Water Supply", "Roads") and sub in ("Contaminated water", "Broken signal"):
                priority = "High"
            else:
                priority = rng.choices(PRIORITIES, weights=[0.3, 0.45, 0.25])[0]
            age = (datetime.now() - day).days
            if age > 8:
                status = rng.choices(STATUSES, weights=[0.1, 0.2, 0.7])[0]
            elif age > 3:
                status = rng.choices(STATUSES, weights=[0.3, 0.4, 0.3])[0]
            else:
                status = rng.choices(STATUSES, weights=[0.6, 0.3, 0.1])[0]
            ts = _rand_time(day, rng).isoformat(timespec="seconds")
            c_rows.append((ts, ward, category, sub, desc, status, priority))
    cur.executemany(
        "INSERT INTO complaints (ts, ward, category, subcategory, description, status, priority) "
        "VALUES (?,?,?,?,?,?,?)",
        c_rows,
    )

    # ---- Documents ----
    cur.executemany(
        "INSERT INTO documents (title, content, source) VALUES (?,?,?)", DOCUMENTS
    )

    con.commit()
    counts = {
        "air_quality": len(aq_rows),
        "complaints": len(c_rows),
        "documents": len(DOCUMENTS),
    }
    con.close()
    return counts


if __name__ == "__main__":
    print("Seeding CivicLens database...")
    print(build())
    print(f"Done -> {DB_PATH}")
