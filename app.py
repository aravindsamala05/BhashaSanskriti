import streamlit as st
import json, datetime, hashlib, uuid, base64
from pathlib import Path
from PIL import Image
import pandas as pd

APP_TITLE = "BhashaSanskriti — AP & TS Culture Explorer"
st.set_page_config(page_title=APP_TITLE, layout="wide")

# ---------- Paths ----------
ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
DATA_DIR = ROOT / "backend" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
SUBMISSIONS     = DATA_DIR / "submissions.jsonl"
USERS_JSON      = DATA_DIR / "users.json"
TOKENS_JSON     = DATA_DIR / "auth_tokens.json"
DISTRICTS_JSON  = DATA_DIR / "districts_ap_ts.json"

# ---------- Optional assets ----------
LOGO = None
for p in [ASSETS / "logo.png", ROOT / "frontend" / "assets" / "logo.png"]:
    if p.exists():
        try:
            Image.open(p); LOGO = p; break
        except Exception:
            pass
BG_IMG = ASSETS / "bg.jpg"  # auth background if present

# ---------- Base CSS (brand + sidebar + widgets) ----------
st.markdown("""
<style>
:root { --brand:#be185d; --brand2:#db2777; --bg-soft:#fff1f2; --ink:#111827; }
html,body { overflow-x:hidden; }
.block-container { padding-top: 0.75rem; padding-bottom: 1.5rem; }
h1,h2,h3 { font-weight:800; letter-spacing:.2px; color:var(--ink); }
section[data-testid="stSidebar"] {
  background: #fff7ed;
  border-right: 1px solid #f2e8e1;
}
section[data-testid="stSidebar"] .stRadio > label { font-weight:600; }
section[data-testid="stSidebar"] [role="radiogroup"] label p { font-size: 0.95rem; }
section[data-testid="stSidebar"] [data-baseweb="radio"] div[role="radio"][aria-checked="true"] {
  background: #fde68a30; border-radius: 10px; outline: 2px solid #f59e0b55;
}
.card {
  background:#ffffffd9; backdrop-filter: blur(8px);
  border:1px solid #f1f1f1; border-radius:16px;
  padding:16px 18px; box-shadow:0 6px 18px rgba(0,0,0,.05);
}
.brand { color:var(--brand); }
.btn-primary button[kind="primary"] { background:var(--brand) !important; }
.tabs .stTabs [data-baseweb="tab-list"] { gap:.5rem; }
.tabs .stTabs [data-baseweb="tab"] { background:#fff; border:1px solid #eee; padding:.35rem .8rem; border-radius:10px; }
.tabs .stTabs [data-baseweb="tab"][aria-selected="true"]{ background:var(--brand); color:#fff; border-color:var(--brand); }
input, textarea { border-radius: 10px !important; }
.header-band {
  background: linear-gradient(90deg, #fff, #ffe4e6 30%, #fff);
  border: 1px solid #f8d7dd; border-radius: 16px; padding: 12px 16px; margin: 6px 0 8px 0;
}
.header-title { font-size: 1.8rem; font-weight: 800; color: var(--brand); margin: 0; }
.header-sub { margin: 0; color: #6b7280; }

/* --- Auth layout helpers --- */
.side-pills button { width:100%; margin:.25rem 0; border-radius:10px; }
.side-pills .active { outline: 2px solid #be185d55; height:0; margin:0; padding:0; }
.auth-form-card { max-width: 760px; }
</style>
""", unsafe_allow_html=True)

# ---------- Helpers: background control ----------
def _img_to_b64(path: Path) -> str | None:
    try:
        with open(path, "rb") as f: return base64.b64encode(f.read()).decode()
    except Exception:
        return None

def set_auth_background():
    if BG_IMG.exists():
        b64 = _img_to_b64(BG_IMG)
        if b64:
            st.markdown(f"""
<style>
[data-testid="stAppViewContainer"] {{
  background-image: url("data:image/jpg;base64,{b64}");
  background-size: cover; background-position: center; background-attachment: fixed;
}}
[data-testid="stAppViewContainer"]::before {{
  content:""; position:fixed; inset:0; background:linear-gradient(180deg, #ffffffd9, #ffffffc9);
  pointer-events:none; z-index:0;
}}
.block-container {{ position: relative; z-index: 1; }}
</style>
""", unsafe_allow_html=True)

def clear_background():
    st.markdown("""
<style>
[data-testid="stAppViewContainer"]{
  background: linear-gradient(180deg, #fff, #fff);
  background-image: none !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- JSON utils ----------
def read_json(path: Path, default):
    try:
        if not path.exists(): return default
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except Exception: return default

def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=2)

def append_jsonl(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f: f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def read_jsonl(path: Path):
    if not path.exists(): return []
    with open(path, "r", encoding="utf-8") as f: return [json.loads(line) for line in f if line.strip()]

# ---------- Auth ----------
def _hash(pw: str) -> str: return hashlib.sha256(pw.encode("utf-8")).hexdigest()
def load_users() -> dict:   return read_json(USERS_JSON, {"users": []})
def save_users(data: dict): write_json(USERS_JSON, data)
def user_exists(username: str) -> bool:
    return any(u.get("username","").lower()==username.lower() for u in load_users().get("users", []))
def check_credentials(username: str, password: str) -> bool:
    for u in load_users().get("users", []):
        if u.get("username","").lower()==username.lower() and u.get("password_hash")==_hash(password):
            return True
    return False
def create_user(username: str, password: str, email: str = "") -> str | None:
    if not username or not password: return "Username and password are required."
    if user_exists(username): return "That username is already taken."
    data = load_users()
    data.setdefault("users", []).append({
        "username": username, "password_hash": _hash(password),
        "email": email, "created_at": datetime.datetime.utcnow().isoformat()+"Z"
    }); save_users(data); return None

# Remember-me tokens
def load_tokens() -> dict: return read_json(TOKENS_JSON, {"tokens": {}})
def save_tokens(tokens: dict): write_json(TOKENS_JSON, tokens)
def create_token(username: str) -> str:
    tokens = load_tokens(); tok = uuid.uuid4().hex
    tokens.setdefault("tokens", {})[tok] = {"username": username, "created_at": datetime.datetime.utcnow().isoformat()+"Z"}
    save_tokens(tokens); return tok
def get_username_from_token(token: str) -> str | None:
    item = load_tokens().get("tokens", {}).get(token); return item["username"] if item else None

# ---------- Districts master + enrichment ----------
DEFAULT_DISTRICTS = [
    # TELANGANA (33)
    {"state":"Telangana","district":"Adilabad"},{"state":"Telangana","district":"Bhadradri Kothagudem"},
    {"state":"Telangana","district":"Hanumakonda"},{"state":"Telangana","district":"Hyderabad"},
    {"state":"Telangana","district":"Jagtial"},{"state":"Telangana","district":"Jangaon"},
    {"state":"Telangana","district":"Jayashankar Bhupalapally"},{"state":"Telangana","district":"Jogulamba Gadwal"},
    {"state":"Telangana","district":"Kamareddy"},{"state":"Telangana","district":"Karimnagar"},
    {"state":"Telangana","district":"Khammam"},{"state":"Telangana","district":"Komaram Bheem Asifabad"},
    {"state":"Telangana","district":"Mahabubabad"},{"state":"Telangana","district":"Mahabubnagar"},
    {"state":"Telangana","district":"Mancherial"},{"state":"Telangana","district":"Medak"},
    {"state":"Telangana","district":"Medchal–Malkajgiri"},{"state":"Telangana","district":"Mulugu"},
    {"state":"Telangana","district":"Nagarkurnool"},{"state":"Telangana","district":"Nalgonda"},
    {"state":"Telangana","district":"Narayanpet"},{"state":"Telangana","district":"Nirmal"},
    {"state":"Telangana","district":"Nizamabad"},{"state":"Telangana","district":"Peddapalli"},
    {"state":"Telangana","district":"Rajanna Sircilla"},{"state":"Telangana","district":"Rangareddy"},
    {"state":"Telangana","district":"Sangareddy"},{"state":"Telangana","district":"Siddipet"},
    {"state":"Telangana","district":"Suryapet"},{"state":"Telangana","district":"Vikarabad"},
    {"state":"Telangana","district":"Wanaparthy"},{"state":"Telangana","district":"Warangal"},
    {"state":"Telangana","district":"Yadadri Bhuvanagiri"},
    # ANDHRA PRADESH (26)
    {"state":"Andhra Pradesh","district":"Alluri Sitarama Raju"},{"state":"Andhra Pradesh","district":"Anakapalli"},
    {"state":"Andhra Pradesh","district":"Annamayya"},{"state":"Andhra Pradesh","district":"Anantapuramu"},
    {"state":"Andhra Pradesh","district":"Bapatla"},{"state":"Andhra Pradesh","district":"Chittoor"},
    {"state":"Andhra Pradesh","district":"Dr. B.R. Ambedkar Konaseema"},{"state":"Andhra Pradesh","district":"East Godavari"},
    {"state":"Andhra Pradesh","district":"Eluru"},{"state":"Andhra Pradesh","district":"Guntur"},
    {"state":"Andhra Pradesh","district":"Kakinada"},{"state":"Andhra Pradesh","district":"Krishna"},
    {"state":"Andhra Pradesh","district":"Kurnool"},{"state":"Andhra Pradesh","district":"Nandyal"},
    {"state":"Andhra Pradesh","district":"NTR"},{"state":"Andhra Pradesh","district":"Palnadu"},
    {"state":"Andhra Pradesh","district":"Parvathipuram Manyam"},{"state":"Andhra Pradesh","district":"Prakasam"},
    {"state":"Andhra Pradesh","district":"Sri Potti Sriramulu Nellore"},{"state":"Andhra Pradesh","district":"Sri Sathya Sai"},
    {"state":"Andhra Pradesh","district":"Srikakulam"},{"state":"Andhra Pradesh","district":"Tirupati"},
    {"state":"Andhra Pradesh","district":"Visakhapatnam"},{"state":"Andhra Pradesh","district":"Vizianagaram"},
    {"state":"Andhra Pradesh","district":"West Godavari"},{"state":"Andhra Pradesh","district":"YSR Kadapa"}
]
TS_DEFAULTS = dict(
    traditions=["Bonalu","Bathukamma","Dasara"], famous_foods=["Sajja Rotte","Sarva Pindi","Sakinalu"],
    slang_examples=["Em ayya?","Chala bagundi","Inka ela?"], places=["Local Ammavaru temple","Village jatara"],
    recipes=["Jonna rotti","Pachi pulusu"]
)
AP_DEFAULTS = dict(
    traditions=["Sankranti","Ugadi","Navaratri / Dasara"], famous_foods=["Pesarattu","Gongura Pachadi","Pulihora"],
    slang_examples=["Emandi?","Bagundi","Em le?"], places=["Sri Rama / Shiva temple","Cheruvu / tank"],
    recipes=["Pappu charu","Gutti Vankaya"]
)
SPECIALS = {
    ("Telangana","Hyderabad"): dict(
        traditions=["Ramzan Haleem season"],
        famous_foods=["Hyderabadi Biryani","Haleem","Irani Chai","Osmania Biscuit"],
        slang_examples=["Kaiku","Kidhar","Scene kya hai?"], places=["Charminar","Mecca Masjid","Golconda Fort","Salar Jung Museum"],
        recipes=["Dum Biryani","Double ka Meetha","Qubani ka Meetha"]
    ),
    ("Telangana","Warangal"): dict(places=["Warangal Fort","Thousand Pillar Temple","Bhadrakali Temple"]),
    ("Telangana","Khammam"): dict(places=["Khammam Fort","Bhadrachalam Temple"]),
    ("Telangana","Yadadri Bhuvanagiri"): dict(places=["Yadadri Lakshmi Narasimha Temple"]),
    ("Andhra Pradesh","Tirupati"): dict(
        traditions=["Brahmotsavam","Vaikunta Ekadasi"], famous_foods=["Tirupati Laddu","Pulihora"],
        places=["Tirumala Sri Venkateswara Temple","Kapila Theertham"], recipes=["Pulihora"], slang_examples=["Govinda!"]
    ),
    ("Andhra Pradesh","Visakhapatnam"): dict(places=["RK Beach","Kailasagiri","Simhachalam Temple","Submarine Museum"]),
    ("Andhra Pradesh","Guntur"): dict(famous_foods=["Gongura Mutton","Mirchi Bajji"], places=["Amaravati Stupa (region)"]),
    ("Andhra Pradesh","Krishna"): dict(places=["Manginapudi Beach"]),
    ("Andhra Pradesh","Kakinada"): dict(famous_foods=["Kakinada Kaja"], places=["Coringa Wildlife Sanctuary"]),
    ("Andhra Pradesh","East Godavari"): dict(famous_foods=["Pootharekulu"], places=["Annavaram Temple","Godavari Bridge"]),
    ("Andhra Pradesh","Nellore"): dict(famous_foods=["Nellore Chepala Pulusu"], recipes=["Nellore Fish Curry"]),
    ("Andhra Pradesh","Kurnool"): dict(places=["Konda Reddy Fort","Belum Caves"])
}
def normalize_row(r: dict) -> dict:
    r = dict(r); r.setdefault("traditions", []); r.setdefault("famous_foods", [])
    r.setdefault("culture_notes", ""); r.setdefault("slang_examples", [])
    r.setdefault("places", []); r.setdefault("recipes", []); return r
def ensure_and_enrich_districts():
    data = read_json(DISTRICTS_JSON, {"districts": []})
    rows = data.get("districts", [])
    if len(rows) < 59: rows = [normalize_row(d) for d in DEFAULT_DISTRICTS]
    else:               rows = [normalize_row(d) for d in rows]
    enriched = []
    for r in rows:
        defaults = TS_DEFAULTS if r["state"]=="Telangana" else AP_DEFAULTS
        if not r["traditions"]: r["traditions"] = list(defaults["traditions"])
        if not r["famous_foods"]: r["famous_foods"] = list(defaults["famous_foods"])
        if not r["slang_examples"]: r["slang_examples"] = list(defaults["slang_examples"])
        if not r["places"]: r["places"] = list(defaults["places"])
        if not r["recipes"]: r["recipes"] = list(defaults["recipes"])
        sp = SPECIALS.get((r["state"], r["district"]))
        if sp:
            for k, v in sp.items():
                if isinstance(v, list): r[k] = list(dict.fromkeys((r.get(k, []) or []) + v))
                else:                   r[k] = v
        enriched.append(r)
    write_json(DISTRICTS_JSON, {"districts": enriched})

# ---------- Session ----------
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "username"  not in st.session_state: st.session_state.username  = ""
if "chat"      not in st.session_state: st.session_state.chat      = []

# ---------- Auto-login via token ----------
qp = st.query_params
if not st.session_state.logged_in and "token" in qp:
    u = get_username_from_token(qp.get("token"))
    if u: st.session_state.logged_in = True; st.session_state.username = u

# ---------- Reusable header ----------
def page_header(title: str, sub: str | None = None):
    st.markdown(f"""
<div class="header-band">
  <h1 class="header-title">{title}</h1>
  {f'<p class="header-sub">{sub}</p>' if sub else ''}
</div>
""", unsafe_allow_html=True)

# ---------- AUTH (no tabs, left buttons, with about text; title w/o “— Login / Signup”) ----------
def auth_screen():
    set_auth_background()

    # Title WITHOUT the “— Login / Signup” text
    if LOGO: st.image(str(LOGO), width=120)
    page_header("BhashaSanskriti", None)
    st.markdown("""
**About the app:**  
BhashaSanskriti helps collect culturally rich, multilingual text from **Andhra Pradesh** and **Telangana** —  
proverbs, recipes, slang, and local notes — to grow an open corpus. It’s light, low-bandwidth friendly, and open source.
""")

    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    left, right = st.columns([1, 3], gap="large")

    with left:
        st.markdown("#### ")
        st.markdown("### ")
        st.markdown("### ")
        st.container().markdown('<div class="side-pills">', unsafe_allow_html=True)

        is_login  = st.session_state.auth_mode == "login"
        is_signup = st.session_state.auth_mode == "signup"

        if st.button("🔐 Login", use_container_width=True, key="btn_login"):
            st.session_state.auth_mode = "login"
        st.markdown(f'<div class="{"active" if is_login else ""}"></div>', unsafe_allow_html=True)

        if st.button("📝 Sign up", use_container_width=True, key="btn_signup"):
            st.session_state.auth_mode = "signup"
        st.markdown(f'<div class="{"active" if is_signup else ""}"></div>', unsafe_allow_html=True)

        st.container().markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card auth-form-card">', unsafe_allow_html=True)

        if st.session_state.auth_mode == "login":
            st.subheader("Log in")
            with st.form("login_form", clear_on_submit=False):
                lu = st.text_input("Username")
                lp = st.text_input("Password", type="password")
                remember = st.checkbox("Remember me (create login link)", value=False)
                login_clicked = st.form_submit_button("Log in", use_container_width=True)
            if login_clicked:
                if check_credentials(lu.strip(), lp.strip()):
                    st.session_state.logged_in = True
                    st.session_state.username = lu.strip()
                    if remember:
                        token = create_token(st.session_state.username)
                        st.query_params["token"] = token
                    st.success("Welcome back! Redirecting to Home…")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
        else:
            st.subheader("Create an account")
            with st.form("signup_form", clear_on_submit=False):
                su     = st.text_input("New username")
                semail = st.text_input("Email (optional)")
                sp1    = st.text_input("Password", type="password")
                sp2    = st.text_input("Confirm password", type="password")
                signup_clicked = st.form_submit_button("Create account", use_container_width=True)
            if signup_clicked:
                if not su.strip() or not sp1:
                    st.error("Username and password are required.")
                elif sp1 != sp2:
                    st.error("Passwords do not match.")
                else:
                    err = create_user(su.strip(), sp1, semail.strip())
                    if err:
                        st.error(err)
                    else:
                        st.success("Account created. You can now log in.")
                        st.session_state.auth_mode = "login"

        st.markdown('</div>', unsafe_allow_html=True)

# ---------- Sidebar ----------
def dashboard_sidebar():
    if LOGO: st.sidebar.image(str(LOGO), use_container_width=True)
    st.sidebar.title("Dashboard")
    st.sidebar.caption(f"Signed in as **{st.session_state.username}**")
    choice = st.sidebar.radio("Navigate", [
        "🏠 Home", "🗺️ Explore", "🧠 Assist", "📖 Learn", "✍️ Contribute", "👥 About/Team"
    ], index=0)
    if st.sidebar.button("Log out"):
        st.session_state.logged_in = False; st.session_state.username=""; st.session_state.chat=[]
        if "token" in st.query_params: st.query_params.clear()
        st.rerun()
    return choice

# ---------- Pages ----------
def page_header_simple(title, body):
    st.markdown(f"<h2 class='brand'>{title}</h2>", unsafe_allow_html=True)
    st.write(body)

def page_home():
    page_header("Welcome to BhashaSanskriti", "AP & TS Culture Explorer")
    cols = st.columns(3)
    with cols[0]: st.markdown("### 🗺️ Explore\n<div class='card'>Browse all <b>59 districts</b> with traditions, foods, recipes, slang & places.</div>", unsafe_allow_html=True)
    with cols[1]: st.markdown("### ✍️ Contribute\n<div class='card'>Add proverbs, recipes, or slang in your dialect to grow the open corpus.</div>", unsafe_allow_html=True)
    with cols[2]: st.markdown("### 🧠 Assist\n<div class='card'>Lightweight multilingual helper for summaries, paraphrases & titles.</div>", unsafe_allow_html=True)

def page_explore():
    ensure_and_enrich_districts()
    page_header("Explore", "Districts, contributions, and local culture")
    tab1, tab2 = st.tabs(["📚 User Contributions", "🗺️ Districts (AP & TS)"])
    with tab1:
        rows = read_jsonl(SUBMISSIONS)
        st.caption(f"Showing {len(rows)} contribution items")
        lang = st.multiselect("Filter by language", sorted({r.get("language","") for r in rows if r.get("language")}))
        ctype = st.multiselect("Filter by type", sorted({r.get("type","") for r in rows if r.get("type")}))
        q = st.text_input("Search contributions...")
        def ok(r):
            blob = (r.get("text","") + " " + r.get("title","") + " " + r.get("suggestion",""))
            if lang and r.get("language") not in lang: return False
            if ctype and r.get("type") not in ctype: return False
            if q and q.lower() not in blob.lower(): return False
            return True
        for r in filter(ok, rows):
            title = r.get("title") or r.get("district") or (r.get("text","")[:50])
            header = f"[{r.get('type','?')}] {title}"
            with st.expander(header):
                if "text" in r: st.write(r.get("text"))
                if "suggestion" in r: st.write(r.get("suggestion"))
                st.json({k:r.get(k) for k in r.keys() if k not in {"text","suggestion"}})
        st.download_button("Download JSONL (contributions)",
            data=open(SUBMISSIONS,"rb").read() if SUBMISSIONS.exists() else b"", file_name="submissions.jsonl")
    with tab2:
        data = read_json(DISTRICTS_JSON, {"districts": []})
        df = pd.DataFrame(data.get("districts", []))
        col1, col2 = st.columns(2)
        with col1: state = st.selectbox("State", ["All","Telangana","Andhra Pradesh"], index=0)
        with col2: search = st.text_input("Search by district / food / tradition / slang / place / recipe")
        def keep(row):
            if state!="All" and row["state"]!=state: return False
            blob = " ".join([str(row.get("district","")),
                             " ".join(row.get("traditions",[]) or []),
                             " ".join(row.get("famous_foods",[]) or []),
                             str(row.get("culture_notes","")),
                             " ".join(row.get("slang_examples",[]) or []),
                             " ".join(row.get("places",[]) or []),
                             " ".join(row.get("recipes",[]) or [])]).lower()
            return (search.lower() in blob) if search else True
        filtered = df[df.apply(keep, axis=1)]
        st.caption(f"Showing {len(filtered)} of {len(df)} districts")
        for _, r in filtered.sort_values(["state","district"]).iterrows():
            with st.expander(f"{r['district']} — {r['state']}"):
                c1, c2 = st.columns([2,1])
                with c1:
                    st.markdown("**Traditions / Festivals:**"); st.write(", ".join(r.get("traditions") or []) or "—")
                    st.markdown("**Famous foods:**");          st.write(", ".join(r.get("famous_foods") or []) or "—")
                    st.markdown("**Recipes (signature dishes):**")
                    recs = r.get("recipes") or []; st.write("\n".join([f"- {p}" for p in recs]) or "—")
                    st.markdown("**Famous places (temples/forts):**")
                    places = r.get("places") or []; st.write("\n".join([f"- {p}" for p in places]) or "—")
                    st.markdown("**Culture notes:**");         st.write(r.get("culture_notes") or "—")
                with c2:
                    st.markdown("**Sample slang:**")
                    slang = r.get("slang_examples") or []; st.write("\n".join([f"- {s}" for s in slang]) or "—")
                with st.form(f"suggest_{r['state']}_{r['district']}"):
                    suggestion = st.text_area("Suggest addition/correction (traditions, foods, slang, places, recipes, notes)", height=90)
                    submitted = st.form_submit_button("Submit suggestion")
                    if submitted and suggestion.strip():
                        append_jsonl(SUBMISSIONS, {
                            "type":"DistrictSuggestion","state":r["state"],"district":r["district"],
                            "suggestion":suggestion.strip(),"by":st.session_state.username,
                            "ts":datetime.datetime.utcnow().isoformat()+"Z",
                        })
                        st.success("Thanks! Your suggestion was recorded.")
        st.download_button("Download district dataset (JSON)",
            data=json.dumps(read_json(DISTRICTS_JSON, {"districts": []}), ensure_ascii=False, indent=2),
            file_name="districts_ap_ts.json")

def page_assist():
    page_header("Assist", "Lightweight multilingual helper")
    st.caption("Falls back to echo if the local model isn’t available.")
    try:
        from backend.utils.llm import get_llm_response
    except Exception:
        get_llm_response = None
        st.warning("LLM module not found. Using placeholder responses.")
    col1, col2 = st.columns([2,1])
    with col1:
        user_lang = st.text_input("Language label (e.g., Telugu / Dakhini)")
        msg = st.text_area("Paste text (proverb/recipe/slang) to summarize/paraphrase/title", height=120)
    with col2:
        intent = st.radio("Action", ["Summarize","Paraphrase","Title"], index=0)
    if st.button("Send", type="primary"):
        if msg.strip():
            st.session_state.chat.append(("you", msg))
            if get_llm_response:
                try:
                    reply = get_llm_response(msg, language=(user_lang or "en"), intent=intent.lower())  # type: ignore
                except Exception:
                    reply = f"[{(user_lang or 'en').upper()} assistant] (fallback due to error) {msg[:120]}"
            else:
                reply = f"[{(user_lang or 'en').upper()} assistant] You said: {msg}"
            st.session_state.chat.append(("ai", reply))
    for who, m in st.session_state.chat[-20:]:
        st.write(("🧑 " if who=="you" else "🤖 ") + m)

def page_learn():
    page_header("Learn — Telangana & Andhra Pradesh", "History, highlights, quizzes & more")
    tab_overview, tab_history, tab_quiz, tab_funny, tab_upcoming = st.tabs([
        "📌 Overview", "🏛️ History & Highlights", "📝 Quiz", "😂 Funny stories", "🗓️ Upcoming & Projects"
    ])
    with tab_overview:
        st.subheader("Why these two states are special")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Telangana")
            st.markdown("""
- **Capital**: Hyderabad  
- **Known for**: **Charminar**, **Golconda**, **Warangal Fort**, **Ramappa Temple**  
- **Festivals**: **Bonalu**, **Bathukamma**, Dasara  
- **Cuisine**: **Biryani**, **Haleem**, **Sarva Pindi**, **Sakinalu**, **Jonna rotti**
            """)
        with c2:
            st.markdown("### Andhra Pradesh")
            st.markdown("""
- **Focal cities**: Vizag, Vijayawada–Guntur–Amaravati region, Tirupati  
- **Known for**: **Tirumala Temple**, **Kuchipudi**, deltas & coastline  
- **Festivals**: **Sankranti**, **Ugadi**, **Brahmotsavam**  
- **Cuisine**: **Gongura**, **Pesarattu**, **Karam Dosa**, seafood, **Pootharekulu**
            """)
    with tab_history:
        st.subheader("Key historical threads (mini)")
        colL, colR = st.columns(2)
        with colL:
            st.markdown("#### Telangana timeline")
            st.markdown("""
- **Kakatiya** (Warangal, Ramappa) → Bahmani/Qutb Shahi (**Golconda**) → Asaf Jahi (**Nizams**)  
- Cosmopolitan Deccan culture; **Telangana state formed in 2014**
            """)
        with colR:
            st.markdown("#### Andhra Pradesh timeline")
            st.markdown("""
- **Satavahanas**, **Eastern Chalukyas**, **Vijayanagara** (Rayalaseema); ports/irrigation under colonial rule  
- AP (1956) → **Bifurcation 2014** into AP & Telangana
            """)
    with tab_quiz:
        st.subheader("Choose the correct answer")
        QUESTIONS = [
            {"q":"Which festival is most closely associated with Telangana?","choices":["Sankranti","Bathukamma","Onam","Bihu"],"answer":1,"ex":"Bathukamma is the floral festival of Telangana."},
            {"q":"Tirumala–Tirupati is located in which state?","choices":["Telangana","Andhra Pradesh","Karnataka","Tamil Nadu"],"answer":1,"ex":"Tirumala is in AP’s Tirupati district."},
            {"q":"Golconda Fort is linked to which dynasty?","choices":["Qutb Shahi","Mauryan","Gupta","Chola"],"answer":0,"ex":"The Qutb Shahi dynasty ruled from Golconda."},
            {"q":"Gongura is a signature ingredient of which state’s cuisine?","choices":["Andhra Pradesh","Punjab","Kerala","Rajasthan"],"answer":0,"ex":"Gongura (sorrel) is iconic in Andhra cuisine."},
        ]
        # keep INT indices in session
        if ("quiz_sel" not in st.session_state
            or not isinstance(st.session_state.quiz_sel, list)
            or len(st.session_state.quiz_sel) != len(QUESTIONS)):
            st.session_state.quiz_sel = [0] * len(QUESTIONS)

        for i, q in enumerate(QUESTIONS):
            sel_label = st.radio(
                f"**Q{i+1}. {q['q']}**",
                q["choices"],
                index=st.session_state.quiz_sel[i],
                key=f"quiz_{i}",
                horizontal=True,
            )
            st.session_state.quiz_sel[i] = q["choices"].index(sel_label)  # store INT index

        colA, colB, _ = st.columns([1,1,6])
        with colA:
            submit = st.button("Submit quiz", type="primary", use_container_width=True)
        with colB:
            reset = st.button("Reset", use_container_width=True)

        if reset:
            st.session_state.quiz_sel = [0] * len(QUESTIONS)
            st.experimental_rerun()

        if submit:
            score = sum(int(st.session_state.quiz_sel[i] == q["answer"]) for i, q in enumerate(QUESTIONS))
            st.success(f"Score: {score} / {len(QUESTIONS)}")
            for i, q in enumerate(QUESTIONS):
                st.write(f"- Q{i+1}: **{q['choices'][q['answer']]}** — {q['ex']}")

    with tab_funny:
        st.subheader("Funny stories (TS & AP)")
        starter = [
            {"region":"Hyderabad","story":"Auto wala: 'Meter? Meter bekar! Biryani better!'", "by":"community"},
            {"region":"Rayalaseema","story":"Grandma’s spice scale: 'mild, medium, **Guntur**' 🔥", "by":"community"},
        ]
        for s in starter:
            with st.expander(f"{s['region']}"):
                st.write(s["story"]); st.caption(f"— {s['by']}")
        st.markdown("#### Share your funny story")
        with st.form("funny_form"):
            reg = st.text_input("Region / City")
            txt = st.text_area("Story (keep it clean & fun)", height=90)
            go = st.form_submit_button("Submit")
        if go and txt.strip():
            append_jsonl(SUBMISSIONS, {
                "type":"FunnyStory","region":reg.strip(),"text":txt.strip(),
                "by":st.session_state.username, "ts":datetime.datetime.utcnow().isoformat()+"Z"
            })
            st.success("Story saved — thanks!")

    with tab_upcoming:
        st.subheader("Upcoming events & community projects")
        upcoming = [
            {"when":"Oct–Nov (annual)","title":"Bathukamma & Dasara celebrations (TS)","where":"State-wide","note":"Floral stacks, cultural shows"},
            {"when":"Sep–Oct (annual)","title":"Tirumala Brahmotsavams (AP)","where":"Tirupati","note":"Major pilgrim influx"},
            {"when":"Year-round","title":"Heritage walks","where":"Hyderabad, Warangal, Vizag","note":"Volunteer-led heritage walks"},
        ]
        for u in upcoming:
            with st.expander(f"{u['title']} — {u['where']}"):
                st.write(f"**When:** {u['when']}"); st.write(u["note"])
        st.markdown("#### Add an upcoming event / project")
        with st.form("up_form"):
            when  = st.text_input("When (date/month)")
            title = st.text_input("Title")
            where = st.text_input("Where")
            note  = st.text_area("Notes")
            ok = st.form_submit_button("Add")
        if ok and title.strip():
            append_jsonl(SUBMISSIONS, {
                "type":"Upcoming","when":when.strip(),"title":title.strip(),"where":where.strip(),
                "note":note.strip(),"by":st.session_state.username,
                "ts":datetime.datetime.utcnow().isoformat()+"Z"
            })
            st.success("Added! It will appear in the dataset.")

def page_contribute():
    page_header("Contribute", "Proverbs • Recipes • Slang")
    with st.form("contrib_form"):
        t = st.selectbox("Type", ["Proverb","Family Recipe","Meme Caption","Slang"])
        lang = st.text_input("Language / Dialect (e.g., Telugu, Dakhini Urdu)")
        region = st.text_input("Region / District / City")
        title = st.text_input("Title (short)")
        text  = st.text_area("Your text (full content)")
        username = st.text_input("Your name (optional)", value=st.session_state.username or "")
        agree = st.checkbox("I agree to open-source my text under CC BY 4.0 license.", value=True)
        go = st.form_submit_button("Save")
    if go:
        if not text.strip() or not lang.strip(): st.error("Language and text are required.")
        elif not agree: st.error("Please accept the open-source license to submit.")
        else:
            st.session_state.username = (username or "").strip()
            append_jsonl(SUBMISSIONS, {
                "type":t,"language":lang.strip(),"region":region.strip(),
                "title":title.strip(),"text":text.strip(),"username":(username or "").strip(),
                "ts":datetime.datetime.utcnow().isoformat()+"Z",
            })
            st.success("Saved! 🙌")

def page_about():
    page_header("About / Team")
    st.write("BhashaSanskriti — AP & TS Culture Explorer.")
    st.write("Team: add names & roles here.")
    st.write("Contact: support@bhashasanskriti.com")

# ---------- App flow ----------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    auth_screen()
else:
    clear_background()
    nav = dashboard_sidebar()
    if nav.startswith("🏠"): page_home()
    elif nav.startswith("🗺️"): page_explore()
    elif nav.startswith("🧠"): page_assist()
    elif nav.startswith("📖"): page_learn()
    elif nav.startswith("✍️"): page_contribute()
    elif nav.startswith("👥"): page_about()
