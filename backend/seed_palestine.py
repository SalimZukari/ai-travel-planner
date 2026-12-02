# seed_palestine.py
from database import SessionLocal, engine, Base
import models

Base.metadata.create_all(bind=engine)

PALESTINE_CITIES = [
    {"name": "Gaza City", "latitude": 31.5167, "longitude": 34.4667, "population": 590000},
    {"name": "Khan Yunis", "latitude": 31.3419, "longitude": 34.3061, "population": 300000},
    {"name": "Rafah", "latitude": 31.2852, "longitude": 34.2436, "population": 280000},
    {"name": "Deir al-Balah", "latitude": 31.4247, "longitude": 34.3608, "population": 190000},
    {"name": "Nablus", "latitude": 32.2232, "longitude": 35.2344, "population": 135000},
    {"name": "Ramallah", "latitude": 31.9454, "longitude": 35.2038, "population": 130000},
    {"name": "Bethlehem", "latitude": 31.9454, "longitude": 35.2038, "population": 50000},
    {"name": "Hebron", "latitude": 31.5326, "longitude": 35.2083, "population": 215000},
    {"name": "Jenin", "latitude": 32.3058, "longitude": 35.2846, "population": 68000},
    {"name": "Tulkarm", "latitude": 32.3082, "longitude": 35.0281, "population": 70000},
    {"name": "Qalqilya", "latitude": 32.1872, "longitude": 35.1934, "population": 50000},
    {"name": "Salfit", "latitude": 32.0792, "longitude": 35.1944, "population": 32000},
    {"name": "Jericho", "latitude": 31.8519, "longitude": 35.4732, "population": 25000},
    {"name": "Al-Bireh", "latitude": 31.9485, "longitude": 35.1978, "population": 40000},
    {"name": "Dura", "latitude": 31.6423, "longitude": 35.2458, "population": 20000},
    {"name": "Beit Sahour", "latitude": 31.9334, "longitude": 35.2167, "population": 15000},
    {"name": "Arraba", "latitude": 32.3456, "longitude": 35.2345, "population": 10000},
    {"name": "Yatta", "latitude": 31.7144, "longitude": 35.2464, "population": 18000},
    {"name": "Bani Na'im", "latitude": 31.6667, "longitude": 35.3167, "population": 12000},
    {"name": "Surda", "latitude": 31.9667, "longitude": 35.2000, "population": 8000},
]

def seed_palestine_cities():
    db = SessionLocal()

    # Ensure Palestine country exists
    country = db.query(models.Country).filter(
        models.Country.iso2 == "PS"
    ).first()
    if not country:
        db.add(models.Country(iso2="PS", name="Palestine"))
        db.commit()

    # Seed cities
    print("Seeding 20 Palestinian cities...")
    for city in PALESTINE_CITIES:
        exists = db.query(models.Destination).filter(
            models.Destination.name.ilike(city["name"]),
            models.Destination.iso2 == "PS"
        ).first()

        if not exists:
            db.add(models.Destination(
                name=city["name"],
                iso2="PS",
                latitude=city["latitude"],
                longitude=city["longitude"],
                population=city["population"],
                source="manual",
            ))

    db.commit()
    db.close()
    print("Done. Seeded 20 Palestinian cities.")

if __name__ == "__main__":
    seed_palestine_cities()