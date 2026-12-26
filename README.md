# CarbonIQ — Personal Carbon Footprint Predictor & AI Coach (Python)

A clean, modular **Python + Streamlit + Plotly** web application for estimating personal annual carbon emissions, running real-time "What-If" sensitivity simulations, and generating actionable reduction roadmaps.

## Features
- **3-Step Interactive Diagnostic:** Transportation, Home & Utilities, and Lifestyle & Diet with a real-time **Live Footprint Ledger**.
- **Global Controls:** Instant `km / mi` unit conversion, `INR (₹) / USD ($)` tariff switching, and Light / Dark UI theme toggle.
- **Emission Engine & Benchmarks:** IPCC/DEFRA/CEA emission factors, `A+`–`F` sustainability grading, offset tree calculation, and comparisons against India Avg (`2.0 t`), Global Avg (`4.7 t`), and Paris Target (`2.0 t`).
- **Interactive "What-If" Simulator:** 4 live sliders dynamically updating CO₂e savings, percentage drop, and projected grade.
- **Hybrid AI Coach:** Works immediately via a built-in Smart Fallback Engine, with optional **Google Gemini** or **OpenAI** API key support.
- **Action Plan Export:** Downloadable printable HTML/PDF report and plain-text summary.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud or Render Web Service)
- **Streamlit Community Cloud:** Connect this repo, branch `main`, main file `app.py`.
- **Render Web Service:**
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
