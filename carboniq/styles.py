"""Minimalist, Swiss/engineering-style CSS overrides for Streamlit (no neon/AI-slop)."""


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        palette = {
            "bg": "#111312",
            "surface": "#181B19",
            "surface_alt": "#1E2220",
            "border": "#2D3330",
            "text": "#F3F4F1",
            "muted": "#A3ACA7",
            "accent": "#10B981",
            "accent_hover": "#059669",
            "accent_text": "#0B110E",
            "accent_soft": "#12261F",
            "input_bg": "#141715",
            "track": "#252A27",
        }
    else:
        palette = {
            "bg": "#F7F7F4",
            "surface": "#FFFFFF",
            "surface_alt": "#F0F0EC",
            "border": "#E2E2DC",
            "text": "#111827",
            "muted": "#5C6460",
            "accent": "#0F766E",
            "accent_hover": "#115E59",
            "accent_text": "#FFFFFF",
            "accent_soft": "#E6F4F1",
            "input_bg": "#FFFFFF",
            "track": "#E5E5DF",
        }

    raw_css = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
:root, .stApp, [data-testid="stAppViewContainer"] {{
  --ciq-bg: {palette['bg']};
  --ciq-surface: {palette['surface']};
  --ciq-surface-alt: {palette['surface_alt']};
  --ciq-border: {palette['border']};
  --ciq-text: {palette['text']};
  --ciq-muted: {palette['muted']};
  --ciq-accent: {palette['accent']};
  --ciq-accent-hover: {palette['accent_hover']};
  --ciq-accent-text: {palette['accent_text']};
  --ciq-accent-soft: {palette['accent_soft']};
  --ciq-input-bg: {palette['input_bg']};
  --ciq-track: {palette['track']};
  --text-color: {palette['text']};
  --background-color: {palette['bg']};
  --secondary-background-color: {palette['surface']};
  --primary-color: {palette['accent']};
  color-scheme: {'dark' if dark_mode else 'light'};
}}
html, body, [data-testid="stAppViewContainer"], .stApp {{
  background-color: var(--ciq-bg) !important;
  color: var(--ciq-text) !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}
#MainMenu,
footer,
[data-testid="stToolbar"],
header[data-testid="stHeader"],
header.stAppHeader {{
  display: none !important;
  visibility: hidden !important;
  height: 0 !important;
  min-height: 0 !important;
  pointer-events: none !important;
}}
.block-container,
[data-testid="stMainBlockContainer"] {{
  max-width: 1180px !important;
  padding-top: 1.25rem !important;
  padding-bottom: 2.5rem !important;
}}
h1, h2, h3, h4 {{
  color: var(--ciq-text) !important;
  letter-spacing: -0.025em !important;
}}
p, span, label, div {{
  color: inherit;
}}
.ciq-mono {{
  font-family: 'JetBrains Mono', monospace !important;
  font-variant-numeric: tabular-nums !important;
}}
.ciq-eyebrow {{
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ciq-accent);
  margin-bottom: 0.35rem;
}}
.ciq-muted {{
  color: var(--ciq-muted) !important;
}}
.ciq-card {{
  background-color: var(--ciq-surface);
  border: 1px solid var(--ciq-border);
  border-radius: 10px;
  padding: 1.25rem 1.35rem;
}}
.ciq-card-tight {{
  background-color: var(--ciq-surface);
  border: 1px solid var(--ciq-border);
  border-radius: 10px;
  padding: 1rem 1.1rem;
}}
.ciq-ledger {{
  background-color: var(--ciq-surface);
  border: 1px solid var(--ciq-border);
  border-top: 3px solid var(--ciq-accent);
  border-radius: 10px;
  padding: 1.25rem 1.35rem;
}}
.ciq-topbar {{
  border-bottom: 1px solid var(--ciq-border);
  padding-bottom: 0.85rem;
  margin-bottom: 1.35rem;
}}
.ciq-divider {{
  border-top: 1px solid var(--ciq-border);
  margin: 1rem 0;
}}
.ciq-badge {{
  display: inline-block;
  padding: 0.18rem 0.55rem;
  border-radius: 6px;
  font-size: 0.72rem;
  font-weight: 600;
  background-color: var(--ciq-accent-soft);
  color: var(--ciq-accent);
  border: 1px solid var(--ciq-border);
}}
.ciq-grade-pill {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 2.6rem;
  height: 2.3rem;
  padding: 0 0.6rem;
  border-radius: 8px;
  font-family: 'JetBrains Mono', monospace;
  font-weight: 700;
  font-size: 1.25rem;
  color: #FFFFFF;
}}
.ciq-bar-track {{
  width: 100%;
  height: 6px;
  background-color: var(--ciq-track);
  border-radius: 999px;
  overflow: hidden;
  margin: 0.45rem 0 0.85rem;
}}
.ciq-bar-fill {{
  height: 100%;
  background-color: var(--ciq-accent);
  border-radius: 999px;
}}
.ciq-ruler-track {{
  position: relative;
  height: 12px;
  border-radius: 999px;
  background: linear-gradient(90deg, #0F766E 0%, #16A34A 20%, #D97706 47%, #DC2626 100%);
  margin: 1.75rem 0 2.15rem;
}}
.ciq-ruler-pin {{
  position: absolute;
  top: -6px;
  transform: translateX(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
}}
.ciq-ruler-dot {{
  width: 14px;
  height: 24px;
  border-radius: 4px;
  border: 2px solid var(--ciq-surface);
  box-shadow: 0 1px 4px rgba(0,0,0,0.28);
}}
.ciq-ruler-lbl {{
  font-size: 0.7rem;
  font-weight: 600;
  white-space: nowrap;
  margin-top: 4px;
  color: var(--ciq-text);
}}
.ciq-ruler-lbl-top {{
  position: absolute;
  bottom: 26px;
  font-size: 0.72rem;
  font-weight: 700;
  white-space: nowrap;
  padding: 2px 6px;
  border-radius: 5px;
  background: var(--ciq-surface);
  border: 1px solid var(--ciq-border);
  color: var(--ciq-text);
}}
.ciq-sub-bar {{
  display: flex;
  width: 100%;
  height: 10px;
  border-radius: 999px;
  overflow: hidden;
  background-color: var(--ciq-track);
  margin: 0.45rem 0;
}}
div[data-testid="stButton"] > button,
button[data-testid="stBaseButton-secondary"] {{
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-size: 0.81rem !important;
  line-height: 1.25 !important;
  padding: 0.45rem 0.45rem !important;
  border: 1px solid var(--ciq-border) !important;
  background-color: var(--ciq-surface-alt) !important;
  color: var(--ciq-text) !important;
  min-height: 2.55rem !important;
  white-space: pre-line !important;
  transition: border-color 0.15s ease, background-color 0.15s ease !important;
}}
div[data-testid="stButton"] > button p,
button[data-testid="stBaseButton-secondary"] p {{
  color: var(--ciq-text) !important;
  font-size: 0.8rem !important;
  line-height: 1.25 !important;
}}
div[data-testid="stButton"] > button:hover,
button[data-testid="stBaseButton-secondary"]:hover {{
  border-color: var(--ciq-accent) !important;
}}
div[data-testid="stButton"] > button[kind="primary"],
button[data-testid="stBaseButton-primary"] {{
  background-color: var(--ciq-accent) !important;
  border-color: var(--ciq-accent) !important;
  color: var(--ciq-accent-text) !important;
}}
div[data-testid="stButton"] > button[kind="primary"] p,
button[data-testid="stBaseButton-primary"] p {{
  color: var(--ciq-accent-text) !important;
}}
div[data-testid="stButton"] > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover {{
  background-color: var(--ciq-accent-hover) !important;
  border-color: var(--ciq-accent-hover) !important;
}}
div[data-testid="stDownloadButton"] > button {{
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-size: 0.85rem !important;
  background-color: var(--ciq-accent) !important;
  border: 1px solid var(--ciq-accent) !important;
  color: var(--ciq-accent-text) !important;
  min-height: 2.55rem !important;
}}
div[data-testid="stDownloadButton"] > button p {{
  color: var(--ciq-accent-text) !important;
}}
div[data-testid="stSegmentedControl"] > div {{
  background-color: var(--ciq-surface-alt) !important;
  border: 1px solid var(--ciq-border) !important;
  border-radius: 8px !important;
  padding: 2px !important;
}}
button[data-testid="stBaseButton-segmented_control"],
div[data-testid="stSegmentedControl"] button {{
  background-color: transparent !important;
  color: var(--ciq-text) !important;
  border-radius: 6px !important;
  font-weight: 600 !important;
  font-size: 0.8rem !important;
}}
button[data-testid="stBaseButton-segmented_control"] p,
div[data-testid="stSegmentedControl"] button p {{
  color: var(--ciq-text) !important;
}}
button[data-testid="stBaseButton-segmented_controlActive"],
div[data-testid="stSegmentedControl"] button[aria-checked="true"],
div[data-testid="stSegmentedControl"] button[data-selected="true"] {{
  background-color: var(--ciq-accent) !important;
  color: var(--ciq-accent-text) !important;
}}
button[data-testid="stBaseButton-segmented_controlActive"] p,
div[data-testid="stSegmentedControl"] button[aria-checked="true"] p,
div[data-testid="stSegmentedControl"] button[data-selected="true"] p {{
  color: var(--ciq-accent-text) !important;
}}
div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="select"] > div {{
  background-color: var(--ciq-input-bg) !important;
  border-color: var(--ciq-border) !important;
  border-radius: 8px !important;
  color: var(--ciq-text) !important;
}}
div[data-baseweb="input"] input,
div[data-baseweb="base-input"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
input,
textarea {{
  color: var(--ciq-text) !important;
}}
div[data-baseweb="input"] input::placeholder {{
  color: var(--ciq-muted) !important;
}}
div[data-baseweb="select"] svg {{
  fill: var(--ciq-muted) !important;
}}
div[data-testid="stWidgetLabel"] label,
div[data-testid="stWidgetLabel"] p,
div[data-testid="stSlider"] label,
div[data-testid="stSlider"] p,
div[data-testid="stNumberInput"] label,
div[data-testid="stNumberInput"] p,
div[data-testid="stTextInput"] label,
div[data-testid="stTextInput"] p,
div[data-testid="stSelectbox"] label,
div[data-testid="stSelectbox"] p,
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] p,
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {{
  color: var(--ciq-text) !important;
  font-weight: 500 !important;
}}
div[data-testid="stCaptionContainer"] p {{
  color: var(--ciq-muted) !important;
}}
div[data-testid="stExpander"] {{
  background-color: var(--ciq-surface) !important;
  border: 1px solid var(--ciq-border) !important;
  border-radius: 10px !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"] {{
  background-color: var(--ciq-surface) !important;
  border-color: var(--ciq-border) !important;
  border-radius: 10px !important;
}}
.ciq-footer {{
  border-top: 1px solid var(--ciq-border);
  margin-top: 2.2rem;
  padding-top: 1rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.78rem;
  color: var(--ciq-muted);
}}
@media (max-width: 768px) {{
  .block-container,
  [data-testid="stMainBlockContainer"] {{
    padding-left: 0.85rem !important;
    padding-right: 0.85rem !important;
    padding-top: 0.9rem !important;
  }}
  .ciq-card, .ciq-ledger {{
    padding: 0.95rem 1rem;
  }}
}}
</style>"""
    return raw_css
