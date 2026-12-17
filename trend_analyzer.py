
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

def get_client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured in the app secrets")
    return genai.Client(api_key=key, http_options={"timeout": 45000, "retry_options": {"attempts": 1}})

def analyze_trend(videos, trend, niche, *, model="gemini-3.5-flash-lite"):

    if not videos:
        return "No relevant videos found."

    evidence = []

    for video in videos:
        snippet = video["snippet"]
        stats = video["statistics"]

        evidence.append({
            "title": snippet["title"],
            "description": snippet.get("description", "")[:1000],
            "tags": snippet.get("tags", []),
            "published_at": snippet["publishedAt"],
            "views": stats.get("viewCount"),
            "likes": stats.get("likeCount"),
            "comments": stats.get("commentCount"),
            "url": "https://www.youtube.com/watch?v=" + video["id"]
        })

    prompt = f"""
You are TrendRadar, an AI-powered social media
trend analyst and creative strategist.

Trend: {trend}
Creator niche: {niche}

REAL YOUTUBE VIDEO DATA:
{json.dumps(evidence, ensure_ascii=False)}

Analyze the supplied videos and produce:

## 1. Trend Overview
Summarize the trend and its main characteristics.

## 2. Evidence-Based Insights
Identify patterns across the supplied videos.
Reference specific video titles, URLs and real metrics.

## 3. Viral Mechanism
Explain possible reasons why these videos perform well.
Distinguish observations from hypotheses.

## 4. Meme Formula
Extract a reusable content structure that creators
can adapt to their own niche.

## 5. Personalized Remix Ideas
Generate three original content ideas tailored
to the creator's niche.

Each idea must include:
- Title
- Opening hook
- Content structure
- Why it could work
- Reference video

RULES:
- Ground your analysis in the supplied data.
- Never invent engagement statistics.
- Do not claim to have watched the videos.
- Do not invent visual or audio details.
- Do not treat popularity as proof of causation.
- Do not claim this sample represents the entire niche.
- Be concise, specific and actionable.
"""

    print("\nGenerating trend insights...", flush=True)

    with get_client() as client:
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )

    if not response.text:
        raise ValueError("Empty analysis")
    return response.text
