"""CarbonIQ – Personal Carbon Footprint Predictor & AI Coach (Streamlit App)."""

from html import escape
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from carboniq.ai_coach import generate_ai_recommendations, generate_fallback_recommendations
from carboniq.calculator import (
    calculate_carbon_footprint,
    calculate_simulated_footprint,
    convert_distance,
    get_estimated_monthly_kwh,
)
from carboniq.emission_factors import (
    COMMUTE_MODES,
    COOKING_FUELS,
    DEFAULT_FORM_DATA,
    DEFAULT_SIMULATOR_STATE,
    DIET_TYPES,
    ELECTRICITY_CONSTANTS,
    FOOD_WASTE_LEVELS,
    QUICK_PRESETS,
    RENEWABLE_OPTIONS,
    SHOPPING_HABITS,
)
from carboniq.report_export import build_action_plan_pdf, build_action_plan_text
from carboniq.storage import clear_history, init_db, load_history, save_assessment
from carboniq.styles import get_theme_css

FAVICON_PATH = Path(__file__).parent / "assets" / "favicon.png"

st.set_page_config(
    page_title="CarbonIQ — Carbon Footprint Predictor & AI Coach",
    page_icon=str(FAVICON_PATH) if FAVICON_PATH.exists() else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)


def init_state() -> None:
    defaults = {
        "dark_mode": False,
        "unit_system": "metric",
        "currency": "INR",
        "view": "wizard",
        "wizard_step": 1,
        "form_data": dict(DEFAULT_FORM_DATA),
        "simulator": dict(DEFAULT_SIMULATOR_STATE),
        "form_version": 0,
        "api_key": "",
        "provider": "auto",
        "ai_plan": None,
        "ai_error": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def bump_form_version() -> None:
    st.session_state.form_version += 1


def apply_preset(preset_data: dict) -> None:
    updated = dict(preset_data)
    if st.session_state.unit_system == "imperial":
        updated["weekly_distance"] = convert_distance(updated["weekly_distance"], "metric", "imperial")
    if st.session_state.currency == "USD":
        updated["monthly_bill"] = max(
            0,
            round(
                (updated["monthly_bill"] / ELECTRICITY_CONSTANTS["tariff_per_kwh"]["INR"])
                * ELECTRICITY_CONSTANTS["tariff_per_kwh"]["USD"]
            ),
        )
    st.session_state.form_data = updated
    bump_form_version()


def switch_unit(next_unit: str) -> None:
    cur = st.session_state.unit_system
    if not next_unit or next_unit == cur:
        return
    st.session_state.form_data["weekly_distance"] = convert_distance(
        st.session_state.form_data["weekly_distance"], cur, next_unit
    )
    st.session_state.unit_system = next_unit
    bump_form_version()


def switch_currency(next_currency: str) -> None:
    cur = st.session_state.currency
    if not next_currency or next_currency == cur:
        return
    prev_tariff = ELECTRICITY_CONSTANTS["tariff_per_kwh"][cur]
    next_tariff = ELECTRICITY_CONSTANTS["tariff_per_kwh"][next_currency]
    st.session_state.form_data["monthly_bill"] = max(
        0, round((st.session_state.form_data["monthly_bill"] / prev_tariff) * next_tariff)
    )
    st.session_state.currency = next_currency
    bump_form_version()


def reset_all() -> None:
    st.session_state.form_data = dict(DEFAULT_FORM_DATA)
    st.session_state.simulator = dict(DEFAULT_SIMULATOR_STATE)
    st.session_state.unit_system = "metric"
    st.session_state.wizard_step = 1
    st.session_state.ai_plan = None
    st.session_state.ai_error = ""
    st.session_state.view = "wizard"
    bump_form_version()


def render_topbar() -> None:
    ver = st.session_state.form_version
    brand_col, unit_col, curr_col, theme_col = st.columns(
        [5.3, 1.5, 1.8, 1.4], vertical_alignment="center"
    )
    with brand_col:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:0.7rem;">
              <svg width="28" height="28" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                <rect x="2" y="2" width="60" height="60" rx="14" fill="var(--ciq-accent)"/>
                <path d="M44 21C38.8 15.8 30.2 15.8 24 21C17.8 26.2 17.8 37.8 24 43C30.2 48.2 38.8 48.2 44 43" stroke="var(--ciq-accent-text)" stroke-width="6" stroke-linecap="round"/>
                <circle cx="33" cy="32" r="5" fill="var(--ciq-accent-text)"/>
              </svg>
              <div>
                <div style="font-size:1.28rem;font-weight:700;letter-spacing:-0.03em;line-height:1.1;">
                  Carbon<span style="color:var(--ciq-accent);">IQ</span>
                </div>
                <div class="ciq-muted" style="font-size:0.76rem;line-height:1.2;">
                  Personal Carbon Predictor &amp; AI Coach
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with unit_col:
        unit_choice = st.segmented_control(
            "Unit",
            options=["metric", "imperial"],
            format_func=lambda x: "km" if x == "metric" else "mi",
            default=st.session_state.unit_system,
            label_visibility="collapsed",
            key=f"top_unit_seg_{ver}",
        )
        if unit_choice and unit_choice != st.session_state.unit_system:
            switch_unit(unit_choice)
            st.rerun()

    with curr_col:
        curr_choice = st.segmented_control(
            "Currency",
            options=["INR", "USD"],
            format_func=lambda x: "₹ INR" if x == "INR" else "$ USD",
            default=st.session_state.currency,
            label_visibility="collapsed",
            key=f"top_curr_seg_{ver}",
        )
        if curr_choice and curr_choice != st.session_state.currency:
            switch_currency(curr_choice)
            st.rerun()

    with theme_col:
        label = "Light UI" if st.session_state.dark_mode else "Dark UI"
        if st.button(label, width="stretch", key="theme_toggle_btn"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown('<div class="ciq-topbar"></div>', unsafe_allow_html=True)


def render_live_ledger(result: dict) -> None:
    paris_delta = result["total_annual_tons"] - result["comparisons"]["paris_target_tons"]
    delta_text = (
        f"{abs(paris_delta):.2f} t below Paris 2.0t target"
        if paris_delta <= 0
        else f"+{paris_delta:.2f} t above Paris 2.0t target"
    )
    bars_html = ""
    for item in result["category_items"]:
        bars_html += f"""
        <div style="margin-bottom:0.75rem;">
          <div style="display:flex;justify-content:space-between;font-size:0.82rem;margin-bottom:0.25rem;">
            <span style="font-weight:500;">{escape(item['name'])}</span>
            <span class="ciq-mono" style="font-weight:600;">{round(item['annual_kg']):,} kg ({item['percentage']:.0f}%)</span>
          </div>
          <div class="ciq-bar-track" style="margin:0;">
            <div class="ciq-bar-fill" style="width:{min(100, item['percentage']):.1f}%;"></div>
          </div>
        </div>
        """

    st.markdown(
        f"""
        <div class="ciq-ledger">
          <div class="ciq-eyebrow">Live Footprint Ledger</div>
          <div style="display:flex;align-items:baseline;justify-content:space-between;gap:0.5rem;">
            <div>
              <span class="ciq-mono" style="font-size:2.15rem;font-weight:700;">{result['total_annual_tons']:.2f}</span>
              <span class="ciq-muted" style="font-size:0.88rem;font-weight:500;"> t CO₂e / yr</span>
            </div>
            <span class="ciq-grade-pill" style="background:{result['rating']['color']};font-size:1rem;height:1.95rem;">
              {escape(result['rating']['grade'])}
            </span>
          </div>
          <div class="ciq-muted" style="font-size:0.8rem;margin-top:0.25rem;">
            <span class="ciq-mono">{round(result['total_monthly_kg']):,} kg/mo</span> &middot; {escape(delta_text)}
          </div>
          <div class="ciq-divider"></div>
          {bars_html}
          <div class="ciq-divider"></div>
          <div style="display:flex;justify-content:space-between;font-size:0.8rem;">
            <span class="ciq-muted">Trees to offset</span>
            <span class="ciq-mono" style="font-weight:600;">{result['trees_needed']:,} trees/yr</span>
          </div>
          <div style="display:flex;justify-content:space-between;font-size:0.8rem;margin-top:0.3rem;">
            <span class="ciq-muted">Classification</span>
            <span style="font-weight:600;">{escape(result['rating']['label'])}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_wizard(live_result: dict) -> None:
    step = st.session_state.wizard_step
    form = st.session_state.form_data
    ver = st.session_state.form_version
    unit = st.session_state.unit_system
    currency = st.session_state.currency
    dist_unit = "mi" if unit == "imperial" else "km"
    max_dist = 500 if unit == "imperial" else 800

    st.markdown(
        """
        <div style="margin-bottom:1.15rem;">
          <div class="ciq-eyebrow">3-Step Carbon Diagnostic</div>
          <h1 style="margin:0;font-size:1.85rem;font-weight:700;">Measure your annual carbon footprint.</h1>
          <p class="ciq-muted" style="margin:0.32rem 0 0;font-size:0.94rem;">
            Select your commute, home energy, and lifestyle profile. Watch the live ledger update in real time.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick-fill presets bar
    preset_cols = st.columns([1.4, 1.4, 1.4, 1.4, 4.4], vertical_alignment="center")
    with preset_cols[0]:
        st.markdown(
            '<span class="ciq-muted" style="font-size:0.8rem;font-weight:600;">Sample profiles:</span>',
            unsafe_allow_html=True,
        )
    for idx, (pname, pdata) in enumerate(QUICK_PRESETS.items(), start=1):
        with preset_cols[idx]:
            if st.button(pname, key=f"preset_{pname}", width="stretch"):
                apply_preset(pdata)
                st.rerun()

    st.write("")
    main_col, ledger_col = st.columns([6.6, 3.4], gap="large")

    with main_col:
        with st.container(border=True):
            step_labels = {1: "01 Transportation", 2: "02 Home & Utilities", 3: "03 Lifestyle & Diet"}
            s_cols = st.columns(3)
            for s_num, s_lbl in step_labels.items():
                with s_cols[s_num - 1]:
                    btn_type = "primary" if step == s_num else "secondary"
                    if st.button(s_lbl, key=f"step_nav_{s_num}", type=btn_type, width="stretch"):
                        st.session_state.wizard_step = s_num
                        st.rerun()

            pct = round((step / 3) * 100)
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;font-size:0.78rem;margin-top:0.5rem;">
                  <span class="ciq-muted">Step {step} of 3</span>
                  <span class="ciq-mono ciq-muted">{pct}% complete</span>
                </div>
                <div class="ciq-bar-track" data-step="{step}"><div class="ciq-bar-fill" style="width:{pct}%;"></div></div>
                """,
                unsafe_allow_html=True,
            )

            if step == 1:
                st.markdown("#### 1. Primary Commute Mode")
                mode_keys = list(COMMUTE_MODES.keys())
                # Render crisp 4x2 interactive tile grid
                for row_start in (0, 4):
                    row_cols = st.columns(4, gap="small")
                    for offset in range(4):
                        idx = row_start + offset
                        if idx >= len(mode_keys):
                            continue
                        m_key = mode_keys[idx]
                        m_info = COMMUTE_MODES[m_key]
                        is_sel = form["commute_mode"] == m_key
                        factor_display = (
                            f"{m_info['factor_kg_per_km'] * 1.60934:.3f} kg/mi"
                            if unit == "imperial"
                            else f"{m_info['factor_kg_per_km']:.3f} kg/km"
                        )
                        tile_lbl = f"{m_info['label']}\n{factor_display}"
                        with row_cols[offset]:
                            if st.button(
                                tile_lbl,
                                key=f"tile_commute_{m_key}_{ver}",
                                type="primary" if is_sel else "secondary",
                                width="stretch",
                                help=m_info["description"],
                            ):
                                form["commute_mode"] = m_key
                                st.rerun()

                active_mode = COMMUTE_MODES.get(form["commute_mode"], COMMUTE_MODES["petrol_car"])
                st.caption(f"Selected: **{active_mode['label']}** — {active_mode['description']}")

                st.markdown(f"#### 2. Weekly Commute & Local Travel Distance ({dist_unit})")
                dist_val = st.slider(
                    f"Weekly distance ({dist_unit}/week)",
                    min_value=0,
                    max_value=max_dist,
                    value=min(max_dist, int(form["weekly_distance"])),
                    step=5,
                    key=f"w_dist_{ver}",
                )
                form["weekly_distance"] = dist_val

                st.markdown("#### 3. Air Travel (One-Way Flights / Year)")
                f_col1, f_col2 = st.columns(2)
                with f_col1:
                    form["short_haul_flights"] = st.number_input(
                        "Short-Haul (<3 hrs, ~250 kg each)",
                        min_value=0,
                        max_value=50,
                        value=int(form["short_haul_flights"]),
                        step=1,
                        key=f"w_short_flights_{ver}",
                    )
                with f_col2:
                    form["long_haul_flights"] = st.number_input(
                        "Long-Haul (>3 hrs, ~1,100 kg each)",
                        min_value=0,
                        max_value=30,
                        value=int(form["long_haul_flights"]),
                        step=1,
                        key=f"w_long_flights_{ver}",
                    )

            elif step == 2:
                st.markdown("#### 1. Monthly Electricity Consumption")
                input_mode = st.segmented_control(
                    "Electricity input method",
                    options=["kwh", "bill"],
                    default=form["electricity_input_mode"],
                    format_func=lambda m: "Meter Units (kWh)"
                    if m == "kwh"
                    else f"Monthly Bill ({'₹' if currency == 'INR' else '$'})",
                    label_visibility="collapsed",
                    key=f"w_elec_mode_{ver}",
                )
                if input_mode:
                    form["electricity_input_mode"] = input_mode

                if form["electricity_input_mode"] == "kwh":
                    form["monthly_kwh"] = st.slider(
                        "Monthly electricity (kWh / month)",
                        min_value=0,
                        max_value=1500,
                        value=min(1500, int(form["monthly_kwh"])),
                        step=10,
                        key=f"w_kwh_{ver}",
                    )
                else:
                    max_bill = 400 if currency == "USD" else 12000
                    step_bill = 5 if currency == "USD" else 150
                    sym = "$" if currency == "USD" else "₹"
                    form["monthly_bill"] = st.slider(
                        f"Monthly electricity bill ({sym} / month)",
                        min_value=0,
                        max_value=max_bill,
                        value=min(max_bill, int(form["monthly_bill"])),
                        step=step_bill,
                        key=f"w_bill_{ver}",
                    )

                est_kwh = round(get_estimated_monthly_kwh(form, currency))
                st.caption(f"Estimated electricity draw: **~{est_kwh:,} kWh / month**")

                st.markdown("#### 2. Primary Cooking Fuel")
                cook_keys = list(COOKING_FUELS.keys())
                cook_choice = st.segmented_control(
                    "Primary cooking fuel",
                    options=cook_keys,
                    default=form["cooking_fuel"],
                    format_func=lambda k: COOKING_FUELS[k]["label"],
                    label_visibility="collapsed",
                    key=f"w_cook_{ver}",
                )
                if cook_choice:
                    form["cooking_fuel"] = cook_choice
                st.caption(COOKING_FUELS[form["cooking_fuel"]]["description"])

                st.markdown("#### 3. Renewable Energy Usage")
                ren_keys = list(RENEWABLE_OPTIONS.keys())
                ren_choice = st.segmented_control(
                    "Renewable energy",
                    options=ren_keys,
                    default=form["renewable_energy"],
                    format_func=lambda k: RENEWABLE_OPTIONS[k]["label"],
                    label_visibility="collapsed",
                    key=f"w_ren_{ver}",
                )
                if ren_choice:
                    form["renewable_energy"] = ren_choice
                st.caption(RENEWABLE_OPTIONS[form["renewable_energy"]]["description"])

            else:
                st.markdown("#### 1. Diet Type")
                diet_keys = list(DIET_TYPES.keys())
                d_row = st.columns(2, gap="small")
                d_row2 = st.columns(2, gap="small")
                diet_slots = [d_row[0], d_row[1], d_row2[0], d_row2[1]]
                for idx, d_key in enumerate(diet_keys):
                    d_info = DIET_TYPES[d_key]
                    is_sel = form["diet_type"] == d_key
                    lbl = f"{d_info['label']}\n{d_info['annual_kg_co2']/1000:.2f} t/yr"
                    with diet_slots[idx]:
                        if st.button(
                            lbl,
                            key=f"tile_diet_{d_key}_{ver}",
                            type="primary" if is_sel else "secondary",
                            width="stretch",
                            help=d_info["description"],
                        ):
                            form["diet_type"] = d_key
                            st.rerun()
                st.caption(
                    f"Selected: **{DIET_TYPES[form['diet_type']]['label']}** — {DIET_TYPES[form['diet_type']]['description']}"
                )

                st.markdown("#### 2. Weekly Food Waste Level")
                waste_keys = list(FOOD_WASTE_LEVELS.keys())
                waste_choice = st.segmented_control(
                    "Food waste",
                    options=waste_keys,
                    default=form["food_waste"],
                    format_func=lambda k: FOOD_WASTE_LEVELS[k]["label"],
                    label_visibility="collapsed",
                    key=f"w_waste_{ver}",
                )
                if waste_choice:
                    form["food_waste"] = waste_choice
                st.caption(FOOD_WASTE_LEVELS[form["food_waste"]]["description"])

                st.markdown("#### 3. Monthly Shopping Habits (Clothes & Electronics)")
                shop_keys = list(SHOPPING_HABITS.keys())
                shop_choice = st.segmented_control(
                    "Shopping habits",
                    options=shop_keys,
                    default=form["shopping_habit"],
                    format_func=lambda k: SHOPPING_HABITS[k]["label"],
                    label_visibility="collapsed",
                    key=f"w_shop_{ver}",
                )
                if shop_choice:
                    form["shopping_habit"] = shop_choice
                st.caption(SHOPPING_HABITS[form["shopping_habit"]]["description"])

            st.markdown('<div class="ciq-divider"></div>', unsafe_allow_html=True)
            nav_left, _, nav_right = st.columns([2.2, 5.2, 2.6])
            with nav_left:
                if step > 1 and st.button("← Previous", width="stretch", key="wiz_prev"):
                    st.session_state.wizard_step = step - 1
                    st.rerun()
            with nav_right:
                if step < 3:
                    if st.button("Next Step →", type="primary", width="stretch", key="wiz_next"):
                        st.session_state.wizard_step = step + 1
                        st.rerun()
                else:
                    if st.button("View Dashboard →", type="primary", width="stretch", key="wiz_done"):
                        st.session_state.view = "dashboard"
                        save_assessment(form, live_result)
                        if st.session_state.api_key.strip():
                            try:
                                st.session_state.ai_plan = generate_ai_recommendations(
                                    st.session_state.api_key,
                                    st.session_state.provider,
                                    form,
                                    live_result,
                                    currency,
                                )
                                st.session_state.ai_error = ""
                            except Exception as exc:
                                st.session_state.ai_error = str(exc)
                                st.session_state.ai_plan = generate_fallback_recommendations(
                                    form, live_result, currency
                                )
                        else:
                            st.session_state.ai_plan = generate_fallback_recommendations(
                                form, live_result, currency
                            )
                        st.rerun()

    with ledger_col:
        latest_res = calculate_carbon_footprint(form, unit, currency)
        render_live_ledger(latest_res)


def render_carbon_ruler(result: dict, simulated: dict) -> None:
    """Render an editorial linear gauge from 0t to 10t showing Paris, Global, and User pins."""
    max_scale = max(10.0, result["total_annual_tons"] * 1.12)
    pct_of = lambda tons: min(97.0, max(3.0, (tons / max_scale) * 100.0))

    paris_pct = pct_of(2.0)
    global_pct = pct_of(4.7)
    user_pct = pct_of(result["total_annual_tons"])
    has_sim = simulated["saved_annual_kg"] > 1
    sim_pct = pct_of(simulated["projected_annual_tons"])

    sim_pin = ""
    if has_sim:
        sim_pin = f"""
        <div class="ciq-ruler-pin" style="left:{sim_pct:.1f}%;">
          <div class="ciq-ruler-lbl-top" style="border-color:var(--ciq-accent);color:var(--ciq-accent);">
            Simulated {simulated['projected_annual_tons']:.2f}t
          </div>
          <div class="ciq-ruler-dot" style="background:var(--ciq-accent);"></div>
        </div>
        """

    st.markdown(
        f"""
        <div class="ciq-card-tight" style="margin-bottom:1rem;">
          <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:0.4rem;">
            <div>
              <div class="ciq-eyebrow" style="margin-bottom:0.1rem;">Position Scale (0 – {max_scale:.0f} tons/yr)</div>
              <div style="font-weight:700;font-size:0.98rem;">Where You Stand vs. Global Benchmarks</div>
            </div>
            <span class="ciq-muted ciq-mono" style="font-size:0.78rem;">
              vs Global Avg: {'+' if result['comparisons']['vs_global_pct'] > 0 else ''}{result['comparisons']['vs_global_pct']:.0f}%
            </span>
          </div>
          <div class="ciq-ruler-track">
            <div class="ciq-ruler-pin" style="left:{paris_pct:.1f}%;">
              <div class="ciq-ruler-dot" style="background:#0F766E;"></div>
              <div class="ciq-ruler-lbl ciq-mono">Paris / India 2.0t</div>
            </div>
            <div class="ciq-ruler-pin" style="left:{global_pct:.1f}%;">
              <div class="ciq-ruler-dot" style="background:#D97706;"></div>
              <div class="ciq-ruler-lbl ciq-mono">Global 4.7t</div>
            </div>
            <div class="ciq-ruler-pin" style="left:{user_pct:.1f}%;">
              <div class="ciq-ruler-lbl-top">You: {result['total_annual_tons']:.2f}t</div>
              <div class="ciq-ruler-dot" style="background:{result['rating']['color']};"></div>
            </div>
            {sim_pin}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_subdriver_strip(result: dict) -> None:
    sub = result["sub_breakdown"]
    total = result["total_annual_kg"] if result["total_annual_kg"] > 0 else 1.0
    drivers = [
        ("Road Commute", sub["commute_annual_kg"], "#0F766E"),
        ("Flights", sub["flights_annual_kg"], "#14B8A6"),
        ("Grid Electricity", sub["grid_annual_kg"], "#0284C7"),
        ("Cooking Fuel", sub["cooking_annual_kg"], "#38BDF8"),
        ("Diet", sub["diet_annual_kg"], "#6D28D9"),
        ("Food Waste", sub["waste_annual_kg"], "#A855F7"),
        ("Shopping", sub["shopping_annual_kg"], "#D97706"),
    ]
    segments_html = "".join(
        f'<div title="{escape(name)}: {round(val):,} kg/yr" style="width:{(val/total)*100:.2f}%;background:{color};"></div>'
        for name, val, color in drivers
        if val > 0
    )
    legend_html = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:0.35rem;font-size:0.75rem;">'
        f'<span style="width:8px;height:8px;border-radius:2px;background:{color};display:inline-block;"></span>'
        f'{escape(name)} <strong class="ciq-mono">{round(val):,} kg</strong></span>'
        for name, val, color in drivers
        if val > 0
    )
    st.markdown(
        f"""
        <div class="ciq-card-tight" style="margin-top:0.85rem;">
          <div class="ciq-eyebrow" style="margin-bottom:0.2rem;">Sub-Driver Anatomy</div>
          <div class="ciq-sub-bar">{segments_html}</div>
          <div style="display:flex;flex-wrap:wrap;gap:0.75rem 1.15rem;margin-top:0.55rem;">
            {legend_html}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_charts(result: dict, simulated: dict, dark_mode: bool) -> None:
    text_color = "#F3F4F1" if dark_mode else "#111827"
    muted_color = "#9CA39E" if dark_mode else "#5C6460"
    grid_color = "rgba(156,163,158,0.16)" if dark_mode else "rgba(17,24,39,0.08)"
    accent = "#10B981" if dark_mode else "#0F766E"

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:baseline;">
                  <div>
                    <div class="ciq-eyebrow">Category Distribution</div>
                    <h3 style="margin:0;font-size:1.1rem;">Emissions Breakdown</h3>
                  </div>
                  <span class="ciq-mono ciq-muted" style="font-size:0.85rem;">{round(result['total_annual_kg']):,} kg/yr</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            labels = [c["name"] for c in result["category_items"]]
            values = [round(c["annual_kg"]) for c in result["category_items"]]
            donut = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.62,
                        marker=dict(colors=[accent, "#0284C7", "#6D28D9"], line=dict(width=0)),
                        textinfo="percent",
                        hovertemplate="<b>%{label}</b><br>%{value:,} kg CO₂e/yr (%{percent})<extra></extra>",
                    )
                ]
            )
            donut.update_layout(
                height=290,
                margin=dict(t=16, b=16, l=12, r=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=text_color, family="Inter, sans-serif"),
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
                annotations=[
                    dict(
                        text=f"<b>{result['total_annual_tons']:.2f}t</b><br><span style='font-size:11px;color:{muted_color}'>per year</span>",
                        x=0.5,
                        y=0.5,
                        font=dict(size=18, color=text_color),
                        showarrow=False,
                    )
                ],
            )
            st.plotly_chart(donut, width="stretch", theme=None, config={"displayModeBar": False})

    with col2:
        with st.container(border=True):
            st.markdown(
                """
                <div style="display:flex;justify-content:space-between;align-items:baseline;">
                  <div>
                    <div class="ciq-eyebrow">Global Context</div>
                    <h3 style="margin:0;font-size:1.1rem;">Benchmark Comparison</h3>
                  </div>
                  <span class="ciq-mono ciq-muted" style="font-size:0.85rem;">Paris target: 2.0 t</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            has_sim = simulated["saved_annual_kg"] > 1
            x_labels = ["Your Baseline"]
            y_vals = [round(result["total_annual_tons"], 2)]
            bar_colors = [accent]
            if has_sim:
                x_labels.append("Simulated")
                y_vals.append(round(simulated["projected_annual_tons"], 2))
                bar_colors.append("#34D399" if dark_mode else "#14B8A6")
            x_labels.extend(["India Avg", "Global Avg", "Paris Target"])
            y_vals.extend([2.0, 4.7, 2.0])
            bar_colors.extend(["#0284C7", "#D97706", "#16A34A"])

            bar = go.Figure(
                data=[
                    go.Bar(
                        x=x_labels,
                        y=y_vals,
                        marker=dict(color=bar_colors, cornerradius=6),
                        text=[f"{v:.2f}t" for v in y_vals],
                        textposition="outside",
                        hovertemplate="<b>%{x}</b><br>%{y:.2f} metric tons CO₂e/yr<extra></extra>",
                    )
                ]
            )
            bar.add_hline(y=2.0, line_dash="dash", line_color=accent, line_width=1.4)
            bar.update_layout(
                height=290,
                margin=dict(t=24, b=16, l=24, r=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=text_color, family="Inter, sans-serif"),
                yaxis=dict(
                    title="tons CO₂e/yr",
                    gridcolor=grid_color,
                    zeroline=False,
                    range=[0, max(y_vals) * 1.22],
                ),
                xaxis=dict(showgrid=False),
            )
            st.plotly_chart(bar, width="stretch", theme=None, config={"displayModeBar": False})


def render_dashboard(result: dict) -> None:
    form = st.session_state.form_data
    currency = st.session_state.currency
    unit = st.session_state.unit_system
    sim_state = st.session_state.simulator
    simulated = calculate_simulated_footprint(result, sim_state)

    if st.session_state.ai_plan is None or st.session_state.ai_plan.get("source") == "smart-fallback":
        st.session_state.ai_plan = generate_fallback_recommendations(form, result, currency)
    ai_plan = st.session_state.ai_plan

    # Top Header + Action Buttons
    hdr_col, b1, b2, b3 = st.columns([4.8, 1.5, 1.6, 2.1], vertical_alignment="center")
    with hdr_col:
        st.markdown(
            """
            <div>
              <div class="ciq-eyebrow">Diagnostic Results</div>
              <h1 style="margin:0;font-size:1.85rem;font-weight:700;">Carbon Footprint Dashboard</h1>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with b1:
        if st.button("← Edit Inputs", width="stretch", key="dash_edit"):
            st.session_state.wizard_step = 1
            st.session_state.view = "wizard"
            st.rerun()
    with b2:
        if st.button("Reset All", width="stretch", key="dash_reset"):
            reset_all()
            st.rerun()
    with b3:
        pdf_bytes = build_action_plan_pdf(form, result, simulated, ai_plan, unit)
        st.download_button(
            "Download PDF Plan",
            data=pdf_bytes,
            file_name="CarbonIQ_Action_Plan.pdf",
            mime="application/pdf",
            width="stretch",
            key="dl_pdf_btn",
        )

    st.write("")

    # 4-Column KPI Strip
    has_sim = simulated["saved_annual_kg"] > 1
    active_tons = simulated["projected_annual_tons"] if has_sim else result["total_annual_tons"]
    active_trees = simulated["projected_trees"] if has_sim else result["trees_needed"]
    active_rating = simulated["projected_rating"] if has_sim else result["rating"]
    paris_delta = active_tons - 2.0
    top_share = next(
        (c["percentage"] for c in result["category_items"] if c["key"] == result["top_category"]), 0.0
    )

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        lbl = "Projected Annual CO₂e" if has_sim else "Total Annual CO₂e"
        delta_str = (
            f"{abs(paris_delta):.2f}t under Paris 2.0t"
            if paris_delta <= 0
            else f"+{paris_delta:.2f}t vs Paris 2.0t"
        )
        st.markdown(
            f"""
            <div class="ciq-card-tight">
              <div class="ciq-eyebrow">{lbl}</div>
              <div class="ciq-mono" style="font-size:1.75rem;font-weight:700;">{active_tons:.2f} <span style="font-size:0.85rem;font-weight:500;">t/yr</span></div>
              <div class="ciq-muted" style="font-size:0.78rem;margin-top:0.25rem;">{round(result['total_monthly_kg']):,} kg/mo &middot; {delta_str}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        trees_note = (
            f"{result['trees_needed'] - active_trees:,} fewer trees w/ plan"
            if has_sim and result["trees_needed"] > active_trees
            else "At ~21.8 kg CO₂e / tree / yr"
        )
        st.markdown(
            f"""
            <div class="ciq-card-tight">
              <div class="ciq-eyebrow">Trees to Offset</div>
              <div class="ciq-mono" style="font-size:1.75rem;font-weight:700;">{active_trees:,} <span style="font-size:0.85rem;font-weight:500;">trees</span></div>
              <div class="ciq-muted" style="font-size:0.78rem;margin-top:0.25rem;">{trees_note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="ciq-card-tight">
              <div class="ciq-eyebrow">Sustainability Grade</div>
              <div style="display:flex;align-items:center;gap:0.65rem;margin-top:0.15rem;">
                <span class="ciq-grade-pill" style="background:{active_rating['color']};">{escape(active_rating['grade'])}</span>
                <div>
                  <div style="font-weight:700;font-size:0.95rem;">{escape(active_rating['label'])}</div>
                  <div class="ciq-muted" style="font-size:0.75rem;">Scale A+ (&le;1.5t) to F (&gt;9t)</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
            <div class="ciq-card-tight">
              <div class="ciq-eyebrow">Primary Driver</div>
              <div style="font-size:1.15rem;font-weight:700;margin-top:0.25rem;">{escape(result['top_category_label'])}</div>
              <div class="ciq-muted ciq-mono" style="font-size:0.78rem;margin-top:0.45rem;">{top_share:.1f}% ({round(result['breakdown'][result['top_category']]):,} kg/yr)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    render_carbon_ruler(result, simulated)
    render_charts(result, simulated, st.session_state.dark_mode)
    render_subdriver_strip(result)
    st.write("")

    # Interactive "What-If" Simulator
    with st.container(border=True):
        sim_hdr, sim_reset_col = st.columns([8, 2], vertical_alignment="center")
        with sim_hdr:
            st.markdown(
                """
                <div class="ciq-eyebrow">Sensitivity Analysis</div>
                <h3 style="margin:0;font-size:1.2rem;">Interactive &ldquo;What-If&rdquo; Impact Simulator</h3>
                """,
                unsafe_allow_html=True,
            )
        with sim_reset_col:
            if st.button("Reset Sliders", width="stretch", key="sim_reset_btn"):
                st.session_state.simulator = dict(DEFAULT_SIMULATOR_STATE)
                st.rerun()

        sliders_col, summary_col = st.columns([6.8, 3.2], gap="large")
        with sliders_col:
            s1, s2 = st.columns(2)
            with s1:
                is_walk = form["commute_mode"] == "walk_cycle"
                sim_state["car_reduction_pct"] = st.slider(
                    "Reduce motorized commute (%)",
                    0,
                    80,
                    int(sim_state["car_reduction_pct"]),
                    step=5,
                    disabled=is_walk,
                    help="Carpool, transit, or WFH days",
                )
                is_vegan = form["diet_type"] == "vegan"
                sim_state["plant_based_meals_per_week"] = st.slider(
                    "Shift meals/week to plant-based",
                    0,
                    14,
                    int(sim_state["plant_based_meals_per_week"]),
                    step=1,
                    disabled=is_vegan,
                    help="Out of 14 main lunches & dinners",
                )
            with s2:
                sim_state["electricity_reduction_pct"] = st.slider(
                    "Cut AC & grid electricity (%)",
                    0,
                    60,
                    int(sim_state["electricity_reduction_pct"]),
                    step=5,
                    help="24°C AC setpoint, LEDs & standby cutoff",
                )
                sim_state["shopping_flight_reduction_pct"] = st.slider(
                    "Cut impulse shopping & short flights (%)",
                    0,
                    100,
                    int(sim_state["shopping_flight_reduction_pct"]),
                    step=10,
                )

        simulated = calculate_simulated_footprint(result, sim_state)
        with summary_col:
            st.markdown(
                f"""
                <div class="ciq-ledger">
                  <div class="ciq-eyebrow">Simulated Annual Savings</div>
                  <div class="ciq-mono" style="font-size:1.95rem;font-weight:700;">-{round(simulated['saved_annual_kg']):,} <span style="font-size:0.85rem;">kg/yr</span></div>
                  <div class="ciq-muted" style="font-size:0.82rem;margin-top:0.2rem;">
                    <strong class="ciq-mono">{simulated['saved_pct']:.1f}%</strong> ({simulated['saved_annual_tons']:.2f} t) reduction
                  </div>
                  <div class="ciq-divider"></div>
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                      <div class="ciq-muted" style="font-size:0.75rem;">Projected Footprint</div>
                      <div class="ciq-mono" style="font-size:1.15rem;font-weight:700;">{simulated['projected_annual_tons']:.2f} t/yr</div>
                    </div>
                    <span class="ciq-grade-pill" style="background:{simulated['projected_rating']['color']};height:2rem;font-size:1rem;">
                      {escape(simulated['projected_rating']['grade'])}
                    </span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")

    # AI Personalized Coaching Plan
    with st.container(border=True):
        source_label = (
            "Live Gemini AI Coach"
            if ai_plan["source"] == "gemini"
            else ("Live OpenAI Coach" if ai_plan["source"] == "openai" else "Built-in Smart Fallback Engine")
        )
        st.markdown(
            f"""
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.65rem;">
              <div>
                <div class="ciq-eyebrow">Actionable Roadmap &middot; {escape(source_label)}</div>
                <h3 style="margin:0;font-size:1.2rem;">Personalized Reduction Plan (Target: {escape(result['top_category_label'])})</h3>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        key_col, prov_col, gen_col = st.columns([5.2, 2.4, 2.4], vertical_alignment="bottom")
        with key_col:
            st.session_state.api_key = st.text_input(
                "Optional OpenAI or Gemini API Key (works immediately without a key)",
                value=st.session_state.api_key,
                type="password",
                placeholder="Paste AIza... (Gemini) or sk-... (OpenAI)",
            )
        with prov_col:
            st.session_state.provider = st.selectbox(
                "Provider",
                options=["auto", "gemini", "openai"],
                index=["auto", "gemini", "openai"].index(st.session_state.provider),
                format_func=lambda p: {"auto": "Auto Detect", "gemini": "Gemini", "openai": "OpenAI"}[p],
            )
        with gen_col:
            btn_lbl = "Generate AI Plan" if st.session_state.api_key.strip() else "Refresh Smart Plan"
            if st.button(btn_lbl, type="primary", width="stretch", key="gen_ai_btn"):
                st.session_state.ai_error = ""
                try:
                    st.session_state.ai_plan = generate_ai_recommendations(
                        st.session_state.api_key,
                        st.session_state.provider,
                        form,
                        result,
                        currency,
                    )
                except Exception as exc:
                    st.session_state.ai_error = str(exc)
                    st.session_state.ai_plan = generate_fallback_recommendations(form, result, currency)
                st.rerun()

        if st.session_state.ai_error:
            st.warning(
                f"{st.session_state.ai_error} — Showing personalized recommendations from the Built-in Smart Fallback Engine."
            )

        ai_plan = st.session_state.ai_plan
        st.info(ai_plan.get("summary", ""))

        rec_cols = st.columns(3, gap="medium")
        for idx, rec in enumerate(ai_plan.get("recommendations", [])):
            with rec_cols[idx]:
                st.markdown(
                    f"""
                    <div class="ciq-card" style="height:100%;display:flex;flex-direction:column;justify-content:space-between;">
                      <div>
                        <div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;margin-bottom:0.65rem;">
                          <span class="ciq-badge">{escape(rec['tier'])}</span>
                          <span class="ciq-muted" style="font-size:0.72rem;">{escape(rec['cost_badge'])}</span>
                        </div>
                        <div style="font-weight:700;font-size:1rem;line-height:1.35;margin-bottom:0.45rem;">
                          {escape(rec['title'])}
                        </div>
                        <p class="ciq-muted" style="font-size:0.84rem;line-height:1.45;margin:0 0 0.75rem;">
                          {escape(rec['description'])}
                        </p>
                        <div style="background:var(--ciq-surface-alt);border-radius:6px;padding:0.55rem 0.7rem;font-size:0.8rem;">
                          <strong>Next step:</strong> {escape(rec['action_step'])}
                        </div>
                      </div>
                      <div class="ciq-divider" style="margin:0.85rem 0 0.65rem;"></div>
                      <div style="display:flex;justify-content:space-between;align-items:baseline;">
                        <div>
                          <div class="ciq-muted" style="font-size:0.68rem;text-transform:uppercase;">CO₂e Saved/yr</div>
                          <div class="ciq-mono" style="font-weight:700;color:var(--ciq-accent);font-size:0.95rem;">
                            -{round(float(rec['annual_co2_saved_kg'])):,} kg
                          </div>
                        </div>
                        <div style="text-align:right;">
                          <div class="ciq-muted" style="font-size:0.68rem;text-transform:uppercase;">Est. Money Saved</div>
                          <div class="ciq-mono" style="font-weight:700;font-size:0.95rem;">
                            {escape(str(rec['annual_financial_saved']))}/yr
                          </div>
                        </div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.write("")
        txt_report = build_action_plan_text(result, simulated, ai_plan)
        st.download_button(
            "Download Plain-Text Summary (.txt)",
            data=txt_report,
            file_name="CarbonIQ_Action_Plan.txt",
            mime="text/plain",
            key="dl_txt_btn",
        )

    st.write("")
    render_history_section(form, result, st.session_state.dark_mode)

    st.write("")
    with st.expander("Methodology, Equations & Emission Sources (IPCC / DEFRA / CEA)"):
        st.markdown(
            """
- **Transportation:** `(Weekly km × 52 × Mode Factor) + (Short-Haul Flights × 250 kg) + (Long-Haul Flights × 1,100 kg)`
- **Home & Utilities:** `(Monthly kWh × 12 × Grid Intensity × Solar Multiplier) + (Cooking Fuel × 12)`
  - Grid intensity: `0.71 kg/kWh` (India CEA weighted avg when `INR`) or `0.42 kg/kWh` (`USD`).
  - Bill-to-kWh tariffs: `₹7.50 / kWh` (`INR`) and `$0.16 / kWh` (`USD`).
- **Lifestyle & Diet:** `Diet Annual Baseline (780–2,550 kg) + Food Waste (65–450 kg) + Shopping (240–1,440 kg)`
- **Offset & Benchmarks:** `1 mature tree ≈ 21.77 kg CO₂e/yr` | India Avg `2.0 t/yr` | Global Avg `4.7 t/yr` | Paris 2050 Target `2.0 t/yr`.
            """
        )


def render_history_section(form: dict, result: dict, dark_mode: bool) -> None:
    """Display SQLite-backed assessment history and trend chart (Phoenix-00777 backend)."""
    with st.container(border=True):
        h_col, save_col, clr_col = st.columns([5.8, 2.2, 2.0], vertical_alignment="center")
        with h_col:
            st.markdown(
                """
                <div class="ciq-eyebrow">SQLite Backend Persistence</div>
                <h3 style="margin:0;font-size:1.2rem;">Saved Assessment History &amp; Trend</h3>
                """,
                unsafe_allow_html=True,
            )
        with save_col:
            if st.button("Save Snapshot", type="primary", width="stretch", key="save_hist_btn"):
                save_assessment(form, result)
                st.rerun()
        with clr_col:
            if st.button("Clear History", width="stretch", key="clear_hist_btn"):
                clear_history()
                st.rerun()

        history_df = load_history()
        if history_df.empty:
            st.caption("No saved assessments yet. Click **Save Snapshot** to record your current footprint.")
            return

        display_df = history_df.rename(
            columns={
                "id": "Run #",
                "created_at": "Timestamp (UTC)",
                "total_t": "Annual CO₂e (t)",
                "rating": "Grade",
            }
        )

        if len(history_df) >= 2:
            t_col, c_col = st.columns([5, 5], gap="large")
            with t_col:
                st.dataframe(display_df, width="stretch", hide_index=True, height=220)
            with c_col:
                ordered = history_df.sort_values("id")
                text_color = "#F3F4F1" if dark_mode else "#111827"
                grid_color = "rgba(156,163,158,0.16)" if dark_mode else "rgba(17,24,39,0.08)"
                accent = "#10B981" if dark_mode else "#0F766E"
                trend = go.Figure(
                    data=[
                        go.Scatter(
                            x=[f"Run #{i}" for i in ordered["id"]],
                            y=ordered["total_t"],
                            mode="lines+markers+text",
                            text=[f"{v:.2f}t" for v in ordered["total_t"]],
                            textposition="top center",
                            line=dict(color=accent, width=2.5),
                            marker=dict(size=8, color=accent),
                        )
                    ]
                )
                trend.update_layout(
                    height=220,
                    margin=dict(t=24, b=16, l=24, r=12),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=text_color, family="Inter, sans-serif"),
                    yaxis=dict(title="t CO₂e/yr", gridcolor=grid_color, zeroline=False),
                    xaxis=dict(showgrid=False),
                )
                st.plotly_chart(trend, width="stretch", theme=None, config={"displayModeBar": False})
        else:
            st.dataframe(display_df, width="stretch", hide_index=True, height=140)


def render_footer() -> None:
    st.markdown(
        """
        <div class="ciq-footer">
          <span><strong>CarbonIQ</strong> &middot; Group 2 (Division A) &middot; Programming for Engineers</span>
          <span>Standardized IPCC / DEFRA / CEA lifecycle emission factors</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    init_db()
    init_state()
    st.markdown(get_theme_css(st.session_state.dark_mode), unsafe_allow_html=True)
    render_topbar()

    live_result = calculate_carbon_footprint(
        st.session_state.form_data,
        unit_system=st.session_state.unit_system,
        currency=st.session_state.currency,
    )

    if st.session_state.view == "wizard":
        render_wizard(live_result)
    else:
        render_dashboard(live_result)

    render_footer()


if __name__ == "__main__":
    main()
