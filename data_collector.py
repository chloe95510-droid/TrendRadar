from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
cache_file = Path(__file__).parent / "video_cache.json"
MAX_RESULTS = 50


def _api_key():
    key = os.getenv("YOUTUBE_API_KEY")
    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("YOUTUBE_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("YOUTUBE_API_KEY is not configured in the app secrets")
    return key


def collect_videos(keyword="", days=7, max_results=MAX_RESULTS, region="US"):
    keyword = (keyword or "").strip()
    days = max(1, min(int(days), 30))
    region = (region or "US").upper()[:2]
    cache_key = {"keyword": keyword, "days": days, "region": region, "max_results": min(max_results, 50)}
    if cache_file.exists():
        try:
            cache = json.loads(cache_file.read_text(encoding="utf-8"))
            age = datetime.now(timezone.utc) - datetime.fromisoformat(cache["cached_at"])
            if cache.get("query") == cache_key and age < timedelta(hours=1):
                return cache["videos"]
        except (ValueError, KeyError, TypeError, OSError):
            pass

    key = _api_key()
    if keyword:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet", "q": keyword, "type": "video",
            "maxResults": min(max_results, 50), "order": "viewCount",
            "publishedAfter": (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "regionCode": region, "key": key,
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        ids = [item["id"]["videoId"] for item in response.json().get("items", [])]
        if not ids:
            return []
        detail_params = {"part": "snippet,statistics", "id": ",".join(ids), "key": key}
    else:
        # Discover actual YouTube popular-chart candidates; no keyword is fabricated.
        url = "https://www.googleapis.com/youtube/v3/videos"
        detail_params = {"part": "snippet,statistics", "chart": "mostPopular", "regionCode": region,
                         "maxResults": min(max_results, 50), "key": key}

    response = requests.get(url if not keyword else "https://www.googleapis.com/youtube/v3/videos", params=detail_params, timeout=30)
    response.raise_for_status()
    videos = response.json().get("items", [])
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    videos = [v for v in videos if v.get("snippet", {}).get("publishedAt") and
              datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")) >= cutoff]
    cache = {"query": cache_key, "cached_at": datetime.now(timezone.utc).isoformat(), "videos": videos}
    cache_file.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    return videos
