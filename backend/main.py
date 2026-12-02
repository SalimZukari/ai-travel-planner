from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from database import engine, Base, get_db
from geodb import search_cities_from_api, search_cities_by_country_from_api
from models import TripRequest, TripDestination, Itinerary
import models
from countries_data import COUNTRIES
from schemas import TripRequestCreate, DestinationOut, ItineraryOut, TripOut
from ai import generate_itinerary, ItineraryError

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)



#helpers

def _save_api_cities(db: Session, api_results: list[dict]):
    for city in api_results:
        # Ensure country exists
        country = db.query(models.Country).filter(
            models.Country.iso2 == city["iso2"]
        ).first()
        if not country:
            db.add(models.Country(iso2=city["iso2"], name=city["country_name"]))
            try:
                db.flush()
            except Exception:
                db.rollback()
                continue

        # Insert city if it doesn't exist
        exists = db.query(models.Destination).filter(
            models.Destination.name.ilike(city["name"]),
            models.Destination.iso2 == city["iso2"],
        ).first()

        if not exists:
            try:
                db.add(models.Destination(
                    name=city["name"],
                    iso2=city["iso2"],
                    latitude=city["latitude"],
                    longitude=city["longitude"],
                    population=city["population"],
                    source="api",
                ))
                db.flush()
            except Exception:
                db.rollback()

    db.commit()


@app.post("/trips", response_model=TripOut)
def create_trip(trip_data: TripRequestCreate, db: Session = Depends(get_db)):
    # 1. Create the TripRequest row
    new_trip = TripRequest(description=trip_data.description)
    db.add(new_trip)
    db.flush()  # sends INSERT to DB, assigns new_trip.id — but doesn't commit yet

    # 2. Create one TripDestination row per destination, preserving order
    for index, dest_id in enumerate(trip_data.destination_ids):
        link = TripDestination(
            trip_request_id=new_trip.id,
            destination_id=dest_id,
            order_index=index + 1   # 1-based so it reads naturally
        )
        db.add(link)

    try:
        db.commit()
        db.refresh(new_trip)  # reloads the object so relationships are populated
        return new_trip
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/trips", response_model=list[TripOut])
def list_trips(db: Session = Depends(get_db)):
    trips = db.query(TripRequest).order_by(TripRequest.created_at.desc()).all()
    return trips


@app.get("/trips/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(TripRequest).filter(TripRequest.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip

@app.post("/trips/{trip_id}/itinerary", response_model=TripOut)
def create_itinerary(trip_id: int, db: Session = Depends(get_db)):
    """Ask Gemini for a day-by-day itinerary for a saved trip and store it (or replace the old one)."""
    trip = db.query(TripRequest).filter(TripRequest.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    stops = sorted(trip.destinations, key=lambda d: d.order_index)
    names = [f"{s.destination.name} ({s.destination.iso2})" for s in stops]
    try:
        content = generate_itinerary(trip.description, names)
    except ItineraryError as e:
        raise HTTPException(status_code=502, detail=str(e))

    if trip.itinerary:
        trip.itinerary.content = content
    else:
        db.add(Itinerary(trip_request_id=trip.id, content=content))
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    db.refresh(trip)
    return trip


@app.get("/")
def read_root():
    return {"message": "Travel app is online"}


@app.get("/destinations/search")
def search_destinations(q: str, db: Session = Depends(get_db)):
    if not q or len(q) < 2:
        return {"cities": [], "countries": []}

    # City matches — name starts with q
    city_results = (
        db.query(models.Destination)
        .filter(models.Destination.name.ilike(f"{q}%"))
        .order_by(models.Destination.population.desc().nullslast())
        .limit(10)
        .all()
    )

    # Country matches — country name starts with q
    country_results = (
        db.query(
            models.Country.iso2,
            models.Country.name,
            func.count(models.Destination.id).label("city_count")
        )
        .join(models.Destination, models.Destination.iso2 == models.Country.iso2)
        .filter(models.Country.name.ilike(f"{q}%"))
        .group_by(models.Country.iso2, models.Country.name)
        .order_by(func.count(models.Destination.id).desc())
        .limit(5)
        .all()
    )
    
    if not country_results:
        static_match = next(
            (c for c in COUNTRIES if c["name"].lower().startswith(q.lower())),
            None
        )
        if static_match:
            iso2 = static_match["iso2"]
            # Ensure country exists in DB
            country = db.query(models.Country).filter(
                models.Country.iso2 == iso2
            ).first()
            if not country:
                db.add(models.Country(iso2=iso2, name=static_match["name"]))
                db.commit()

            # Fetch cities from API
            api_results = search_cities_by_country_from_api(iso2, limit=10)
            _save_api_cities(db, api_results)

            country_results = (
                db.query(
                    models.Country.iso2,
                    models.Country.name,
                    func.count(models.Destination.id).label("city_count")
                )
                .join(models.Destination, models.Destination.iso2 == models.Country.iso2)
                .filter(models.Country.iso2 == iso2)
                .group_by(models.Country.iso2, models.Country.name)
                .all()
            )

    for country_row in country_results:
        if country_row.city_count < 10:
            # Fetch more cities for this specific country
            needed = 10 - country_row.city_count
            api_results = search_cities_by_country_from_api(country_row.iso2, limit=needed + 5)
            _save_api_cities(db, api_results)

    country_results = (
        db.query(
            models.Country.iso2,
            models.Country.name,
            func.count(models.Destination.id).label("city_count")
        )
        .join(models.Destination, models.Destination.iso2 == models.Country.iso2)
        .filter(models.Country.iso2.in_([c.iso2 for c in country_results]))
        .group_by(models.Country.iso2, models.Country.name)
        .all()
    )
    # API fallback for city search only if thin results
    is_country_search = len(country_results) > 0
    if len(city_results) < 5 and not is_country_search:
        api_results = search_cities_from_api(q)
        _save_api_cities(db, api_results)

        city_results = (
            db.query(models.Destination)
            .filter(models.Destination.name.ilike(f"{q}%"))
            .order_by(models.Destination.population.desc().nullslast())
            .limit(10)
            .all()
        )

    return {
        "cities": [
            {
                "id": d.id,
                "name": d.name,
                "country": d.country_ref.name,
                "iso2": d.iso2,
                "latitude": d.latitude,
                "longitude": d.longitude,
                "population": d.population,
            }
            for d in city_results
        ],
        "countries": [
            {
                "iso2": r.iso2,
                "name": r.name,
                "city_count": r.city_count,
            }
            for r in country_results
        ],
    }


@app.get("/destinations/country/{iso2}")
def get_cities_by_country(iso2: str, db: Session = Depends(get_db)):
    iso2 = iso2.upper()

    country = db.query(models.Country).filter(models.Country.iso2 == iso2).first()
    if not country:
        raise HTTPException(status_code=404, detail="Country not found")

    db_cities = (
        db.query(models.Destination)
        .filter(models.Destination.iso2 == iso2)
        .order_by(models.Destination.population.desc().nullslast())
        .limit(10)
        .all()
    )

    # If we have fewer than 10, top up from the API
    if not country.cities_fetched:
        api_results = search_cities_by_country_from_api(iso2, limit=10)
        _save_api_cities(db, api_results)
        country.cities_fetched = True
        db.commit()

        db_cities = (
            db.query(models.Destination)
            .filter(models.Destination.iso2 == iso2)
            .order_by(models.Destination.population.desc().nullslast())
            .limit(10)
            .all()
        )

    return {
        "country": {"iso2": country.iso2, "name": country.name},
        "cities": [
            {
                "id": d.id,
                "name": d.name,
                "country": country.name,
                "iso2": d.iso2,
                "latitude": d.latitude,
                "longitude": d.longitude,
                "population": d.population,
            }
            for d in db_cities
        ],
    }


@app.get("/destinations")
def get_destinations(db: Session = Depends(get_db)):
    destinations = db.query(models.Destination).all()
    return {"destinations": destinations}

