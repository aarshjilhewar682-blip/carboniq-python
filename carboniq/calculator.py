"""Core carbon footprint calculation and live What-If simulation engine."""

import math
from typing import Any, Dict

from .emission_factors import (
    BENCHMARKS,
    COMMUTE_MODES,
    COOKING_FUELS,
    DIET_TYPES,
    ELECTRICITY_CONSTANTS,
    FLIGHT_FACTORS,
    FOOD_WASTE_LEVELS,
    KG_CO2_PER_TREE_YEAR,
    KM_PER_MILE,
    MONTHS_PER_YEAR,
    RATING_BANDS,
    RENEWABLE_OPTIONS,
    SHOPPING_HABITS,
    WEEKS_PER_YEAR,
)


def format_currency(amount: float, currency: str = "INR") -> str:
    safe_amount = max(0, round(amount))
    if currency == "USD":
        return f"${safe_amount:,}"
    return f"₹{safe_amount:,}"


def convert_distance(value: float, from_unit: str, to_unit: str) -> int:
    if from_unit == to_unit:
        return int(round(value))
    if from_unit == "metric" and to_unit == "imperial":
        return round(value / KM_PER_MILE)
    return round(value * KM_PER_MILE)


def get_sustainability_rating(annual_tons: float) -> Dict[str, Any]:
    for band in RATING_BANDS:
        if annual_tons <= band["max_tons"]:
            return band
    return RATING_BANDS[-1]


def get_estimated_monthly_kwh(form_data: Dict[str, Any], currency: str = "INR") -> float:
    if form_data.get("electricity_input_mode", "kwh") == "kwh":
        return max(0.0, float(form_data.get("monthly_kwh", 0) or 0))
    bill = max(0.0, float(form_data.get("monthly_bill", 0) or 0))
    tariff = ELECTRICITY_CONSTANTS["tariff_per_kwh"].get(currency, 7.5)
    return bill / tariff


def calculate_carbon_footprint(
    form_data: Dict[str, Any],
    unit_system: str = "metric",
    currency: str = "INR",
) -> Dict[str, Any]:
    # 1. Transportation
    commute_cfg = COMMUTE_MODES.get(form_data.get("commute_mode"), COMMUTE_MODES["petrol_car"])
    raw_distance = max(0.0, float(form_data.get("weekly_distance", 0) or 0))
    weekly_km = raw_distance * KM_PER_MILE if unit_system == "imperial" else raw_distance
    commute_annual_kg = weekly_km * WEEKS_PER_YEAR * commute_cfg["factor_kg_per_km"]

    short_haul_count = max(0, int(form_data.get("short_haul_flights", 0) or 0))
    long_haul_count = max(0, int(form_data.get("long_haul_flights", 0) or 0))
    short_haul_annual_kg = short_haul_count * FLIGHT_FACTORS["short_haul_kg"]
    long_haul_annual_kg = long_haul_count * FLIGHT_FACTORS["long_haul_kg"]
    flights_annual_kg = short_haul_annual_kg + long_haul_annual_kg
    transportation_annual_kg = commute_annual_kg + flights_annual_kg

    # 2. Home & Utilities
    est_monthly_kwh = get_estimated_monthly_kwh(form_data, currency)
    grid_factor = ELECTRICITY_CONSTANTS["grid_kg_per_kwh"].get(currency, 0.71)
    renewable_cfg = RENEWABLE_OPTIONS.get(form_data.get("renewable_energy"), RENEWABLE_OPTIONS["none"])
    grid_annual_kg = est_monthly_kwh * MONTHS_PER_YEAR * grid_factor * renewable_cfg["grid_multiplier"]

    cooking_cfg = COOKING_FUELS.get(form_data.get("cooking_fuel"), COOKING_FUELS["lpg"])
    cooking_solar_mult = (
        renewable_cfg["grid_multiplier"] if form_data.get("cooking_fuel") == "electric_induction" else 1.0
    )
    cooking_annual_kg = cooking_cfg["monthly_kg_co2"] * MONTHS_PER_YEAR * cooking_solar_mult
    electricity_annual_kg = grid_annual_kg + cooking_annual_kg

    # 3. Lifestyle & Diet
    diet_cfg = DIET_TYPES.get(form_data.get("diet_type"), DIET_TYPES["average_omnivore"])
    waste_cfg = FOOD_WASTE_LEVELS.get(form_data.get("food_waste"), FOOD_WASTE_LEVELS["medium"])
    shop_cfg = SHOPPING_HABITS.get(form_data.get("shopping_habit"), SHOPPING_HABITS["moderate"])

    diet_annual_kg = diet_cfg["annual_kg_co2"]
    waste_annual_kg = waste_cfg["annual_kg_co2"]
    shopping_annual_kg = shop_cfg["annual_kg_co2"]
    lifestyle_annual_kg = diet_annual_kg + waste_annual_kg + shopping_annual_kg

    # Totals
    total_annual_kg = transportation_annual_kg + electricity_annual_kg + lifestyle_annual_kg
    total_monthly_kg = total_annual_kg / MONTHS_PER_YEAR
    total_annual_tons = total_annual_kg / 1000.0
    total_monthly_tons = total_monthly_kg / 1000.0
    safe_total = total_annual_kg if total_annual_kg > 0 else 1.0

    category_items = [
        {
            "key": "transportation",
            "name": "Transportation",
            "annual_kg": transportation_annual_kg,
            "monthly_kg": transportation_annual_kg / MONTHS_PER_YEAR,
            "percentage": (transportation_annual_kg / safe_total) * 100.0,
        },
        {
            "key": "electricity",
            "name": "Home & Utilities",
            "annual_kg": electricity_annual_kg,
            "monthly_kg": electricity_annual_kg / MONTHS_PER_YEAR,
            "percentage": (electricity_annual_kg / safe_total) * 100.0,
        },
        {
            "key": "lifestyle",
            "name": "Lifestyle & Diet",
            "annual_kg": lifestyle_annual_kg,
            "monthly_kg": lifestyle_annual_kg / MONTHS_PER_YEAR,
            "percentage": (lifestyle_annual_kg / safe_total) * 100.0,
        },
    ]

    top_cat = max(category_items, key=lambda c: c["annual_kg"])
    trees_needed = math.ceil(total_annual_kg / KG_CO2_PER_TREE_YEAR)
    rating = get_sustainability_rating(total_annual_tons)

    india_avg = BENCHMARKS["india_national_tons"]
    global_avg = BENCHMARKS["global_average_tons"]
    paris_target = BENCHMARKS["paris_target_tons"]

    return {
        "total_annual_kg": total_annual_kg,
        "total_monthly_kg": total_monthly_kg,
        "total_annual_tons": total_annual_tons,
        "total_monthly_tons": total_monthly_tons,
        "trees_needed": trees_needed,
        "rating": rating,
        "top_category": top_cat["key"],
        "top_category_label": top_cat["name"],
        "estimated_monthly_kwh": est_monthly_kwh,
        "weekly_km": weekly_km,
        "breakdown": {
            "transportation": transportation_annual_kg,
            "electricity": electricity_annual_kg,
            "lifestyle": lifestyle_annual_kg,
        },
        "sub_breakdown": {
            "commute_annual_kg": commute_annual_kg,
            "short_haul_annual_kg": short_haul_annual_kg,
            "long_haul_annual_kg": long_haul_annual_kg,
            "flights_annual_kg": flights_annual_kg,
            "grid_annual_kg": grid_annual_kg,
            "cooking_annual_kg": cooking_annual_kg,
            "diet_annual_kg": diet_annual_kg,
            "waste_annual_kg": waste_annual_kg,
            "shopping_annual_kg": shopping_annual_kg,
        },
        "category_items": category_items,
        "comparisons": {
            "india_avg_tons": india_avg,
            "global_avg_tons": global_avg,
            "paris_target_tons": paris_target,
            "vs_india_pct": ((total_annual_tons - india_avg) / india_avg) * 100.0,
            "vs_global_pct": ((total_annual_tons - global_avg) / global_avg) * 100.0,
            "vs_paris_pct": ((total_annual_tons - paris_target) / paris_target) * 100.0,
        },
    }


def calculate_simulated_footprint(
    base_result: Dict[str, Any],
    simulator_state: Dict[str, int],
) -> Dict[str, Any]:
    sub = base_result["sub_breakdown"]

    saved_commute_kg = sub["commute_annual_kg"] * (simulator_state.get("car_reduction_pct", 0) / 100.0)
    saved_electricity_kg = sub["grid_annual_kg"] * (simulator_state.get("electricity_reduction_pct", 0) / 100.0)

    vegan_baseline_kg = DIET_TYPES["vegan"]["annual_kg_co2"]
    reducible_diet_kg = max(0.0, sub["diet_annual_kg"] - vegan_baseline_kg)
    meal_shift_ratio = min(1.0, simulator_state.get("plant_based_meals_per_week", 0) / 14.0)
    saved_diet_kg = reducible_diet_kg * meal_shift_ratio

    lifestyle_shift_ratio = simulator_state.get("shopping_flight_reduction_pct", 0) / 100.0
    saved_shopping_kg = sub["shopping_annual_kg"] * lifestyle_shift_ratio * 0.75
    saved_short_haul_kg = sub["short_haul_annual_kg"] * lifestyle_shift_ratio

    saved_annual_kg = (
        saved_commute_kg
        + saved_electricity_kg
        + saved_diet_kg
        + saved_shopping_kg
        + saved_short_haul_kg
    )
    projected_annual_kg = max(0.0, base_result["total_annual_kg"] - saved_annual_kg)
    projected_annual_tons = projected_annual_kg / 1000.0
    saved_annual_tons = saved_annual_kg / 1000.0
    saved_pct = (saved_annual_kg / base_result["total_annual_kg"] * 100.0) if base_result["total_annual_kg"] > 0 else 0.0

    return {
        "projected_annual_kg": projected_annual_kg,
        "projected_annual_tons": projected_annual_tons,
        "saved_annual_kg": saved_annual_kg,
        "saved_annual_tons": saved_annual_tons,
        "saved_pct": saved_pct,
        "projected_rating": get_sustainability_rating(projected_annual_tons),
        "projected_trees": math.ceil(projected_annual_kg / KG_CO2_PER_TREE_YEAR),
        "savings_by_lever": {
            "commute": saved_commute_kg,
            "electricity": saved_electricity_kg,
            "diet": saved_diet_kg,
            "shopping_and_flights": saved_shopping_kg + saved_short_haul_kg,
        },
    }
