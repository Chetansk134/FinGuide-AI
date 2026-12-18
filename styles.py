
"""Global visual styling for FinGuide AI."""

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Manrope:wght@400;500;600;700&display=swap');

:root {
    --ink: #0B2540;
    --ink-soft: #163A5F;
    --teal: #0FA3A3;
    --teal-dark: #0B7F83;
    --amber: #F2B134;
    --paper: #F4F7FB;
    --card: #FFFFFF;
    --line: #DDE5EF;
    --muted: #5F7184;
    --text: #1E2F41;
}

html, body, .stApp, [data-testid="stMain"] {
    background: var(--paper);
    color: var(--text);
    font-family: 'Manrope', sans-serif;
}

#MainMenu, footer, [data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 1180px;
    padding: 1.2rem 2rem 3rem;
}

h1, h2, h3, h4 {
    font-family: 'Fraunces', serif !important;
    color: var(--ink) !important;
    letter-spacing: -0.01em;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B2540 0%, #0E3050 100%);
}

[data-testid="stSidebar"] * {
    color: #E8F0F7;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.12) !important;
}

.brand {
    font-family: 'Fraunces', serif;
    font-size: 28px;
    font-weight: 700;
    color: #fff;
}

.brand-sub {
    font-size: 13px;
    color: #9FB6CA;
    margin: 2px 0 6px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 9px 12px;
    border-radius: 10px;
    width: 100%;
    transition: background .15s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,0.08);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: rgba(15,163,163,0.28);
    box-shadow: inset 3px 0 0 var(--teal);
}

[data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] .stButton > button {
    background: var(--teal);
    border: none;
    color: #fff;
    font-weight: 700;
    border-radius: 10px;
    min-height: 44px;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--teal-dark);
}

/* ---------- Hero ---------- */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #0B2540 0%, #12476E 60%, #0B7F83 100%);
    border-radius: 22px;
    padding: 34px 40px;
    margin-bottom: 26px;
    box-shadow: 0 14px 34px rgba(11,37,64,0.20);
}

.hero::before, .hero::after {
    content: "";
    position: absolute;
    border-radius: 50%;
    border: 2px solid rgba(242,177,52,0.35);
}

.hero::before {
    width: 220px;
    height: 220px;
    right: -50px;
    top: -70px;
}

.hero::after {
    width: 120px;
    height: 120px;
    right: 90px;
    bottom: -55px;
    background: rgba(242,177,52,0.12);
}

.hero h1 {
    color: #fff !important;
    font-size: 40px;
    margin: 0 0 8px;
}

.hero p {
    color: #D5E6F3 !important;
    font-size: 16px;
    margin: 0;
    max-width: 560px;
    line-height: 1.55;
}

.hero .chips {
    margin-top: 18px;
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.hero .chip {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.18);
    color: #fff;
    padding: 5px 13px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
}

.page-title {
    font-family: 'Fraunces', serif;
    font-size: 26px;
    font-weight: 700;
    color: var(--ink);
    margin: 0 0 4px;
}

.page-desc {
    color: var(--muted);
    font-size: 15px;
    margin-bottom: 18px;
}

/* ---------- Suggestion chips ---------- */
.st-key-suggestions .stButton > button {
    background: var(--card);
    color: var(--ink);
    text-align: left;
    border: 1px solid var(--line);
    border-radius: 14px;
    min-height: 58px;
    padding: 10px 16px;
    font-weight: 600;
    justify-content: flex-start;
    box-shadow: 0 2px 8px rgba(11,37,64,0.05);
    transition: border-color .15s ease, transform .15s ease;
}

.st-key-suggestions .stButton > button:hover {
    border-color: var(--teal);
    transform: translateY(-1px);
    color: var(--teal-dark);
}

/* ---------- Chat ---------- */
[data-testid="stChatMessage"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 12px;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: var(--text) !important;
    line-height: 1.6;
}

/* Chat input: force readable text and a white background */
[data-testid="stChatInput"] {
    background: #FFFFFF !important;
    border: 1px solid #C8D4E2 !important;
    border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(11,37,64,0.08);
}

[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="textarea"] > div,
[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172B3A !important;
    -webkit-text-fill-color: #172B3A !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #7A8CA0 !important;
    -webkit-text-fill-color: #7A8CA0 !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: var(--teal) !important;
    box-shadow: 0 0 0 3px rgba(15,163,163,0.18);
}

[data-testid="stChatInput"] button {
    background: var(--ink) !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
}

/* ---------- Main-area buttons ---------- */
[data-testid="stMain"] .stButton > button[kind="primary"] {
    background: var(--ink);
    color: #fff;
    border: none;
    border-radius: 12px;
    min-height: 48px;
    font-weight: 700;
}

[data-testid="stMain"] .stButton > button[kind="primary"]:hover {
    background: var(--ink-soft);
}

/* ---------- Inputs ---------- */
/* Widget labels */
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] label p {
    color: var(--ink) !important;
    font-weight: 600;
}

/* Number input + select box */
[data-testid="stMain"] [data-baseweb="input"],
[data-testid="stMain"] [data-baseweb="base-input"],
[data-testid="stMain"] [data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border-radius: 12px !important;
}

[data-testid="stMain"] [data-baseweb="input"] {
    border: 1px solid #C8D4E2 !important;
}

[data-testid="stMain"] [data-baseweb="input"]:focus-within {
    border-color: var(--teal) !important;
}

[data-testid="stMain"] [data-testid="stNumberInput"] input,
[data-testid="stMain"] [data-baseweb="select"] * {
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink) !important;
    font-weight: 600;
}

/* Number input buttons */
[data-testid="stMain"] [data-testid="stNumberInput"] button {
    background: #EEF3F9 !important;
    color: var(--ink) !important;
    border: none !important;
}

[data-testid="stMain"] [data-testid="stNumberInput"] button svg {
    fill: var(--ink) !important;
}

/* Force white on every layer of the inputs */
[data-testid="stNumberInputContainer"],
[data-testid="stNumberInputContainer"] > div,
[data-testid="stNumberInputContainer"] [data-baseweb="input"],
[data-testid="stNumberInputContainer"] [data-baseweb="input"] > div,
[data-testid="stNumberInputContainer"] [data-baseweb="base-input"],
[data-testid="stNumberInputContainer"] input,
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
[data-testid="stSelectbox"] input {
    background-color: #FFFFFF !important;
    background-image: none !important;
    color: #0B2540 !important;
    -webkit-text-fill-color: #0B2540 !important;
    opacity: 1 !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stNumberInputContainer"] {
    border: 1px solid #C8D4E2 !important;
    border-radius: 12px !important;
}

[data-testid="stSelectbox"] svg {
    fill: #0B2540 !important;
}

/* Dropdown list */
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li,
[data-baseweb="popover"] [role="option"],
[data-baseweb="menu"] {
    background: #FFFFFF !important;
    color: #0B2540 !important;
}

[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="popover"] [aria-selected="true"] {
    background: #E6F4F4 !important;
}

/* ---------- Financial metric readability ---------- */
[data-testid="stMain"] [data-testid="stMetricValue"],
[data-testid="stMain"] [data-testid="stMetricValue"] > div {
    color: #0B2540 !important;
    -webkit-text-fill-color: #0B2540 !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

[data-testid="stMain"] [data-testid="stMetricLabel"],
[data-testid="stMain"] [data-testid="stMetricLabel"] p {
    color: #163A5F !important;
    -webkit-text-fill-color: #163A5F !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}

[data-testid="stMain"] [data-testid="stMetricDelta"] {
    font-weight: 700 !important;
    opacity: 1 !important;
}

/* ---------- DTI result ---------- */
.dti-card {
    display: grid;
    grid-template-columns: 300px 1fr;
    gap: 28px;
    align-items: center;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 26px 30px;
    margin-top: 18px;
    box-shadow: 0 8px 24px rgba(11,37,64,0.07);
}

.dti-card .gauge {
    text-align: center;
}

.dti-value {
    font-family: 'Fraunces', serif;
    font-size: 40px;
    font-weight: 700;
    color: var(--ink);
    margin-top: -46px;
}

.dti-label {
    font-size: 14px;
    font-weight: 700;
}

.dti-stats {
    display: flex;
    gap: 14px;
    margin-bottom: 14px;
    flex-wrap: wrap;
}

.dti-stat {
    flex: 1;
    min-width: 130px;
    background: var(--paper);
    border-radius: 12px;
    padding: 12px 14px;
}

.dti-stat span {
    display: block;
    font-size: 12px;
    color: var(--muted);
}

.dti-stat b {
    font-size: 20px;
    color: var(--ink);
}

.dti-note {
    color: var(--text);
    line-height: 1.55;
    margin: 0;
}

@media (max-width: 800px) {
    .dti-card {
        grid-template-columns: 1fr;
    }

    .hero {
        padding: 26px;
    }

    .hero h1 {
        font-size: 32px;
    }
}

/* ---------- Insights ---------- */
.scale {
    display: flex;
    height: 16px;
    border-radius: 999px;
    overflow: hidden;
    margin: 8px 0 6px;
}

.scale div:nth-child(1) {
    flex: 36;
    background: #12A37F;
}

.scale div:nth-child(2) {
    flex: 7;
    background: #E8A317;
}

.scale div:nth-child(3) {
    flex: 17;
    background: #D64550;
}

.scale-labels {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--muted);
}

/* ---------- Expander ---------- */
[data-testid="stExpander"] {
    background: var(--card);
    border: 1px solid var(--line) !important;
    border-radius: 14px;
}

/* ---------- Individual debt payoff table ---------- */
[data-testid="stTable"] {
    width: 100%;
}

[data-testid="stTable"] table {
    background: #FFFFFF !important;
    border-collapse: collapse !important;
}

[data-testid="stTable"] th,
[data-testid="stTable"] td {
    color: #0B2540 !important;
    -webkit-text-fill-color: #0B2540 !important;
    background: #FFFFFF !important;
    border: 1px solid #DDE5EF !important;
    font-weight: 600 !important;
}

[data-testid="stTable"] th {
    font-weight: 700 !important;
}

/* ---------- Disclaimer ---------- */
.disclaimer {
    text-align: center;
    color: var(--muted);
    font-size: 12px;
    padding: 24px 0 0;
}

/* ---------- Accessibility ---------- */
@media (prefers-reduced-motion: reduce) {
    * {
        transition: none !important;
    }
}
</style>
"""
