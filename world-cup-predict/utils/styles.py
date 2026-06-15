"""
World Cup Predict - CSS Styles
FIFA World Cup inspired dark premium design with glassmorphism.
"""

MAIN_CSS = """
<style>
/* ===== ROOT VARIABLES ===== */
:root {
  --dark-blue: #041E42;
  --light-blue: #00AEEF;
  --gold: #C9A227;
  --white: #FFFFFF;
  --dark-gray: #121212;
  --card-bg: rgba(10, 37, 64, 0.85);
  --card-border: rgba(0, 174, 239, 0.25);
  --glass-bg: rgba(4, 30, 66, 0.6);
  --text-muted: rgba(255,255,255,0.55);
}

/* ===== GLOBAL ===== */
html, body, .stApp {
  background: linear-gradient(135deg, #041E42 0%, #0a2540 40%, #071830 100%) !important;
  color: var(--white) !important;
  font-family: 'Segoe UI', 'Inter', system-ui, sans-serif !important;
}

/* Remove default padding */
.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 2rem !important;
  max-width: 1280px !important;
}

/* ===== HIDE STREAMLIT CHROME ===== */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #041E42 0%, #071830 100%) !important;
  border-right: 1px solid rgba(0,174,239,0.2) !important;
}
[data-testid="stSidebar"] .stMarkdown { color: var(--white) !important; }
[data-testid="stSidebarNav"] a {
  color: rgba(255,255,255,0.8) !important;
  border-radius: 8px !important;
  padding: 0.4rem 0.8rem !important;
  transition: all 0.2s ease !important;
}
[data-testid="stSidebarNav"] a:hover {
  background: rgba(0,174,239,0.15) !important;
  color: var(--light-blue) !important;
}

/* ===== HERO BANNER ===== */
.hero-banner {
  background: linear-gradient(135deg, rgba(0,174,239,0.15) 0%, rgba(201,162,39,0.1) 100%);
  border: 1px solid rgba(0,174,239,0.3);
  border-radius: 20px;
  padding: 2.5rem 2rem;
  text-align: center;
  margin-bottom: 2rem;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
}
.hero-banner::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(0,174,239,0.08) 0%, transparent 60%);
  animation: pulse-glow 4s ease-in-out infinite;
}
@keyframes pulse-glow {
  0%, 100% { opacity: 0.5; }
  50% { opacity: 1; }
}
.hero-title {
  font-size: 3rem;
  font-weight: 900;
  letter-spacing: 4px;
  text-transform: uppercase;
  background: linear-gradient(135deg, var(--light-blue), var(--gold));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0.5rem 0;
}
.hero-subtitle {
  font-size: 1.1rem;
  color: rgba(255,255,255,0.7);
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-top: 0.5rem;
}

/* ===== GLASS CARDS ===== */
.glass-card {
  background: var(--glass-bg);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  padding: 1.5rem;
  backdrop-filter: blur(12px);
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 4px 24px rgba(0,0,0,0.3);
}
.glass-card:hover {
  transform: translateY(-2px);
  border-color: rgba(0,174,239,0.5);
  box-shadow: 0 8px 32px rgba(0,174,239,0.15);
}

/* ===== MATCH CARD ===== */
.match-card {
  background: rgba(4, 30, 66, 0.75);
  border: 1px solid rgba(0,174,239,0.2);
  border-radius: 16px;
  padding: 1.2rem 1.5rem;
  margin-bottom: 1rem;
  backdrop-filter: blur(10px);
  transition: all 0.25s ease;
  box-shadow: 0 4px 16px rgba(0,0,0,0.25);
}
.match-card:hover {
  border-color: rgba(0,174,239,0.45);
  box-shadow: 0 8px 28px rgba(0,174,239,0.12);
  transform: translateY(-1px);
}
.match-teams {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.team-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.4rem;
  min-width: 100px;
}
.team-name-card {
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--white);
  text-align: center;
}
.vs-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}
.vs-text {
  font-size: 1.1rem;
  font-weight: 800;
  color: var(--light-blue);
  letter-spacing: 2px;
}
.score-text {
  font-size: 2rem;
  font-weight: 900;
  color: var(--gold);
  letter-spacing: 3px;
}
.match-meta {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-top: 0.75rem;
  font-size: 0.8rem;
  color: var(--text-muted);
  flex-wrap: wrap;
}

/* ===== BADGES ===== */
.badge {
  display: inline-block;
  padding: 0.2rem 0.65rem;
  border-radius: 20px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}
.badge-live {
  background: linear-gradient(135deg, #ff3333, #cc0000);
  color: white;
  animation: live-pulse 1.5s ease-in-out infinite;
}
@keyframes live-pulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 6px rgba(255,50,50,0.6); }
  50% { opacity: 0.85; box-shadow: 0 0 14px rgba(255,50,50,0.9); }
}
.badge-finished { background: rgba(255,255,255,0.12); color: rgba(255,255,255,0.7); }
.badge-scheduled { background: rgba(0,174,239,0.2); color: var(--light-blue); }
.badge-upcoming { background: rgba(201,162,39,0.2); color: var(--gold); }
.badge-group { background: rgba(0,174,239,0.15); color: var(--light-blue); }

/* ===== PROBABILITY BARS ===== */
.prob-bar-container { margin: 0.5rem 0; }
.prob-label {
  display: flex;
  justify-content: space-between;
  font-size: 0.82rem;
  color: rgba(255,255,255,0.75);
  margin-bottom: 0.25rem;
}
.prob-bar-track {
  height: 8px;
  background: rgba(255,255,255,0.1);
  border-radius: 10px;
  overflow: hidden;
}
.prob-bar-fill-blue {
  height: 100%;
  border-radius: 10px;
  background: linear-gradient(90deg, #00AEEF, #0078b4);
  transition: width 0.5s ease;
}
.prob-bar-fill-gray {
  height: 100%;
  border-radius: 10px;
  background: linear-gradient(90deg, #666, #444);
}
.prob-bar-fill-gold {
  height: 100%;
  border-radius: 10px;
  background: linear-gradient(90deg, #C9A227, #a07d10);
}

/* ===== PREDICTION CARD ===== */
.prediction-card {
  background: rgba(4, 30, 66, 0.8);
  border: 1px solid rgba(201,162,39,0.3);
  border-radius: 16px;
  padding: 1.5rem;
  margin-bottom: 1rem;
  backdrop-filter: blur(10px);
}
.predicted-score {
  font-size: 2.5rem;
  font-weight: 900;
  color: var(--gold);
  text-align: center;
  letter-spacing: 4px;
  text-shadow: 0 0 20px rgba(201,162,39,0.4);
}
.confidence-badge {
  display: inline-block;
  padding: 0.3rem 0.9rem;
  border-radius: 20px;
  font-size: 0.82rem;
  font-weight: 700;
}
.confidence-high { background: rgba(0,200,83,0.2); color: #00C853; border: 1px solid rgba(0,200,83,0.3); }
.confidence-medium { background: rgba(255,214,0,0.2); color: #FFD600; border: 1px solid rgba(255,214,0,0.3); }
.confidence-low { background: rgba(255,61,0,0.2); color: #FF6D00; border: 1px solid rgba(255,61,0,0.3); }

/* ===== STAT CARDS ===== */
.stat-card {
  background: var(--glass-bg);
  border: 1px solid var(--card-border);
  border-radius: 14px;
  padding: 1.2rem;
  text-align: center;
  backdrop-filter: blur(10px);
}
.stat-value {
  font-size: 2.2rem;
  font-weight: 900;
  color: var(--gold);
  line-height: 1.1;
}
.stat-label {
  font-size: 0.78rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-top: 0.3rem;
}

/* ===== TEAM CARD ===== */
.team-card {
  background: rgba(4, 30, 66, 0.75);
  border: 1px solid rgba(0,174,239,0.2);
  border-radius: 14px;
  padding: 1.2rem;
  text-align: center;
  transition: all 0.25s ease;
  backdrop-filter: blur(10px);
}
.team-card:hover {
  border-color: rgba(0,174,239,0.5);
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(0,174,239,0.15);
}

/* ===== RANKING CARD ===== */
.ranking-row {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.8rem 1rem;
  border-radius: 10px;
  background: rgba(255,255,255,0.03);
  margin-bottom: 0.5rem;
  border: 1px solid rgba(255,255,255,0.06);
  transition: all 0.2s ease;
}
.ranking-row:hover {
  background: rgba(0,174,239,0.08);
  border-color: rgba(0,174,239,0.25);
}
.rank-number {
  font-size: 1.4rem;
  font-weight: 900;
  color: var(--gold);
  min-width: 2rem;
  text-align: center;
}
.rank-team-name { font-weight: 700; font-size: 1rem; color: var(--white); }
.rank-meta { font-size: 0.8rem; color: var(--text-muted); }

/* ===== SECTION HEADERS ===== */
.section-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin: 1.5rem 0 1rem 0;
}
.section-header-line {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, rgba(0,174,239,0.5), transparent);
}
.section-title {
  font-size: 1.1rem;
  font-weight: 800;
  color: var(--light-blue);
  letter-spacing: 2px;
  text-transform: uppercase;
}

/* ===== FORM INDICATORS ===== */
.form-badge {
  display: inline-block;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  font-size: 0.7rem;
  font-weight: 800;
  text-align: center;
  line-height: 24px;
  margin: 0 2px;
}
.form-w { background: #00C853; color: white; }
.form-d { background: #888; color: white; }
.form-l { background: #FF3D00; color: white; }

/* ===== STATUS INDICATORS ===== */
.status-dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  margin-right: 6px;
}
.status-online { background: #00C853; box-shadow: 0 0 8px rgba(0,200,83,0.6); }
.status-offline { background: #FF3D00; }
.status-warning { background: #FFD600; }

/* ===== DATA CENTER CARD ===== */
.data-card {
  background: rgba(4, 30, 66, 0.8);
  border: 1px solid rgba(0,174,239,0.2);
  border-radius: 12px;
  padding: 1rem 1.2rem;
  backdrop-filter: blur(10px);
}
.data-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.4rem 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.data-row:last-child { border-bottom: none; }
.data-key { font-size: 0.82rem; color: var(--text-muted); }
.data-val { font-size: 0.88rem; font-weight: 600; color: var(--white); }

/* ===== SCROLLBAR ===== */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: rgba(4,30,66,0.5); }
::-webkit-scrollbar-thumb { background: rgba(0,174,239,0.4); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(0,174,239,0.7); }

/* ===== STREAMLIT ELEMENTS ===== */
.stButton > button {
  background: linear-gradient(135deg, #00AEEF, #0078b4) !important;
  color: white !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  letter-spacing: 0.5px !important;
  transition: all 0.2s ease !important;
}
.stButton > button:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 20px rgba(0,174,239,0.4) !important;
}
.stSelectbox > div, .stTextInput > div {
  background: rgba(4,30,66,0.8) !important;
  border: 1px solid rgba(0,174,239,0.3) !important;
  border-radius: 10px !important;
  color: white !important;
}
div[data-baseweb="select"] > div {
  background: rgba(4,30,66,0.8) !important;
  border-color: rgba(0,174,239,0.3) !important;
  color: white !important;
}
.stMetric {
  background: rgba(4,30,66,0.5) !important;
  border-radius: 12px !important;
  padding: 0.8rem !important;
  border: 1px solid rgba(0,174,239,0.2) !important;
}
.stMetric label { color: var(--text-muted) !important; }
.stMetric [data-testid="stMetricValue"] { color: var(--gold) !important; font-weight: 900 !important; }
.stTabs [data-baseweb="tab-list"] { background: rgba(4,30,66,0.5) !important; border-radius: 12px !important; }
.stTabs [data-baseweb="tab"] { color: rgba(255,255,255,0.6) !important; border-radius: 8px !important; }
.stTabs [aria-selected="true"] { background: rgba(0,174,239,0.2) !important; color: var(--light-blue) !important; }
[data-testid="stExpander"] {
  background: rgba(4,30,66,0.5) !important;
  border: 1px solid rgba(0,174,239,0.2) !important;
  border-radius: 12px !important;
}
</style>
"""