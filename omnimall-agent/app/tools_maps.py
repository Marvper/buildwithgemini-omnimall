"""Google Maps Platform tools: Geocoding API & Places API (New)."""

import os
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
import requests

# Load environment variables from .env
load_dotenv()


def _get_api_key() -> str:
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not key:
        raise ValueError("GOOGLE_MAPS_API_KEY environment variable is not set in .env")
    return key


def geocode_address(address: str) -> Dict[str, Any]:
    """Converts a street address or location name into geographic coordinates (latitude and longitude)
    using the Google Maps Geocoding API.

    Args:
        address: The address or place name to geocode (e.g. 'Piazza del Duomo, Milano', '1600 Amphitheatre Pkwy, Mountain View').

    Returns:
        A dictionary containing the formatted address and location coordinates (lat, lng).
    """
    api_key = _get_api_key()
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": address, "key": api_key}

    response = requests.get(url, params=params, timeout=10)
    data = response.json()

    if data.get("status") != "OK" or not data.get("results"):
        return {
            "status": "ERROR",
            "message": f"Could not geocode address: {data.get('status', 'NO_RESULTS')}",
            "error_message": data.get("error_message", ""),
        }

    first_result = data["results"][0]
    return {
        "status": "SUCCESS",
        "formatted_address": first_result.get("formatted_address"),
        "location": first_result["geometry"]["location"],  # {"lat": float, "lng": float}
        "place_id": first_result.get("place_id"),
    }


def find_nearby_places(
    latitude: float,
    longitude: float,
    place_type: str = "cafe",
    radius_meters: float = 1000.0,
    max_results: int = 5,
) -> Dict[str, Any]:
    """Finds nearby places of a specific type around a geographic coordinate using the Google Places API (New) searchNearby endpoint.

    Args:
        latitude: Latitude of the center point.
        longitude: Longitude of the center point.
        place_type: Type of place to search for (e.g. 'cafe', 'restaurant', 'parking', 'clothing_store', 'electric_vehicle_charging_station', 'book_store').
        radius_meters: Search radius in meters (default 1000.0, max 50000.0).
        max_results: Maximum number of places to return (default 5, max 20).

    Returns:
        A list of nearby places with key fields: name, address, and location coordinates.
    """
    api_key = _get_api_key()
    url = "https://places.googleapis.com/v1/places:searchNearby"

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location",
    }

    body = {
        "includedTypes": [place_type],
        "maxResultCount": min(max(1, max_results), 20),
        "locationRestriction": {
            "circle": {
                "center": {"latitude": latitude, "longitude": longitude},
                "radius": float(radius_meters),
            }
        },
    }

    response = requests.post(url, headers=headers, json=body, timeout=10)
    if response.status_code != 200:
        return {
            "status": "ERROR",
            "status_code": response.status_code,
            "message": response.text,
        }

    data = response.json()
    places_list = []
    for p in data.get("places", []):
        display_name = p.get("displayName", {}).get("text", "Unknown Place")
        address = p.get("formattedAddress", "")
        location = p.get("location", {})
        places_list.append({
            "name": display_name,
            "address": address,
            "location": location,
        })

    return {
        "status": "SUCCESS",
        "total_results": len(places_list),
        "places": places_list,
    }
