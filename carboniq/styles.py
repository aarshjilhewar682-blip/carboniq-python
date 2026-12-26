"""Minimalist, Swiss/engineering-style CSS overrides for Streamlit (no neon/AI-slop)."""


def get_theme_css(dark_mode: bool) -> str:
    if dark_mode:
        palette = {
            "bg": "#111312",
            "surface": "#181B19",
            "surface_alt": "#1E2220",
            "border": "#2A2F2C",
            "text": "#F3F4F1",
            "muted": "#9CA39E",
            "accent": "#10B981",
            "accent_hover": "#059669",
            "accent_text": "#0B110E",
            "accent_soft": "#12261F",
            "input_bg": "#151816",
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
        }

    return f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

      :root {{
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
      }}

      html, body, [data-testid="stAppViewContainer"], .stApp {{
        background-color: var(--ciq-bg) !important;
        color: var(--ciq-text) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
      }}

      /* Hide Streamlit default header chrome & footer clutter */
      #MainMenu, footer, [data-testid="stToolbar"] {{
        visibility: hidden;
        height: 0;
      }}
      header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 0 !important;
      }}

      .block-container {{
        max-width: 1180px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
      }}

      /* Typography */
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

      /* Crisp Instrument Cards (1px hairline border, zero blur/glow) */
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
        padding-bottom: 0.9rem;
        margin-bottom: 1.5rem;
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

      /* Progress Bar */
      .ciq-bar-track {{
        width: 100%;
        height: 6px;
        background-color: var(--ciq-surface-alt);
        border-radius: 999px;
        overflow: hidden;
        margin: 0.45rem 0 0.85rem;
      }}
      .ciq-bar-fill {{
        height: 100%;
        background-color: var(--ciq-accent);
        border-radius: 999px;
      }}

      /* Native Streamlit Controls Refinements */
      div[data-testid="stButton"] > button {{
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.875rem !important;
        border: 1px solid var(--ciq-border) !important;
        background-color: var(--ciq-surface) !important;
        color: var(--ciq-text) !important;
        transition: border-color 0.15s ease, background-color 0.15s ease !important;
      }}
      div[data-testid="stButton"] > button:hover {{
        border-color: var(--ciq-accent) !important;
      }}
      div[data-testid="stButton"] > button[kind="primary"] {{
        background-color: var(--ciq-accent) !important;
        border-color: var(--ciq-accent) !important;
        color: var(--ciq-accent-text) !important;
      }}
      div[data-testid="stButton"] > button[kind="primary"]:hover {{
        background-color: var(--ciq-accent-hover) !important;
        border-color: var(--ciq-accent-hover) !important;
      }}

      div[data-testid="stDownloadButton"] > button {{
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.875rem !important;
        background-color: var(--ciq-accent) !important;
        border: 1px solid var(--ciq-accent) !important;
        color: var(--ciq-accent-text) !important;
      }}

      /* Inputs & Selects */
      div[data-baseweb="input"] > div,
      div[data-baseweb="select"] > div {{
        background-color: var(--ciq-input-bg) !important;
        border-color: var(--ciq-border) !important;
        border-radius: 8px !important;
        color: var(--ciq-text) !important;
      }}
      input, textarea {{
        color: var(--ciq-text) !important;
      }}

      /* Radio pills / labels */
      div[data-testid="stRadio"] label,
      div[data-testid="stWidgetLabel"] label {{
        color: var(--ciq-text) !important;
        font-weight: 500 !important;
      }}

      /* Container borders in Streamlit st.container(border=True) */
      div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: var(--ciq-surface) !important;
        border-color: var(--ciq-border) !important;
        border-radius: 10px !important;
      }}
    </style>
    """
