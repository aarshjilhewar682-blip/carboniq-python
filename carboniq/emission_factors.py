"""Emission factors, benchmarks, and default presets for CarbonIQ."""

KM_PER_MILE = 1.60934
KG_CO2_PER_TREE_YEAR = 21.77
WEEKS_PER_YEAR = 52
MONTHS_PER_YEAR = 12

COMMUTE_MODES = {
    "petrol_car": {
        "id": "petrol_car",
        "label": "Petrol Car",
        "factor_kg_per_km": 0.192,
        "description": "Conventional gasoline passenger vehicle",
    },
    "diesel_car": {
        "id": "diesel_car",
        "label": "Diesel Car",
        "factor_kg_per_km": 0.171,
        "description": "Diesel passenger vehicle",
    },
    "ev": {
        "id": "ev",
        "label": "Electric Vehicle (EV)",
        "factor_kg_per_km": 0.053,
        "description": "Battery EV charged on blended grid power",
    },
    "two_wheeler": {
        "id": "two_wheeler",
        "label": "Two-Wheeler",
        "factor_kg_per_km": 0.084,
        "description": "Petrol scooter or motorcycle",
    },
    "public_transit": {
        "id": "public_transit",
        "label": "Public Transit",
        "factor_kg_per_km": 0.045,
        "description": "Metro, city bus, or commuter rail",
    },
    "auto_rickshaw": {
        "id": "auto_rickshaw",
        "label": "Auto-Rickshaw",
        "factor_kg_per_km": 0.110,
        "description": "Shared or metered three-wheeler",
    },
    "cab_rideshare": {
        "id": "cab_rideshare",
        "label": "Cab / Rideshare",
        "factor_kg_per_km": 0.185,
        "description": "App-based taxi or ride-hailing",
    },
    "walk_cycle": {
        "id": "walk_cycle",
        "label": "Walk / Cycle",
        "factor_kg_per_km": 0.0,
        "description": "Zero-emission active mobility",
    },
}

FLIGHT_FACTORS = {
    "short_haul_kg": 250.0,   # < 3 hrs one-way leg
    "long_haul_kg": 1100.0,   # > 3 hrs one-way leg
}

ELECTRICITY_CONSTANTS = {
    "grid_kg_per_kwh": {"INR": 0.71, "USD": 0.42},
    "tariff_per_kwh": {"INR": 7.5, "USD": 0.16},
}

RENEWABLE_OPTIONS = {
    "none": {
        "id": "none",
        "label": "None (100% Grid)",
        "grid_multiplier": 1.0,
        "description": "Standard utility grid electricity",
    },
    "partial_solar": {
        "id": "partial_solar",
        "label": "Partial Solar",
        "grid_multiplier": 0.55,
        "description": "45% offset from rooftop or community solar",
    },
    "full_solar": {
        "id": "full_solar",
        "label": "100% Solar",
        "grid_multiplier": 0.06,
        "description": "Net-zero solar with minimal lifecycle overhead",
    },
}

COOKING_FUELS = {
    "lpg": {
        "id": "lpg",
        "label": "LPG Cylinder",
        "monthly_kg_co2": 36.0,
        "description": "Liquefied petroleum gas cylinders",
    },
    "png": {
        "id": "png",
        "label": "Piped Natural Gas",
        "monthly_kg_co2": 26.0,
        "description": "Metered PNG / natural gas stove",
    },
    "electric_induction": {
        "id": "electric_induction",
        "label": "Electric Induction",
        "monthly_kg_co2": 18.0,
        "description": "High-efficiency induction cooktop",
    },
}

DIET_TYPES = {
    "heavy_meat": {
        "id": "heavy_meat",
        "label": "Heavy Meat",
        "annual_kg_co2": 2550.0,
        "description": "Meat with most meals (red meat frequent)",
    },
    "average_omnivore": {
        "id": "average_omnivore",
        "label": "Average Omnivore",
        "annual_kg_co2": 1850.0,
        "description": "Balanced mix of meat, dairy, and plants",
    },
    "vegetarian": {
        "id": "vegetarian",
        "label": "Vegetarian",
        "annual_kg_co2": 1150.0,
        "description": "Plant-forward with dairy/eggs, no meat",
    },
    "vegan": {
        "id": "vegan",
        "label": "Vegan",
        "annual_kg_co2": 780.0,
        "description": "100% plant-based diet",
    },
}

FOOD_WASTE_LEVELS = {
    "low": {
        "id": "low",
        "label": "Low",
        "annual_kg_co2": 65.0,
        "description": "Rarely throw away food (<5%)",
    },
    "medium": {
        "id": "medium",
        "label": "Medium",
        "annual_kg_co2": 215.0,
        "description": "Occasional leftovers discarded (~15%)",
    },
    "high": {
        "id": "high",
        "label": "High",
        "annual_kg_co2": 450.0,
        "description": "Frequent spoiled groceries & plate waste (~30%)",
    },
}

SHOPPING_HABITS = {
    "minimal": {
        "id": "minimal",
        "label": "Minimal",
        "annual_kg_co2": 240.0,
        "description": "Buy only essentials, repair & reuse",
    },
    "moderate": {
        "id": "moderate",
        "label": "Moderate",
        "annual_kg_co2": 660.0,
        "description": "Seasonal wardrobe & occasional gadgets",
    },
    "frequent": {
        "id": "frequent",
        "label": "Frequent",
        "annual_kg_co2": 1440.0,
        "description": "Regular fashion hauls & tech upgrades",
    },
}

BENCHMARKS = {
    "india_national_tons": 2.0,
    "global_average_tons": 4.7,
    "paris_target_tons": 2.0,
}

RATING_BANDS = [
    {"max_tons": 1.5, "grade": "A+", "label": "Climate Champion", "color": "#0F766E"},
    {"max_tons": 2.0, "grade": "A", "label": "Paris-Aligned", "color": "#15803D"},
    {"max_tons": 3.0, "grade": "B", "label": "Eco-Conscious", "color": "#4D7C0F"},
    {"max_tons": 4.5, "grade": "C", "label": "Moderate Impact", "color": "#A16207"},
    {"max_tons": 6.5, "grade": "D", "label": "Above Global Avg", "color": "#C2410C"},
    {"max_tons": 9.0, "grade": "E", "label": "High Footprint", "color": "#B91C1C"},
    {"max_tons": float("inf"), "grade": "F", "label": "Critical Impact", "color": "#991B1B"},
]

DEFAULT_FORM_DATA = {
    "commute_mode": "petrol_car",
    "weekly_distance": 140,
    "short_haul_flights": 2,
    "long_haul_flights": 0,
    "electricity_input_mode": "kwh",
    "monthly_kwh": 260,
    "monthly_bill": 1950,
    "cooking_fuel": "lpg",
    "renewable_energy": "none",
    "diet_type": "average_omnivore",
    "food_waste": "medium",
    "shopping_habit": "moderate",
}

QUICK_PRESETS = {
    "Urban Commuter": {
        "commute_mode": "petrol_car",
        "weekly_distance": 160,
        "short_haul_flights": 2,
        "long_haul_flights": 0,
        "electricity_input_mode": "kwh",
        "monthly_kwh": 290,
        "monthly_bill": 2175,
        "cooking_fuel": "lpg",
        "renewable_energy": "none",
        "diet_type": "average_omnivore",
        "food_waste": "medium",
        "shopping_habit": "moderate",
    },
    "Eco Minimalist": {
        "commute_mode": "public_transit",
        "weekly_distance": 75,
        "short_haul_flights": 0,
        "long_haul_flights": 0,
        "electricity_input_mode": "kwh",
        "monthly_kwh": 140,
        "monthly_bill": 1050,
        "cooking_fuel": "electric_induction",
        "renewable_energy": "partial_solar",
        "diet_type": "vegetarian",
        "food_waste": "low",
        "shopping_habit": "minimal",
    },
    "Frequent Flyer": {
        "commute_mode": "diesel_car",
        "weekly_distance": 240,
        "short_haul_flights": 6,
        "long_haul_flights": 2,
        "electricity_input_mode": "kwh",
        "monthly_kwh": 480,
        "monthly_bill": 3600,
        "cooking_fuel": "png",
        "renewable_energy": "none",
        "diet_type": "heavy_meat",
        "food_waste": "high",
        "shopping_habit": "frequent",
    },
}

DEFAULT_SIMULATOR_STATE = {
    "car_reduction_pct": 0,
    "electricity_reduction_pct": 0,
    "plant_based_meals_per_week": 0,
    "shopping_flight_reduction_pct": 0,
}
