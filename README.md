# ✈️ AI Travel Planner

A full-stack web app that plans trips with AI. Search for the cities you want to visit, put them in
order, describe the trip you have in mind, and Google Gemini writes a day-by-day itinerary. Every trip
and its itinerary is saved, so you can come back to it, read it again or ask for a new version.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat-square&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)

## Features

- **Destination search with autocomplete**: cities and countries as you type, with debouncing so the API
  isn't called on every key press
- **Hybrid city data**: 5,000 cities are seeded into the local database; when a search finds too few, the
  app asks the GeoDB Cities API and saves the new cities, so the next search is local
- **Countries expand to cities**: pick a country to see its biggest cities
- **Ordered route**: the selected cities keep their order, which becomes the travel order
- **AI itineraries**: Gemini gets the route and your description (length, budget, interests) and returns
  a day-by-day plan with morning, afternoon and evening, travel between the cities and practical tips
- **Trip history**: every trip is stored with its itinerary; itineraries render as Markdown and can be
  hidden, shown or regenerated

## How it works

```
backend/
  main.py        FastAPI app: destination search, trips, itinerary endpoint
  ai.py          builds the prompt and calls the Gemini REST API
  models.py      SQLAlchemy models: Country, Destination, TripRequest, TripDestination, Itinerary
  schemas.py     Pydantic models for requests and responses
  geodb.py       GeoDB Cities API client (fallback for city search)
  seed.py        loads countries and the 5,000 biggest cities into SQLite
frontend/src/
  components/DestinationSearch.jsx   autocomplete and the ordered list of chosen cities
  components/TripForm.jsx            trip description, then saves the trip and asks for the itinerary
  components/TripHistory.jsx         saved trips with their itineraries
```

Creating a trip is two steps: `POST /trips` saves the route and description, then
`POST /trips/{id}/itinerary` asks Gemini and stores the answer. If the AI call fails, the trip is not
lost: the error is shown and the itinerary can be generated again from the history.

| Method | Route | What it does |
|---|---|---|
| GET | `/destinations/search?q=` | Cities and countries matching the text |
| GET | `/destinations/country/{iso2}` | The biggest cities in a country |
| POST | `/trips` | Save a trip (`description`, ordered `destination_ids`) |
| GET | `/trips` | All trips, newest first, with their itineraries |
| GET | `/trips/{id}` | One trip |
| POST | `/trips/{id}/itinerary` | Generate (or regenerate) the itinerary with Gemini |

## Run it

You need Python 3.11+ and Node.js, a free Gemini API key from
[Google AI Studio](https://aistudio.google.com/apikey) and, for the city search fallback, a free
[GeoDB Cities](https://rapidapi.com/wirefreethought/api/geodb-cities) key on RapidAPI.

```bash
# Backend on http://localhost:8000
cd backend
python -m venv venv
venv/bin/pip install -r requirements.txt        # Windows: venv\Scripts\pip
cp .env.example .env                            # then add your keys
venv/bin/python seed.py                         # fills travel.db with countries and cities
venv/bin/uvicorn main:app --reload

# Frontend on http://localhost:5173, in a second terminal
cd frontend
cp .env.example .env
npm install
npm run dev
```

## What's next

- User accounts, so each person only sees their own trips
- A map of the route
- PostgreSQL and Alembic migrations for deployment

## Credits

City data in `backend/archive/worldcities.csv` is from the
[SimpleMaps World Cities Database](https://simplemaps.com/data/world-cities) (basic version, CC BY 4.0).
