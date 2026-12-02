import csv
import os
from database import SessionLocal, engine, Base
import models
from countries_data import COUNTRIES

Base.metadata.create_all(bind=engine)

CSV_PATH = os.path.join(os.path.dirname(__file__), "archive", "worldcities.csv")


def parse_population(value):
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def seed_destinations(limit=5000):
    db = SessionLocal()

    existing_count = db.query(models.Destination).count()
    if existing_count > 0:
        print(f"Database already has {existing_count} destinations. Skipping seed.")
        db.close()
        return


    print("Seeding countries...")
    for c in COUNTRIES:
        exists = db.query(models.Country).filter(
            models.Country.iso2 == c["iso2"]
        ).first()
        if not exists:
            db.add(models.Country(iso2=c["iso2"], name=c["name"]))
    db.commit()
    print("Reading city data...")
    cities = []

    with open(CSV_PATH, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("city_ascii", "").strip()
            iso2 = row.get("iso2", "").strip().upper()
            country_name = row.get("country", "").strip()
            lat = row.get("lat", "").strip()
            lng = row.get("lng", "").strip()
            population = parse_population(row.get("population", ""))

            if not name or not iso2 or not country_name or not lat or not lng:
                continue

            cities.append({
                "name": name,
                "iso2": iso2,
                "country_name": country_name,
                "latitude": float(lat),
                "longitude": float(lng),
                "population": population,
            })

    cities.sort(key=lambda x: x["population"] or 0, reverse=True)

    # Deduplicate by name + iso2
    seen = set()
    unique_cities = []
    for city in cities:
        key = (city["name"].lower(), city["iso2"].lower())
        if key not in seen:
            seen.add(key)
            unique_cities.append(city)

    unique_cities = unique_cities[:limit]

    # Build country table first
    print("Seeding countries...")
    country_map = {}
    for city in unique_cities:
        iso2 = city["iso2"]
        if iso2 not in country_map:
            country_map[iso2] = city["country_name"]

    for iso2, name in country_map.items():
        exists = db.query(models.Country).filter(models.Country.iso2 == iso2).first()
        if not exists:
            db.add(models.Country(iso2=iso2, name=name))

    db.commit()

    # Seed destinations
    print(f"Seeding {len(unique_cities)} cities...")
    for city in unique_cities:
        dest = models.Destination(
            name=city["name"],
            iso2=city["iso2"],
            latitude=city["latitude"],
            longitude=city["longitude"],
            population=city["population"],
            source="seed",
        )
        db.add(dest)

    db.commit()
    db.close()
    print(f"Done. Seeded {len(unique_cities)} destinations.")


if __name__ == "__main__":
    seed_destinations()