"""Hybrid AI Coaching Engine (Built-in Smart Fallback + Gemini / OpenAI API)."""

import json
import re
from typing import Any, Dict

import requests

from .calculator import format_currency
from .emission_factors import COMMUTE_MODES, DIET_TYPES


def generate_fallback_recommendations(
    form_data: Dict[str, Any],
    result: Dict[str, Any],
    currency: str = "INR",
) -> Dict[str, Any]:
    top_category = result["top_category"]
    sub = result["sub_breakdown"]
    commute_label = COMMUTE_MODES.get(form_data.get("commute_mode"), COMMUTE_MODES["petrol_car"])["label"]
    diet_label = DIET_TYPES.get(form_data.get("diet_type"), DIET_TYPES["average_omnivore"])["label"]

    if top_category == "transportation":
        is_heavy_flyer = sub["flights_annual_kg"] > sub["commute_annual_kg"]
        is_car_driver = form_data.get("commute_mode") in ("petrol_car", "diesel_car")

        quick_co2 = round(sub["commute_annual_kg"] * 0.22) if is_car_driver else max(120, round(sub["commute_annual_kg"] * 0.25))
        quick_money = (16500 if currency == "INR" else 280) if is_car_driver else (5400 if currency == "INR" else 95)

        swap_co2 = (
            max(250, round(sub["short_haul_annual_kg"] * 0.5))
            if is_heavy_flyer
            else (round(sub["commute_annual_kg"] * 0.45) if is_car_driver else max(220, round(sub["commute_annual_kg"] * 0.4)))
        )
        swap_money = (24000 if currency == "INR" else 420) if is_heavy_flyer else (28000 if currency == "INR" else 520)

        long_co2 = round(sub["commute_annual_kg"] * 0.72) if is_car_driver else max(450, round(result["breakdown"]["transportation"] * 0.55))
        long_money = (62000 if currency == "INR" else 1150) if is_car_driver else (36000 if currency == "INR" else 680)

        summary = (
            "Aviation accounts for the largest share of your footprint. Consolidating regional trips and shifting short flights to rail gives the fastest reduction."
            if is_heavy_flyer
            else f"Your {commute_label.lower()} commute is your largest emission driver. Shifting 2 commute days per week delivers immediate carbon and fuel savings."
        )

        return {
            "source": "smart-fallback",
            "summary": summary,
            "recommendations": [
                {
                    "tier": "Quick Wins",
                    "cost_badge": "Zero Cost • Immediate",
                    "title": "Eco-Driving & 1–2 Carpool/WFH Days Weekly" if is_car_driver else "Trip Chaining & Zero-Idle Commuting",
                    "description": (
                        "Maintain optimal tire pressure, keep highway speeds steady at 80–90 km/h, and replace 1–2 solo drives weekly with carpooling or remote work."
                        if is_car_driver
                        else "Bundle errands into single loops and adopt smooth acceleration to cut weekly fuel burn by 15–20%."
                    ),
                    "action_step": "Block 2 days/week on your calendar for carpooling, transit, or remote work.",
                    "annual_co2_saved_kg": max(140, quick_co2),
                    "annual_financial_saved": format_currency(quick_money, currency),
                },
                {
                    "tier": "Smart Swaps",
                    "cost_badge": "Low Cost • High Impact",
                    "title": "Swap Short-Haul Flights for Overnight Rail" if is_heavy_flyer else "Shift Mid-Week Trips to Metro / E-Bike",
                    "description": (
                        "Replacing 1–2 short-haul flights (<3 hrs) per year with express rail lowers per-trip emissions by up to 80%."
                        if is_heavy_flyer
                        else "Use a monthly transit pass or pedal-assist e-bike for trips under 10 km to bypass peak congestion and cut tailpipe CO₂."
                    ),
                    "action_step": "Choose rail for your next trip under 500 km." if is_heavy_flyer else "Load a monthly transit pass and test it for 3 weeks.",
                    "annual_co2_saved_kg": max(240, swap_co2),
                    "annual_financial_saved": format_currency(swap_money, currency),
                },
                {
                    "tier": "Long-Term Investments",
                    "cost_badge": "High Impact • 2–5 Yr ROI",
                    "title": "Transition to an EV or Electric Two-Wheeler" if is_car_driver else "Upgrade to Solar-Charged Micro-Mobility / EV",
                    "description": "Switching from an internal combustion vehicle to an EV cuts per-km emissions by ~72% while eliminating fuel price volatility.",
                    "action_step": "Compare 5-year total ownership cost (fuel + maintenance vs. EV incentives).",
                    "annual_co2_saved_kg": max(420, long_co2),
                    "annual_financial_saved": format_currency(long_money, currency),
                },
            ],
        }

    if top_category == "electricity":
        has_solar = form_data.get("renewable_energy") != "none"
        quick_co2 = max(160, round(sub["grid_annual_kg"] * 0.18))
        quick_money = 7200 if currency == "INR" else 190
        swap_co2 = max(220, round(sub["grid_annual_kg"] * 0.24))
        swap_money = 11500 if currency == "INR" else 290
        long_co2 = max(280, round(result["breakdown"]["electricity"] * 0.65)) if has_solar else max(600, round(sub["grid_annual_kg"] * 0.78))
        long_money = (18000 if currency == "INR" else 450) if has_solar else (34000 if currency == "INR" else 880)

        return {
            "source": "smart-fallback",
            "summary": f"Home utilities (~{round(result['estimated_monthly_kwh'])} kWh/mo) lead your footprint. Cooling discipline and clean generation yield compounding bill savings.",
            "recommendations": [
                {
                    "tier": "Quick Wins",
                    "cost_badge": "Zero Cost • Immediate",
                    "title": "24–25°C Thermostat Rule & Phantom Load Cutoff",
                    "description": "Raising AC setpoints by 2°C alongside ceiling fans trims compressor draw by 12–18%, while switched strips stop overnight standby drain.",
                    "action_step": "Set an AC auto-timer at 24°C and switch off desktop/TV strips nightly.",
                    "annual_co2_saved_kg": quick_co2,
                    "annual_financial_saved": format_currency(quick_money, currency),
                },
                {
                    "tier": "Smart Swaps",
                    "cost_badge": "Low Cost • High Impact",
                    "title": "BLDC Ceiling Fans & Electric Induction Cooking" if form_data.get("cooking_fuel") == "lpg" else "BLDC Fans, LED Retrofit & Smart Plugs",
                    "description": (
                        "Pair 28W BLDC fans with an electric induction cooktop for daily boiling and simmering—roughly twice as energy-efficient as open gas flames."
                        if form_data.get("cooking_fuel") == "lpg"
                        else "Replacing legacy ceiling fans and halogen bulbs with BLDC + LED fixtures cuts lighting and cooling draw by up to 50%."
                    ),
                    "action_step": "Upgrade your two most-used room fans and bulbs this month.",
                    "annual_co2_saved_kg": swap_co2,
                    "annual_financial_saved": format_currency(swap_money, currency),
                },
                {
                    "tier": "Long-Term Investments",
                    "cost_badge": "High Impact • 3–5 Yr ROI",
                    "title": "5-Star Inverter Appliances & Battery Storage" if has_solar else "Install Rooftop Solar (3–5 kW) or Green Tariff",
                    "description": (
                        "Pairing battery storage with 5-star inverter appliances maximizes solar self-consumption during evening peak hours."
                        if has_solar
                        else "A rooftop solar array offsets 80–95% of grid electricity emissions and locks in near-zero daytime power costs for 25 years."
                    ),
                    "action_step": "Audit your oldest high-wattage appliance for a 5-star inverter upgrade." if has_solar else "Request a net-metering solar quote or utility green-power tariff.",
                    "annual_co2_saved_kg": long_co2,
                    "annual_financial_saved": format_currency(long_money, currency),
                },
            ],
        }

    # Top category: Lifestyle & Diet
    is_meat_heavy = form_data.get("diet_type") in ("heavy_meat", "average_omnivore")
    has_waste = form_data.get("food_waste") in ("high", "medium")
    quick_co2 = max(150, round(sub["waste_annual_kg"] * 0.65)) if has_waste else 180
    quick_money = 14000 if currency == "INR" else 340
    swap_co2 = max(320, round((sub["diet_annual_kg"] - 780) * 0.45)) if is_meat_heavy else max(210, round(sub["shopping_annual_kg"] * 0.55))
    swap_money = 19500 if currency == "INR" else 480
    long_co2 = max(350, round(sub["shopping_annual_kg"] * 0.65 + 160))
    long_money = 32000 if currency == "INR" else 760

    return {
        "source": "smart-fallback",
        "summary": f"Lifestyle and {diet_label.lower()} choices account for the largest share of your footprint. High-leverage food and circular-shopping habits cut CO₂e immediately.",
        "recommendations": [
            {
                "tier": "Quick Wins",
                "cost_badge": "Zero Cost • Immediate",
                "title": "FIFO Pantry Planning & Zero-Waste Meal Prep" if has_waste else "3 Plant-Forward Days Per Week",
                "description": (
                    "Shop from a weekly meal list and rotate older perishables to the front of your fridge to slash methane-generating food waste by 60%+."
                    if has_waste
                    else "Swap red meat and heavy dairy dishes on 3 days each week for legumes, tofu, or seasonal plant bowls."
                ),
                "action_step": "Do a 5-minute fridge inventory before every grocery run." if has_waste else "Pick Mon/Wed/Fri as plant-forward dinner days.",
                "annual_co2_saved_kg": quick_co2,
                "annual_financial_saved": format_currency(quick_money, currency),
            },
            {
                "tier": "Smart Swaps",
                "cost_badge": "Low Cost • High Impact",
                "title": "Replace Red Meat with Plant Proteins & Local Produce" if is_meat_heavy else "30-Day Cooling-Off Rule & Refurbished Tech",
                "description": (
                    "Replacing beef or mutton servings with lentils, chickpeas, or poultry cuts dietary CO₂ by 40–60% while lowering weekly grocery bills."
                    if is_meat_heavy
                    else "Waiting 30 days on non-essential apparel and choosing certified refurbished electronics cuts manufacturing carbon dramatically."
                ),
                "action_step": "Try 2 new high-protein plant recipes this week." if is_meat_heavy else "Keep a 30-day wishlist before buying clothes or gadgets.",
                "annual_co2_saved_kg": swap_co2,
                "annual_financial_saved": format_currency(swap_money, currency),
            },
            {
                "tier": "Long-Term Investments",
                "cost_badge": "High Impact • Lasting Habit",
                "title": "Buy-It-For-Life Goods & Home Composting Setup",
                "description": "Invest in repairable, durable appliances and a compact balcony/kitchen composter to divert organic waste from landfills permanently.",
                "action_step": "Set up an aerobic kitchen compost bin and prioritize repair-rated brands.",
                "annual_co2_saved_kg": long_co2,
                "annual_financial_saved": format_currency(long_money, currency),
            },
        ],
    }


def _build_prompt(form_data: Dict[str, Any], result: Dict[str, Any], currency: str) -> str:
    curr_label = "USD ($)" if currency == "USD" else "INR (₹)"
    example_money = "$240" if currency == "USD" else "₹15,000"
    return f"""You are CarbonIQ, a climate engineer and personal sustainability coach.
Analyze this user's carbon footprint and return ONLY valid JSON (no markdown fences) with this exact schema:
{{
  "summary": "2-sentence personalized insight referencing their top emission source and score.",
  "recommendations": [
    {{
      "tier": "Quick Wins",
      "cost_badge": "Zero Cost • Immediate",
      "title": "Concise title",
      "description": "Specific 2-sentence explanation tailored to their profile.",
      "action_step": "One concrete step to start this week.",
      "annual_co2_saved_kg": 250,
      "annual_financial_saved": "{example_money}"
    }},
    {{
      "tier": "Smart Swaps",
      "cost_badge": "Low Cost • High Impact",
      "title": "...",
      "description": "...",
      "action_step": "...",
      "annual_co2_saved_kg": 420,
      "annual_financial_saved": "..."
    }},
    {{
      "tier": "Long-Term Investments",
      "cost_badge": "High Impact • 2-5 Yr ROI",
      "title": "...",
      "description": "...",
      "action_step": "...",
      "annual_co2_saved_kg": 850,
      "annual_financial_saved": "..."
    }}
  ]
}}

User Profile:
- Annual Total: {result['total_annual_tons']:.2f} metric tons CO2e ({round(result['total_annual_kg'])} kg)
- Grade: {result['rating']['grade']} ({result['rating']['label']})
- Top Emission Category: {result['top_category_label']}
- Breakdown: Transportation={round(result['breakdown']['transportation'])} kg/yr, Home & Utilities={round(result['breakdown']['electricity'])} kg/yr, Lifestyle & Diet={round(result['breakdown']['lifestyle'])} kg/yr
- Commute: {form_data.get('commute_mode')}, {round(result['weekly_km'])} km/week
- Flights: {form_data.get('short_haul_flights')} short-haul, {form_data.get('long_haul_flights')} long-haul/yr
- Electricity: ~{round(result['estimated_monthly_kwh'])} kWh/month, Solar={form_data.get('renewable_energy')}, Cooking={form_data.get('cooking_fuel')}
- Diet: {form_data.get('diet_type')}, Food Waste={form_data.get('food_waste')}, Shopping={form_data.get('shopping_habit')}
- Currency: {curr_label}
"""


def _parse_json_response(raw_text: str) -> Dict[str, Any]:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
    parsed = json.loads(cleaned)
    recs = parsed.get("recommendations", [])
    if not isinstance(recs, list) or len(recs) != 3:
        raise ValueError("Unexpected AI response format.")
    return parsed


def generate_ai_recommendations(
    api_key: str,
    provider: str,
    form_data: Dict[str, Any],
    result: Dict[str, Any],
    currency: str = "INR",
) -> Dict[str, Any]:
    key = (api_key or "").strip()
    if not key:
        return generate_fallback_recommendations(form_data, result, currency)

    resolved = ("gemini" if key.startswith("AIza") else "openai") if provider == "auto" else provider
    prompt = _build_prompt(form_data, result, currency)

    if resolved == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
        resp = requests.post(
            url,
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.45, "responseMimeType": "application/json"},
            },
            timeout=25,
        )
        if not resp.ok:
            raise RuntimeError(f"Gemini API error ({resp.status_code}): {resp.text[:140]}")
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = _parse_json_response(text)
        return {"source": "gemini", "summary": parsed["summary"], "recommendations": parsed["recommendations"]}

    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": "gpt-4o-mini",
            "temperature": 0.45,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "You are CarbonIQ, a carbon footprint advisor returning valid JSON only."},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=25,
    )
    if not resp.ok:
        raise RuntimeError(f"OpenAI API error ({resp.status_code}): {resp.text[:140]}")
    data = resp.json()
    text = data["choices"][0]["message"]["content"]
    parsed = _parse_json_response(text)
    return {"source": "openai", "summary": parsed["summary"], "recommendations": parsed["recommendations"]}
