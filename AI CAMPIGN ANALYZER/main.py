"""
Task 2.1 — AI Campaign Brief Analyzer
FastAPI + Anthropic Claude SDK
Supports: JSON text input, PDF upload, SSE streaming
"""

import json
import asyncio
from typing import AsyncGenerator

import io
import anthropic
from pypdf import PdfReader
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# ─────────────────────────────────────────────
# App Setup
# ─────────────────────────────────────────────
app = FastAPI(
    title="AI Campaign Brief Analyzer",
    description="Analyzes advertising campaign briefs using Claude AI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY env var
MODEL = "claude-sonnet-4-6"

# ─────────────────────────────────────────────
# Schemas
# ─────────────────────────────────────────────
class BriefRequest(BaseModel):
    brief_text: str

class CampaignAnalysis(BaseModel):
    audience: dict
    key_messages: list[str]
    tone: str
    channels: list[str]
    risks: list[str]
    summary: str

# ─────────────────────────────────────────────
# Prompt Builder
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """You are a senior advertising strategist with 20+ years of experience 
analyzing campaign briefs for global brands. You extract structured insights with precision.

Always respond with ONLY valid JSON — no markdown fences, no preamble, no explanation.
Your JSON must match this exact schema:
{
  "audience": {
    "primary": "string describing primary target audience",
    "demographics": "age, gender, income, location details",
    "psychographics": "values, lifestyle, interests, behaviors"
  },
  "key_messages": ["message 1", "message 2", "message 3"],
  "tone": "single string describing the tone of voice (e.g. 'Confident, aspirational, inclusive')",
  "channels": ["channel 1", "channel 2", "channel 3"],
  "risks": ["risk 1", "risk 2", "risk 3"],
  "summary": "2-3 sentence executive summary of the entire brief"
}"""

def build_user_prompt(brief_text: str) -> str:
    return f"""Analyze this campaign brief and return structured JSON insights:

CAMPAIGN BRIEF:
\"\"\"
{brief_text}
\"\"\"

Extract:
1. Target audience (primary segment, demographics, psychographics)
2. Key messages (3–5 core messages the campaign must communicate)
3. Tone of voice (describe in 3–5 adjectives)
4. Suggested channels (based on audience and objectives)
5. Risk flags (budget concerns, audience misalignment, missing info, legal/brand risks)
6. Executive summary (2–3 sentences)

Return ONLY valid JSON. No markdown. No extra text."""

# ─────────────────────────────────────────────
# Core Analysis Logic
# ─────────────────────────────────────────────
def parse_analysis(raw_text: str) -> dict:
    """Safely parse Claude's JSON response."""
    cleaned = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(cleaned)

async def analyze_brief_text(brief_text: str) -> dict:
    """Call Claude API and return parsed analysis."""
    if not brief_text or len(brief_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Brief text is too short. Provide at least 50 characters.")

    message = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": build_user_prompt(brief_text)}],
    )

    raw = message.content[0].text
    try:
        return parse_analysis(raw)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response as JSON: {str(e)}")

async def stream_analysis(brief_text: str) -> AsyncGenerator[str, None]:
    """Stream Claude's response as Server-Sent Events."""
    if not brief_text or len(brief_text.strip()) < 50:
        yield f"event: error\ndata: Brief text too short\n\n"
        return

    accumulated = ""
    try:
        with client.messages.stream(
            model=MODEL,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_user_prompt(brief_text)}],
        ) as stream:
            for text in stream.text_stream:
                accumulated += text
                # Stream raw chunks for real-time display
                yield f"data: {json.dumps({'chunk': text})}\n\n"
                await asyncio.sleep(0)  # yield control to event loop

        # After streaming completes, send the parsed structured result
        try:
            parsed = parse_analysis(accumulated)
            yield f"event: result\ndata: {json.dumps(parsed)}\n\n"
        except json.JSONDecodeError:
            yield f"event: raw\ndata: {json.dumps({'raw': accumulated})}\n\n"

        yield "event: done\ndata: {}\n\n"

    except Exception as e:
        yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"

# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "AI Campaign Brief Analyzer",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze-brief": "Analyze brief from JSON body",
            "POST /analyze-brief/pdf": "Analyze brief from uploaded PDF",
            "POST /analyze-brief/stream": "Analyze brief with SSE streaming",
        }
    }


@app.post("/analyze-brief", response_model=CampaignAnalysis, summary="Analyze a campaign brief from text")
async def analyze_brief(request: BriefRequest):
    """
    **POST /analyze-brief**

    Accepts a JSON body with a `brief_text` field and returns a structured campaign analysis.

    Returns:
    - `audience`: Primary segment, demographics, psychographics
    - `key_messages[]`: Core messages to communicate
    - `tone`: Voice and tone description
    - `channels[]`: Recommended media channels
    - `risks[]`: Identified risk flags
    - `summary`: Executive summary
    """
    result = await analyze_brief_text(request.brief_text)
    return result


@app.post("/analyze-brief/pdf", response_model=CampaignAnalysis, summary="[BONUS] Analyze a campaign brief from PDF")
async def analyze_brief_pdf(file: UploadFile = File(...)):
    """
    **[BONUS] POST /analyze-brief/pdf**

    Accepts a PDF file upload. Extracts text using pypdf and runs the same analysis.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(status_code=413, detail="PDF too large. Max 10MB.")

    try:
        reader = PdfReader(io.BytesIO(contents))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not read PDF: {str(e)}")

    if len(text.strip()) < 50:
        raise HTTPException(status_code=422, detail="PDF appears to be empty or unreadable.")

    result = await analyze_brief_text(text)
    return result


@app.post("/analyze-brief/stream", summary="[BONUS] Analyze with SSE streaming")
async def analyze_brief_stream(request: BriefRequest):
    """
    **[BONUS] POST /analyze-brief/stream**

    Streams the Claude response using Server-Sent Events (SSE).

    SSE Event Types:
    - `data`: Raw streaming text chunk
    - `result`: Final parsed JSON analysis
    - `done`: Stream complete
    - `error`: Error occurred
    """
    return StreamingResponse(
        stream_analysis(request.brief_text),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/analyze-brief/demo", summary="Run against the built-in 500-word sample brief")
async def analyze_brief_demo():
    """
    **POST /analyze-brief/demo**

    Runs the analyzer against a pre-loaded 500-word sample campaign brief.
    No request body needed — just hit this endpoint to see a full demo.
    """
    sample_brief = """
    CAMPAIGN BRIEF — NOVA FITNESS APP LAUNCH

    Client: Nova Health Technologies
    Campaign Name: "Move Like Nova"
    Campaign Duration: Q1 2025 (January – March)
    Budget: $850,000 USD (digital-first)

    BACKGROUND & OBJECTIVE
    Nova is a new AI-powered fitness and wellness app entering a crowded market dominated by 
    Peloton, Nike Training Club, and MyFitnessPal. Unlike competitors, Nova uses real-time 
    biometric data from wearables to generate adaptive workout and nutrition plans that change 
    daily based on the user's sleep quality, stress levels, and recovery metrics.

    The primary objective is to drive 250,000 app downloads in the first 90 days and establish 
    Nova as the most personalized fitness platform in the market. Secondary objective is brand 
    awareness — achieving a 15% aided recall score among 25–40 year olds in the US and UK by 
    end of Q1.

    TARGET AUDIENCE
    Primary: Health-conscious professionals aged 28–40, household income $75K+, living in 
    major urban centers (NYC, LA, Chicago, London, Toronto). They own at least one wearable 
    device (Apple Watch, Garmin, Whoop) and are already gym-goers or active exercisers who 
    feel their current fitness routine is generic and not delivering results. They are data-driven, 
    value efficiency, and are willing to pay a premium for personalization.

    Secondary: Fitness influencers and health content creators (100K–5M followers) who can 
    serve as authentic advocates and drive organic discovery through Instagram Reels and TikTok.

    KEY CAMPAIGN MESSAGE
    Nova adapts to you — not the other way around. Every workout, every meal plan, every 
    recovery recommendation evolves in real-time with your body's signals. This is fitness 
    intelligence, not just fitness tracking.

    CREATIVE DIRECTION
    Tone: Intelligent, empowering, premium but approachable. Avoid aggressive "hustle culture" 
    language. Focus on outcomes (better sleep, more energy, visible progress) rather than 
    effort and sacrifice.

    Visual Identity: Clean, data-forward aesthetic. Dark backgrounds with vibrant biometric 
    data visualizations. Real people, not fitness models. Diversity across age, body type, 
    and ethnicity is a creative requirement.

    CHANNELS
    Paid Social: Instagram, TikTok, YouTube pre-roll (60% of budget)
    Influencer: Micro + macro health/fitness creators (20% of budget)
    App Store Optimization: Featured placement campaigns (10% of budget)
    PR & Earned: Tech and wellness press outreach (10% of budget)

    SUCCESS METRICS
    - 250,000 downloads in 90 days
    - $3.40 cost-per-install on paid social
    - 40% Day-7 retention rate
    - 4.5+ App Store rating (minimum 5,000 reviews)
    - 15% aided brand recall among target audience

    RISKS & CONCERNS
    The fitness app market is saturated. Differentiation messaging must be exceptionally clear 
    in the first 3 seconds of any ad. Legal has flagged that biometric data claims require 
    medical disclaimer language in all markets. App is launching with iOS only — Android users 
    in target audience may convert but cannot yet use the product.
    """
    result = await analyze_brief_text(sample_brief)
    return {"demo": True, "brief_word_count": len(sample_brief.split()), "analysis": result}