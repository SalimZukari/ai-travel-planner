import httpx
import os
from dotenv import load_dotenv

load_dotenv()

GEODB_API_KEY = os.getenv("GEODB_API_KEY")
GEODB_API_HOST = os.getenv("GEODB_API_HOST")
GEODB_BASE_URL = "https://wft-geo-db.p.rapidapi.com/v1/geo/cities"

HEADERS = {
    "x-rapidapi-key": GEODB_API_KEY,
    "x-rapidapi-host": GEODB_API_HOST,
}


ADMIN_SUFFIXES = [
    "municipality", "prefecture", "province", "district",
    "region", "county", "department", "division",
    "township", "borough", "parish", "commune"
]

def is_admin_region(name: str) -> bool:
    name_lower = name.lower()
    return any(suffix in name_lower for suffix in ADMIN_SUFFIXES)

def search_cities_from_api(query: str, limit: int = 5) -> list[dict]:
    limit = min(limit, 10)  
    params = {
        "namePrefix": query,
        "minPopulation": 10000,
        "limit": limit,
        "sort": "-population",
    }

    with httpx.Client() as client:
        response = client.get(GEODB_BASE_URL, headers=HEADERS, params=params)

    if response.status_code != 200:
        return []

    data = response.json()
    cities = []

    for item in data.get("data", []):
        city_name = item["city"]
        if is_admin_region(city_name):
            continue
        cities.append({
            "name": item["city"],
            "iso2": item["countryCode"],
            "country_name": item["country"],
            "latitude": item["latitude"],
            "longitude": item["longitude"],
            "population": item.get("population"),
        })

    return cities


def search_cities_by_country_from_api(iso2: str, limit: int = 10) -> list[dict]:
    limit = min(limit, 10)
    params = {
        "countryIds": iso2.upper(),
        "minPopulation": 10000,
        "limit": limit,
        "sort": "-population",
    }

    with httpx.Client() as client:
        response = client.get(GEODB_BASE_URL, headers=HEADERS, params=params)

    if response.status_code != 200:
        return []

    data = response.json()
    cities = []

    for item in data.get("data", []):
        city_name = item["city"]
        if is_admin_region(city_name):
            continue
        cities.append({
            "name": item["city"],
            "iso2": item["countryCode"],
            "country_name": item["country"],
            "latitude": item["latitude"],
            "longitude": item["longitude"],
            "population": item.get("population"),
        })

    return cities