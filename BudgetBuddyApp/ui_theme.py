import html

SVG_ICONS = {
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "car": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    "wifi": '<path d="M12 20h.01"/><path d="M2 8.82a15 15 0 0 1 20 0"/><path d="M5 12.859a10 10 0 0 1 14 0"/><path d="M8.5 16.429a5 5 0 0 1 7 0"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H19a1 1 0 0 1 1 1v18a1 1 0 0 1-1 1H6.5a1 1 0 0 1 0-5H20"/>',
    "droplet": '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>',
    "cash": '<rect width="20" height="12" x="2" y="6" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
}

AUTO_BUDGET_CARDS = [
    {
        "key": "Makan & Harian",
        "icon": "utensils",
        "surface": "#FFF4F1",
        "border": "#FFDCD1",
        "icon_bg": "#FFE2D9",
        "ink": "#EA580C",
        "bar": "#FF6B4A",
        "track": "#FFE2D9",
        "match": ["makan & harian", "makan & minum", "makan", "belanja", "harian", "kopi"],
    },
    {
        "key": "Transportasi",
        "icon": "car",
        "surface": "#EFF6FF",
        "border": "#D4E6FF",
        "icon_bg": "#DBEAFE",
        "ink": "#2563EB",
        "bar": "#2563EB",
        "track": "#DBEAFE",
        "match": ["transportasi", "transport", "bensin", "ojek", "parkir"],
    },
    {
        "key": "Tagihan & Utilitas",
        "icon": "zap",
        "surface": "#FFFBEB",
        "border": "#FDE68A",
        "icon_bg": "#FEF3C7",
        "ink": "#D97706",
        "bar": "#F59E0B",
        "track": "#FEF3C7",
        "match": ["tagihan & utilitas", "tagihan", "utilities", "listrik", "internet"],
    },
    {
        "key": "Hiburan & Lainnya",
        "icon": "sparkles",
        "surface": "#F5F3FF",
        "border": "#E4DCFF",
        "icon_bg": "#EDE9FE",
        "ink": "#7C3AED",
        "bar": "#8B5CF6",
        "track": "#EDE9FE",
        "match": ["hiburan & lainnya", "hiburan", "pendidikan", "kesehatan", "umum", "lainnya"],
    },
]


def normalize_expense_bucket(subcategory: str) -> str:
    raw = (subcategory or "").strip().lower()
    for card in AUTO_BUDGET_CARDS:
        if raw in card["match"]:
            return card["key"]
    return "Hiburan & Lainnya"


def svg_icon(name: str, size: int = 18, color: str = "currentColor", stroke: float = 1.9) -> str:
    paths = SVG_ICONS.get(name, SVG_ICONS["wallet"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke}" '
        f'stroke-linecap="round" stroke-linejoin="round" style="display:block;flex-shrink:0;">'
        f"{paths}</svg>"
    )


def format_rp(amount: float, show_sign: bool = False) -> str:
    val = float(amount or 0)
    sign = ""
    if show_sign:
        sign = "+" if val > 0 else ("-" if val < 0 else "")
    elif val < 0:
        sign = "-"
    formatted = f"{abs(val):,.0f}".replace(",", ".")
    return f"{sign}Rp {formatted}"


def esc(text) -> str:
    return html.escape("" if text is None else str(text))


def get_custom_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --cobalt: #2563EB;
    --indigo: #4338CA;
    --cobalt-soft: #EEF2FF;
    --coral: #FF6B4A;
    --coral-hover: #F05635;
    --canvas: #F6F7FB;
    --surface: #FFFFFF;
    --border: #E8ECF4;
    --border-soft: #F1F4FA;
    --ink-1: #111827;
    --ink-2: #4B5563;
    --ink-3: #6B7280;
}

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--canvas) !important;
    color: var(--ink-1) !important;
    caret-color: var(--cobalt);
    color-scheme: light !important;
}

::selection { background: #DBEAFE; color: #1D4ED8; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: rgba(246, 247, 251, 0.9) !important;
    backdrop-filter: blur(8px);
}
.block-container {
    max-width: 1160px !important;
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
}

/* Slim White Left Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .stButton > button {
    border-radius: 12px !important;
    border: 1px solid transparent !important;
    background: transparent !important;
    color: var(--ink-2) !important;
    font-weight: 600 !important;
    justify-content: flex-start !important;
    padding: 0.6rem 0.9rem !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--cobalt-soft) !important;
    color: var(--cobalt) !important;
}

.bb-tabular { font-variant-numeric: tabular-nums; font-feature-settings: "tnum" 1; }

.stButton > button, .stDownloadButton > button {
    border-radius: 12px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 0.95rem !important;
    border: 1px solid var(--border) !important;
    background-color: #FFFFFF !important;
    color: var(--ink-1) !important;
    box-shadow: 0 1px 2px rgba(17, 24, 39, 0.03) !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--cobalt) !important;
    color: var(--cobalt) !important;
    background-color: var(--cobalt-soft) !important;
}

.stFormSubmitButton > button {
    border-radius: 13px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    padding: 0.65rem 1.25rem !important;
    background-color: var(--coral) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--coral) !important;
    box-shadow: 0 8px 18px rgba(255, 107, 74, 0.25) !important;
}
.stFormSubmitButton > button:hover {
    background-color: var(--coral-hover) !important;
    border-color: var(--coral-hover) !important;
}

/* Crisp White Inputs (immune to dark mode) */
div[data-baseweb="input"],
div[data-baseweb="base-input"],
div[data-baseweb="select"] > div,
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    border-radius: 11px !important;
    border-color: var(--border) !important;
    background-color: #FFFFFF !important;
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color-scheme: light !important;
}
.stTextInput input::placeholder, .stNumberInput input::placeholder {
    color: #9CA3AF !important;
    -webkit-text-fill-color: #9CA3AF !important;
}
.stTextInput input:focus, .stNumberInput input:focus, .stDateInput input:focus {
    border-color: var(--cobalt) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14) !important;
}

div[data-testid="stForm"] {
    background: #FFFFFF !important;
    border: 1px solid var(--border) !important;
    border-radius: 22px !important;
    padding: 1.25rem 1.4rem !important;
    box-shadow: 0 6px 24px rgba(37, 99, 235, 0.04) !important;
}

div[role="radiogroup"] { gap: 8px !important; }
div[role="radiogroup"] label {
    background: #F1F4FA !important;
    border-radius: 999px !important;
    padding: 5px 14px !important;
    border: 1px solid transparent !important;
}
div[role="radiogroup"] label[data-checked="true"],
div[role="radiogroup"] label:has(input:checked) {
    background: var(--coral) !important;
    color: #FFFFFF !important;
}
div[role="radiogroup"] label:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
div[role="radiogroup"] label > div:first-child { display: none !important; }

.bb-hello {
    margin: 0;
    font-size: 1.6rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: var(--ink-1);
    line-height: 1.18;
}
.bb-hello-sub { margin: 3px 0 0 0; font-size: 0.88rem; color: var(--ink-3); }

/* Vibrant Cobalt-Indigo Balance Card */
.bb-cobalt-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #2563EB 0%, #3743D9 58%, #4338CA 100%);
    color: #FFFFFF;
    border-radius: 24px;
    padding: 1.9rem 2.1rem;
    min-height: 230px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 18px 36px rgba(37, 99, 235, 0.22);
}
.bb-cobalt-hero::before {
    content: "";
    position: absolute;
    right: -48px;
    top: -54px;
    width: 220px;
    height: 220px;
    border-radius: 50%;
    border: 28px solid rgba(255, 255, 255, 0.11);
    pointer-events: none;
}
.bb-cobalt-hero::after {
    content: "";
    position: absolute;
    right: 64px;
    bottom: 32px;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #FF947A, #FF6B4A);
    box-shadow: 0 6px 14px rgba(255, 107, 74, 0.45);
    pointer-events: none;
}
.bb-hero-label { font-size: 0.88rem; font-weight: 500; color: rgba(255, 255, 255, 0.86); margin-bottom: 6px; }
.bb-hero-bal { font-size: clamp(2.1rem, 3.8vw, 2.75rem); font-weight: 800; letter-spacing: -0.03em; color: #FFFFFF; line-height: 1.1; margin-bottom: 1.35rem; }
.bb-hero-pills { display: flex; flex-wrap: wrap; gap: 10px; position: relative; z-index: 2; }
.bb-pill-inc { display: inline-flex; padding: 7px 14px; border-radius: 999px; background: #DCFCE7; color: #15803D; font-size: 0.82rem; font-weight: 700; }
.bb-pill-exp { display: inline-flex; padding: 7px 14px; border-radius: 999px; background: #FFE4DE; color: #C2410C; font-size: 0.82rem; font-weight: 700; }

.bb-sec-head { display: flex; align-items: baseline; justify-content: space-between; margin: 1.55rem 0 0.85rem 0; }
.bb-sec-title { margin: 0; font-size: 1.05rem; font-weight: 800; letter-spacing: -0.02em; color: var(--ink-1); }
.bb-sec-meta { font-size: 0.8rem; font-weight: 600; color: var(--ink-3); }

/* 4 Pastel Pocket Cards with Crisp SVG Icons */
.bb-pastel-card {
    border-radius: 22px;
    padding: 1.15rem 1.2rem;
    border: 1px solid transparent;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
    margin-bottom: 0.5rem;
}
.bb-pastel-card:hover { transform: translateY(-2px); box-shadow: 0 10px 24px rgba(17, 24, 39, 0.06); }
.bb-pastel-top { display: flex; align-items: center; gap: 10px; margin-bottom: 0.85rem; }
.bb-pastel-ic { width: 34px; height: 34px; border-radius: 11px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.bb-pastel-name { font-size: 0.88rem; font-weight: 700; color: var(--ink-1); margin: 0; }
.bb-pastel-row { display: flex; align-items: baseline; justify-content: space-between; gap: 6px; margin-bottom: 0.6rem; }
.bb-pastel-amt { font-size: 1.15rem; font-weight: 800; letter-spacing: -0.02em; color: var(--ink-1); }
.bb-pastel-pct { font-size: 0.76rem; font-weight: 600; color: var(--ink-3); }
.bb-bar-track { width: 100%; height: 7px; border-radius: 999px; overflow: hidden; }
.bb-bar-fill { height: 100%; border-radius: 999px; }

.bb-card { background: #FFFFFF; border: 1px solid var(--border); border-radius: 22px; padding: 0.4rem 1.25rem; box-shadow: 0 6px 22px rgba(37, 99, 235, 0.035); }
.bb-tx-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 0.82rem 0; border-bottom: 1px solid var(--border-soft); }
.bb-tx-row:last-child { border-bottom: none; }
.bb-tx-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
.bb-tx-title { margin: 0 0 2px 0; font-size: 0.88rem; font-weight: 700; color: var(--ink-1); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bb-tx-sub { font-size: 0.74rem; color: var(--ink-3); }
.bb-tx-amt { font-size: 0.9rem; font-weight: 800; white-space: nowrap; }
.bb-tx-amt.inc { color: #16A34A; }
.bb-tx-amt.exp { color: var(--ink-1); }

.bb-badge { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; }
.bb-badge.warn { background: #FEF3C7; color: #B45309; }
.bb-badge.accent { background: #EEF2FF; color: #2563EB; }
.bb-badge.done { background: #DCFCE7; color: #15803D; }

.bb-empty { background: #FFFFFF; border: 1px dashed var(--border); border-radius: 18px; padding: 1.65rem 1.2rem; text-align: center; color: var(--ink-3); font-size: 0.86rem; }
</style>
"""


def render_category_card_html(card: dict, amount: float, total_expense: float) -> str:
    pct = (amount / total_expense * 100.0) if total_expense > 0 else 0.0
    bar_w = min(100.0, pct)
    return f"""
    <div class="bb-pastel-card" style="background:{card['surface']};border-color:{card['border']};">
        <div class="bb-pastel-top">
            <div class="bb-pastel-ic" style="background:{card['icon_bg']};">
                {svg_icon(card['icon'], size=17, color=card['ink'])}
            </div>
            <p class="bb-pastel-name">{esc(card['key'])}</p>
        </div>
        <div class="bb-pastel-row">
            <span class="bb-pastel-amt bb-tabular">{format_rp(amount)}</span>
            <span class="bb-pastel-pct bb-tabular">{pct:.0f}%</span>
        </div>
        <div class="bb-bar-track" style="background:{card['track']};">
            <div class="bb-bar-fill" style="width:{bar_w:.1f}%;background:{card['bar']};"></div>
        </div>
    </div>
    """


def render_tx_row_html(tx: dict) -> str:
    is_inc = tx["category"] == "Pendapatan"
    if is_inc:
        ic_name, ic_bg, ic_col = "cash", "#DCFCE7", "#15803D"
    else:
        bkey = normalize_expense_bucket(tx.get("subcategory", ""))
        matched = next((c for c in AUTO_BUDGET_CARDS if c["key"] == bkey), AUTO_BUDGET_CARDS[0])
        ic_name, ic_bg, ic_col = matched["icon"], matched["icon_bg"], matched["ink"]

    amt_cls = "inc" if is_inc else "exp"
    signed = format_rp(tx["amount"] if is_inc else -tx["amount"], show_sign=True)
    return f"""
    <div class="bb-tx-row">
        <div class="bb-tx-left">
            <div class="bb-pastel-ic" style="background:{ic_bg};width:34px;height:34px;">
                {svg_icon(ic_name, size=16, color=ic_col)}
            </div>
            <div style="min-width:0;">
                <p class="bb-tx-title">{esc(tx['description'] or tx['subcategory'])}</p>
                <div class="bb-tx-sub bb-tabular">{esc(tx['date'])} &bull; {esc(tx['subcategory'])}</div>
            </div>
        </div>
        <div class="bb-tx-amt {amt_cls} bb-tabular">{signed}</div>
    </div>
    """
