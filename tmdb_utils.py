# tmdb_utils.py

import os
import requests
from datetime import datetime
from typing import Dict, List, Any

# Load API key
TMDB_API_KEY = os.getenv("TMDB_API_KEY")

if not TMDB_API_KEY:
    raise ValueError("TMDB_API_KEY is missing in environment variables!")

TMDB_BASE_URL = "https://api.themoviedb.org/3"

def tmdb_get(path: str, params: dict = None) -> dict:
    """Generic TMDB request helper."""
    if params is None:
        params = {}
    params["api_key"] = TMDB_API_KEY

    try:
        r = requests.get(f"{TMDB_BASE_URL}{path}", params=params)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print("TMDB error:", e)
        return {}

def get_tmdb_genres(media_type="movie"):
    """Return TMDB genres for movies or TV."""
    if media_type not in {"movie", "tv"}:
        raise ValueError("media_type must be movie or tv")
    data = tmdb_get(f"/genre/{media_type}/list", params={"language": "en-US"})
    return data.get("genres", [])

def get_popular_movie_titles(limit=5):
    """Example helper."""
    data = tmdb_get("/movie/popular", params={"language": "en-US", "page": 1})
    return [m["title"] for m in data.get("results", [])[:limit]]

def discover_by_genre_and_platform(genre_id, media_type, provider_id, limit=50):
    """Top-rated content by genre and platform."""
    start_year = datetime.now().year - 10
    collected = []
    page = 1

    while len(collected) < limit and page < 10:
        params = {
            "language": "en-US",
            "sort_by": "vote_average.desc",
            "vote_count.gte": 100,
            "with_genres": genre_id,
            "with_watch_providers": provider_id,
            "watch_region": "US",
            "page": page,
        }

        params["primary_release_date.gte" if media_type == "movie" else "first_air_date.gte"] = f"{start_year}-01-01"

        data = tmdb_get(f"/discover/{media_type}", params=params)
        results = data.get("results", [])

        for item in results:
            if len(collected) >= limit:
                break

            collected.append({
                "title": item.get("title") or item.get("name"),
                "overview": item.get("overview"),
                "media_type": media_type,
                "genre_id": genre_id,
                "tmdb_id": item.get("id"),
                "poster_path": item.get("poster_path"),
                "vote_average": item.get("vote_average"),
                "release_date": item.get("release_date") or item.get("first_air_date"),
                "platform_ids": [provider_id]
            })

        page += 1

    return collected
