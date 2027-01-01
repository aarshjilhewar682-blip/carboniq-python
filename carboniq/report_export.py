"""PDF, printable HTML, and plain-text Action Plan generators."""

from datetime import datetime
from html import escape
from typing import Any, Dict

from fpdf import FPDF

from .emission_factors import COMMUTE_MODES, COOKING_FUELS, DIET_TYPES, RENEWABLE_OPTIONS


def _pdf_safe(text: Any) -> str:
    """Sanitize Unicode symbols for core PDF Helvetica font compatibility."""
    s = str(text or "")
    replacements = {
        "₹": "INR ",
        "₂": "2",
        "—": "--",
        "–": "-",
        "•": "-",
        "·": "|",
        "→": "->",
        "←": "<-",
        "≤": "<=",
        "≥": ">=",
        "“": '"',
        "”": '"',
        "’": "'",
    }
    for src, dst in replacements.items():
        s = s.replace(src, dst)
    return s.encode("latin-1", errors="replace").decode("latin-1")


def build_action_plan_pdf(
    form_data: Dict[str, Any],
    result: Dict[str, Any],
    simulated: Dict[str, Any],
    ai_plan: Dict[str, Any],
    unit_system: str,
) -> bytes:
    date_str = datetime.now().strftime("%B %d, %Y")
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(14, 14, 14)
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    # Header bar
    pdf.set_fill_color(15, 118, 110)
    pdf.rect(0, 0, 210, 26, style="F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 17)
    pdf.set_xy(14, 6)
    pdf.cell(125, 8, "CarbonIQ - Personal Carbon Action Plan")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(14, 15)
    unit_lbl = "Imperial (mi)" if unit_system == "imperial" else "Metric (km)"
    pdf.cell(125, 5, _pdf_safe(f"Generated {date_str} | Units: {unit_lbl}"))

    pdf.set_xy(145, 6)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(51, 5, "SUSTAINABILITY GRADE", align="R")
    pdf.set_xy(145, 12)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(51, 8, _pdf_safe(f"{result['rating']['grade']} ({result['rating']['label']})"), align="R")

    pdf.set_y(32)
    pdf.set_text_color(17, 24, 39)

    # KPI Summary Row
    kpis = [
        ("ANNUAL CO2e", f"{result['total_annual_tons']:.2f} t/yr", f"{round(result['total_annual_kg']):,} kg/yr"),
        ("MONTHLY AVG", f"{round(result['total_monthly_kg']):,} kg", "vs 2.0 t/yr Paris"),
        ("TREES OFFSET", f"{result['trees_needed']:,} trees", "mature trees/yr"),
        ("TOP DRIVER", _pdf_safe(result["top_category_label"]), f"{round(result['breakdown'][result['top_category']]):,} kg/yr"),
    ]
    start_x = 14
    card_w = 43.5
    for idx, (lbl, val, sub) in enumerate(kpis):
        x = start_x + idx * (card_w + 2.5)
        pdf.set_draw_color(209, 213, 219)
        pdf.set_fill_color(249, 250, 251)
        pdf.rect(x, 32, card_w, 22, style="DF")
        pdf.set_xy(x + 2.5, 34)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(107, 114, 128)
        pdf.cell(card_w - 5, 4, lbl)
        pdf.set_xy(x + 2.5, 39)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(card_w - 5, 6, val)
        pdf.set_xy(x + 2.5, 46)
        pdf.set_font("Helvetica", "", 7.5)
        pdf.set_text_color(75, 85, 99)
        pdf.cell(card_w - 5, 4, sub)

    pdf.set_y(60)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(0, 7, "Category Breakdown & Profile", ln=True)

    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(31, 41, 55)
    for item in result["category_items"]:
        pdf.cell(75, 6, _pdf_safe(f"- {item['name']}"))
        pdf.cell(45, 6, _pdf_safe(f"{round(item['annual_kg']):,} kg/yr"), align="R")
        pdf.cell(25, 6, _pdf_safe(f"{item['percentage']:.1f}%"), align="R", ln=True)

    commute_lbl = COMMUTE_MODES.get(form_data.get("commute_mode"), COMMUTE_MODES["petrol_car"])["label"]
    solar_lbl = RENEWABLE_OPTIONS.get(form_data.get("renewable_energy"), RENEWABLE_OPTIONS["none"])["label"]
    cook_lbl = COOKING_FUELS.get(form_data.get("cooking_fuel"), COOKING_FUELS["lpg"])["label"]
    diet_lbl = DIET_TYPES.get(form_data.get("diet_type"), DIET_TYPES["average_omnivore"])["label"]
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(75, 85, 99)
    pdf.set_x(14)
    pdf.multi_cell(
        182,
        5,
        _pdf_safe(
            f"Profile: {commute_lbl} ({round(result['weekly_km']):,} km/wk) | "
            f"Flights: {form_data.get('short_haul_flights')} short, {form_data.get('long_haul_flights')} long | "
            f"Power: ~{round(result['estimated_monthly_kwh']):,} kWh/mo ({solar_lbl}) | "
            f"Cooking: {cook_lbl} | Diet: {diet_lbl}"
        ),
    )

    if simulated["saved_annual_kg"] > 1:
        pdf.ln(3)
        pdf.set_fill_color(236, 253, 245)
        pdf.set_draw_color(15, 118, 110)
        y_box = pdf.get_y()
        pdf.rect(14, y_box, 182, 14, style="DF")
        pdf.set_xy(17, y_box + 2.5)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(15, 118, 110)
        pdf.cell(0, 4, "What-If Simulation Target", ln=True)
        pdf.set_x(17)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(
            0,
            5,
            _pdf_safe(
                f"Projected savings: -{round(simulated['saved_annual_kg']):,} kg/yr ({simulated['saved_pct']:.1f}%) "
                f"-> New footprint: {simulated['projected_annual_tons']:.2f} t/yr (Grade {simulated['projected_rating']['grade']})"
            ),
        )
        pdf.set_y(y_box + 17)

    pdf.set_x(14)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 118, 110)
    pdf.cell(182, 7, "Personalized Reduction Roadmap", ln=True)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(182, 5, _pdf_safe(ai_plan.get("summary", "")))
    pdf.ln(2)

    for rec in ai_plan.get("recommendations", []):
        pdf.set_x(14)
        pdf.set_draw_color(209, 213, 219)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(17, 24, 39)
        pdf.cell(122, 6, _pdf_safe(f"[{rec['tier']}] {rec['title']}"))
        pdf.set_text_color(15, 118, 110)
        pdf.cell(
            60,
            6,
            _pdf_safe(f"-{round(float(rec['annual_co2_saved_kg'])):,} kg/yr | {rec['annual_financial_saved']}/yr"),
            align="R",
            ln=True,
        )
        pdf.set_x(14)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(75, 85, 99)
        pdf.multi_cell(182, 4.5, _pdf_safe(rec["description"]))
        pdf.set_x(14)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(31, 41, 55)
        pdf.multi_cell(182, 4.5, _pdf_safe(f"Next Step: {rec['action_step']}"))
        pdf.ln(2.5)

    return bytes(pdf.output())


def build_action_plan_html(
    form_data: Dict[str, Any],
    result: Dict[str, Any],
    simulated: Dict[str, Any],
    ai_plan: Dict[str, Any],
    unit_system: str,
) -> str:
    date_str = datetime.now().strftime("%B %d, %Y")
    top_share = next(
        (c["percentage"] for c in result["category_items"] if c["key"] == result["top_category"]),
        0.0,
    )
    cat_rows = "".join(
        f"""
        <tr>
          <td>{escape(c['name'])}</td>
          <td class="mono">{round(c['annual_kg']):,} kg</td>
          <td class="mono">{c['percentage']:.1f}%</td>
        </tr>
        """
        for c in result["category_items"]
    )
    sim_html = ""
    if simulated["saved_annual_kg"] > 1:
        sim_html = f"""
        <div class="box highlight">
          <h3>What-If Simulation Target</h3>
          <p>
            Applying your simulated adjustments cuts <strong>{round(simulated['saved_annual_kg']):,} kg CO₂e/year</strong>
            ({simulated['saved_pct']:.1f}%), lowering your annual footprint to
            <strong>{simulated['projected_annual_tons']:.2f} t/yr</strong> (Projected Grade: <strong>{escape(simulated['projected_rating']['grade'])}</strong>).
          </p>
        </div>
        """

    rec_cards = "".join(
        f"""
        <div class="rec">
          <div class="rec-head">
            <span><strong>[{escape(r['tier'])}]</strong> {escape(r['title'])}</span>
            <span class="mono green">-{round(float(r['annual_co2_saved_kg'])):,} kg/yr • {escape(str(r['annual_financial_saved']))}/yr saved</span>
          </div>
          <p>{escape(r['description'])}</p>
          <p class="step"><strong>Next Step:</strong> {escape(r['action_step'])}</p>
        </div>
        """
        for r in ai_plan.get("recommendations", [])
    )

    commute_lbl = COMMUTE_MODES.get(form_data.get("commute_mode"), COMMUTE_MODES["petrol_car"])["label"]
    solar_lbl = RENEWABLE_OPTIONS.get(form_data.get("renewable_energy"), RENEWABLE_OPTIONS["none"])["label"]
    cook_lbl = COOKING_FUELS.get(form_data.get("cooking_fuel"), COOKING_FUELS["lpg"])["label"]
    diet_lbl = DIET_TYPES.get(form_data.get("diet_type"), DIET_TYPES["average_omnivore"])["label"]

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>CarbonIQ Action Plan – {escape(date_str)}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #111827; max-width: 820px; margin: 32px auto; padding: 0 20px; line-height: 1.5; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
    .header {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #0F766E; padding-bottom: 14px; margin-bottom: 22px; }}
    h1 {{ margin: 0; font-size: 22px; }}
    .sub {{ color: #4B5563; font-size: 12px; margin-top: 4px; }}
    .grade-box {{ text-align: right; }}
    .grade-lbl {{ font-size: 11px; text-transform: uppercase; color: #0F766E; font-weight: 700; }}
    .grade-val {{ font-size: 22px; font-weight: 800; }}
    .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 20px; }}
    .kpi, .box {{ border: 1px solid #D1D5DB; border-radius: 8px; padding: 12px; }}
    .kpi-label {{ font-size: 10px; text-transform: uppercase; color: #6B7280; font-weight: 600; }}
    .kpi-val {{ font-size: 18px; font-weight: 700; margin-top: 4px; }}
    .kpi-sub {{ font-size: 11px; color: #4B5563; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 20px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    td {{ padding: 6px 0; border-top: 1px solid #E5E7EB; }}
    .highlight {{ background: #ECFDF5; border-color: #0F766E; margin-bottom: 20px; }}
    .rec {{ border: 1px solid #D1D5DB; border-radius: 8px; padding: 12px; margin-bottom: 10px; font-size: 13px; }}
    .rec-head {{ display: flex; justify-content: space-between; gap: 12px; margin-bottom: 6px; }}
    .green {{ color: #0F766E; font-weight: 700; }}
    .step {{ margin: 6px 0 0; color: #1F2937; }}
    .print-btn {{ margin-bottom: 18px; padding: 8px 14px; background: #0F766E; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; }}
    @media print {{ .print-btn {{ display: none; }} body {{ margin: 0; }} }}
  </style>
</head>
<body>
  <button class="print-btn" onclick="window.print()">Print / Save as PDF</button>
  <div class="header">
    <div>
      <h1>CarbonIQ — Personal Carbon Action Plan</h1>
      <div class="sub">Generated on {escape(date_str)} • Units: {escape('Imperial' if unit_system == 'imperial' else 'Metric')}</div>
    </div>
    <div class="grade-box">
      <div class="grade-lbl">Sustainability Grade</div>
      <div class="grade-val mono">{escape(result['rating']['grade'])} ({escape(result['rating']['label'])})</div>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi">
      <div class="kpi-label">Annual Footprint</div>
      <div class="kpi-val mono">{result['total_annual_tons']:.2f} t</div>
      <div class="kpi-sub">{round(result['total_annual_kg']):,} kg CO₂e/yr</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Monthly Average</div>
      <div class="kpi-val mono">{round(result['total_monthly_kg']):,} kg</div>
      <div class="kpi-sub">vs 2.0 t/yr Paris target</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Trees to Offset</div>
      <div class="kpi-val mono">{result['trees_needed']:,}</div>
      <div class="kpi-sub">mature trees/yr</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Primary Driver</div>
      <div class="kpi-val">{escape(result['top_category_label'])}</div>
      <div class="kpi-sub">{top_share:.1f}% share</div>
    </div>
  </div>

  <div class="grid-2">
    <div class="box">
      <h3 style="margin-top:0;font-size:14px;">Category Breakdown</h3>
      <table>{cat_rows}</table>
    </div>
    <div class="box" style="font-size:12px;">
      <h3 style="margin-top:0;font-size:14px;">Lifestyle Profile</h3>
      <div><strong>Commute:</strong> {escape(commute_lbl)} ({round(result['weekly_km']):,} km/wk)</div>
      <div><strong>Flights:</strong> {form_data.get('short_haul_flights')} short-haul, {form_data.get('long_haul_flights')} long-haul/yr</div>
      <div><strong>Electricity:</strong> ~{round(result['estimated_monthly_kwh']):,} kWh/mo • {escape(solar_lbl)}</div>
      <div><strong>Cooking &amp; Diet:</strong> {escape(cook_lbl)} • {escape(diet_lbl)}</div>
    </div>
  </div>

  {sim_html}

  <h2 style="font-size:16px;margin-bottom:8px;">Personalized Coaching Roadmap</h2>
  <p style="font-size:13px;color:#374151;margin-top:0;">{escape(ai_plan.get('summary', ''))}</p>
  {rec_cards}
</body>
</html>"""


def build_action_plan_text(
    result: Dict[str, Any],
    simulated: Dict[str, Any],
    ai_plan: Dict[str, Any],
) -> str:
    lines = [
        "CARBONIQ — PERSONAL CARBON ACTION PLAN",
        "=" * 42,
        f"Annual Footprint : {result['total_annual_tons']:.2f} metric tons CO2e ({round(result['total_annual_kg']):,} kg/yr)",
        f"Monthly Average  : {round(result['total_monthly_kg']):,} kg CO2e/mo",
        f"Sustainability   : {result['rating']['grade']} ({result['rating']['label']})",
        f"Trees to Offset  : {result['trees_needed']} trees/yr",
        f"Top Driver       : {result['top_category_label']}",
        "",
        "CATEGORY BREAKDOWN",
        "-" * 42,
    ]
    for item in result["category_items"]:
        lines.append(f"- {item['name']}: {round(item['annual_kg']):,} kg/yr ({item['percentage']:.1f}%)")

    if simulated["saved_annual_kg"] > 1:
        lines.extend([
            "",
            "WHAT-IF SIMULATION",
            "-" * 42,
            f"Projected Savings : -{round(simulated['saved_annual_kg']):,} kg/yr ({simulated['saved_pct']:.1f}%)",
            f"Projected Total   : {simulated['projected_annual_tons']:.2f} t/yr (Grade {simulated['projected_rating']['grade']})",
        ])

    lines.extend([
        "",
        "PERSONALIZED RECOMMENDATIONS",
        "-" * 42,
        ai_plan.get("summary", ""),
        "",
    ])
    for rec in ai_plan.get("recommendations", []):
        lines.extend([
            f"[{rec['tier']}] {rec['title']}",
            f"  Impact : -{round(float(rec['annual_co2_saved_kg'])):,} kg CO2e/yr | Saved: {rec['annual_financial_saved']}/yr",
            f"  Detail : {rec['description']}",
            f"  Action : {rec['action_step']}",
            "",
        ])
    return "\n".join(lines)
