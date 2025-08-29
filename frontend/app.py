import streamlit as st
import json, os, datetime, hashlib, uuid
from pathlib import Path
from PIL import Image
import pandas as pd

APP_TITLE = "BhashaSanskriti — AP & TS Culture Explorer"
st.set_page_config(page_title=APP_TITLE, layout="wide")

# ---------- Paths ----------
ROOT = Path(__file__).parent
DATA_DIR = ROOT / "backend" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
SUBMISSIONS     = DATA_DIR / "submissions.jsonl"
USERS_JSON      = DATA_DIR / "users.json"
TOKENS_JSON     = DATA_DIR / "auth_tokens.json"  # for "Remember me" login via URL token
DISTRICTS_JSON  = DATA_DIR / "districts_ap_ts.json"

# ---------- Logo (optional) ----------
CANDIDATE_LOGOS = [ROOT / "assets" / "logo.png", ROOT / "frontend" / "assets" / "logo.png"]
LOGO = None
for p in CANDIDATE_LOGOS:
    if p.exists():
        try:
            Image.open(p)
            LOGO = p
            break
        except Exception:
            pass

# ---------- Safe JSON helpers ----------
def read_json(path: Path, default):
    try:
        if not path.exists():
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def append_jsonl(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def read_jsonl(path: Path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

# ---------- Auth helpers ----------
def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def load_users() -> dict:
    return read_json(USERS_JSON, {"users": []})

def save_users(data: dict):
    write_json(USERS_JSON, data)

def user_exists(username: str) -> bool:
    data = load_users()
    return any(u.get("username","").lower() == username.lower() for u in data.get("users", []))

def check_credentials(username: str, password: str) -> bool:
    data = load_users()
    for u in data.get("users", []):
        if u.get("username","").lower() == username.lower() and u.get("password_hash") == _hash(password):
            return True
    return False

def create_user(username: str, password: str, email: str = "") -> str | None:
    if not username or not password:
        return "Username and password are required."
    if user_exists(username):
        return "That username is already taken."
    data = load_users()
    data.setdefault("users", []).append({
        "username": username,
        "password_hash": _hash(password),
        "email": email,
        "created_at": datetime.datetime.utcnow().isoformat() + "Z",
    })
    save_users(data)
    return None

# ---------- Remember-me token helpers (URL-based) ----------
def load_tokens() -> dict:
    return read_json(TOKENS_JSON, {"tokens": {}})

def save_tokens(tokens: dict):
    write_json(TOKENS_JSON, tokens)

def create_token(username: str) -> str:
    tokens = load_tokens()
    token = uuid.uuid4().hex
    tokens.setdefault("tokens", {})[token] = {
        "username": username,
        "created_at": datetime.datetime.utcnow().isoformat() + "Z"
    }
    save_tokens(tokens)
    return token

def get_username_from_token(token: str) -> str | None:
    tokens = load_tokens().get("tokens", {})
    item = tokens.get(token)
    return item["username"] if item else None

# ---------- Full districts dataset (59) with places & recipes fields ----------
DEFAULT_DISTRICTS = [
    # --- TELANGANA (33) ---
    {"state":"Telangana","district":"Adilabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Bhadradri Kothagudem","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Hanumakonda","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Hyderabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Jagtial","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Jangaon","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Jayashankar Bhupalapally","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Jogulamba Gadwal","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Kamareddy","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Karimnagar","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Khammam","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Komaram Bheem Asifabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Mahabubabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Mahabubnagar","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Mancherial","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Medak","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Medchal–Malkajgiri","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Mulugu","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Nagarkurnool","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Nalgonda","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Narayanpet","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Nirmal","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Nizamabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Peddapalli","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Rajanna Sircilla","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Rangareddy","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Sangareddy","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Siddipet","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Suryapet","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Vikarabad","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Wanaparthy","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Warangal","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Telangana","district":"Yadadri Bhuvanagiri","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},

    # --- ANDHRA PRADESH (26) ---
    {"state":"Andhra Pradesh","district":"Alluri Sitarama Raju","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Anakapalli","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Annamayya","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Anantapuramu","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Bapatla","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Chittoor","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Dr. B.R. Ambedkar Konaseema","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"East Godavari","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Eluru","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Guntur","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Kakinada","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Krishna","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Kurnool","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Nandyal","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"NTR","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Palnadu","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Parvathipuram Manyam","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Prakasam","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Sri Potti Sriramulu Nellore","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Sri Sathya Sai","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Srikakulam","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Tirupati","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Visakhapatnam","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"Vizianagaram","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"West Godavari","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
    {"state":"Andhra Pradesh","district":"YSR Kadapa","traditions":[],"famous_foods":[],"culture_notes":"","slang_examples":[],"places":[],"recipes":[]},
]

def ensure_full_districts_file():
    """Guarantee the file exists and has all 59 districts with the new fields."""
    data = read_json(DISTRICTS_JSON, {"districts": []})
    rows = data.get("districts", [])
    # If missing or short, overwrite with the full default
    if len(rows) < 59:
        write_json(DISTRICTS_JSON, {"districts": DEFAULT_DISTRICTS})

# ---------- Session defaults ----------
if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "username"  not in st.session_state: st.session_state.username  = ""
if "chat"      not in st.session_state: st.session_state.chat      = []

# ---------- Auto-login via URL token (Remember me) ----------
# If ?token=abcd123 is in URL and valid, auto login.
qp = st.query_params
if not st.session_state.logged_in and "token" in qp:
    u = get_username_from_token(qp.get("token"))
    if u:
        st.session_state.logged_in = True
        st.session_state.username = u

# ---------- Auth UI ----------
def auth_screen():
    st.title("BhashaSanskriti — Login / Signup")
    st.caption("Users & tokens are saved here:")
    st.code(f"Users file: {USERS_JSON}\nTokens file: {TOKENS_JSON}", language="text")

    colA, colB = st.columns([1, 1], gap="large")

    with colA:
        st.subheader("Login")
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        remember   = st.checkbox("Remember me (create login link)", value=False, key="remember_me")
        if st.button("Log in", type="primary"):
            if check_credentials(login_user.strip(), login_pass.strip()):
                st.session_state.logged_in = True
                st.session_state.username = login_user.strip()
                st.success("Logged in successfully.")

                # Remember me: create token & show/login via URL param
                if remember:
                    token = create_token(st.session_state.username)
                    st.query_params["token"] = token  # sets token in URL
                    st.info("Bookmark this page to stay logged in automatically next time.")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with colB:
        st.subheader("Sign up")
        su_user = st.text_input("New username", key="su_user")
        su_email = st.text_input("Email (optional)", key="su_email")
        su_pass = st.text_input("Password", type="password", key="su_pass")
        su_pass2 = st.text_input("Confirm password", type="password", key="su_pass2")
        if st.button("Create account"):
            if not su_user.strip() or not su_pass:
                st.error("Username and password are required.")
            elif su_pass != su_pass2:
                st.error("Passwords do not match.")
            else:
                err = create_user(su_user.strip(), su_pass, su_email.strip())
                if err:
                    st.error(err)
                else:
                    st.success("Account created. Please log in with your new credentials.")

# ---------- Sidebar ----------
def dashboard_sidebar():
    if LOGO: st.sidebar.image(str(LOGO), use_container_width=True)
    st.sidebar.title("Dashboard")
    st.sidebar.caption(f"Logged in as **{st.session_state.username}**")
    choice = st.sidebar.radio(
        "Navigate",
        ["Home", "Explore", "Assist", "Learn", "Contribute", "About/Team"],
        index=0,
    )
    if st.sidebar.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.chat = []
        # Remove token from URL if present
        if "token" in st.query_params:
            st.query_params.clear()  # clears all URL params
        st.success("Logged out.")
        st.rerun()
    return choice

# ---------- Pages ----------
def page_home():
    st.title("Welcome to BhashaSanskriti — AP & TS")
    st.markdown(
        """
        **About the app**

        This app focuses on **Telangana** and **Andhra Pradesh** — capturing **district-wise culture**, 
        **traditions**, **famous foods**, **famous places (temples/forts)**, **recipes**, and **sample slang**. 
        The goal is to **preserve and explore** living culture, and build an **open corpus** that future language tech can learn from.

        **What you can do**
        - 🗺️ Explore **every district** (AP & TS) with highlights: traditions, foods, culture notes, slang, places, recipes.
        - ✍️ Contribute **proverbs / recipes / slang** in your dialect.
        - 🤖 Use a **multilingual Assist** (tiny OSS LLM) for quick summaries/paraphrases/titles.

        **What you get**
        - A platform to celebrate and preserve local heritage
        - The ability to **download** collected text as open data (JSONL)
        - A simple, **low-bandwidth** and **offline-friendly** MVP
        """
    )
    st.info("Use the **Dashboard** on the left to open **Explore, Assist, Learn, Contribute**.")

def page_explore():
    ensure_full_districts_file()  # make sure we have all 59 with new fields
    st.header("Explore")

    # ---------- Tabs ----------
    tab1, tab2 = st.tabs(["📝 User Contributions", "🗺️ Districts (AP & TS)"])

    # ---------- Tab 1: Contributions ----------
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

        st.download_button(
            "Download JSONL (contributions)",
            data=open(SUBMISSIONS, "rb").read() if SUBMISSIONS.exists() else b"",
            file_name="submissions.jsonl"
        )

    # ---------- Tab 2: Districts ----------
    with tab2:
        data = read_json(DISTRICTS_JSON, {"districts": []})
        rows = data.get("districts", [])
        df = pd.DataFrame(rows)
        st.caption(f"Loaded districts: {len(df)}  •  Source file: {DISTRICTS_JSON}")

        if df.empty:
            st.warning("No district data found. (The app should have auto-created it.)")
            return

        col1, col2 = st.columns(2)
        with col1:
            state = st.selectbox("State", ["All", "Telangana", "Andhra Pradesh"], index=0)
        with col2:
            search = st.text_input("Search by district / food / tradition / slang / place / recipe")

        def keep(row):
            if state != "All" and row["state"] != state:
                return False
            blob = " ".join([
                str(row.get("district","")),
                " ".join(row.get("traditions",[]) or []),
                " ".join(row.get("famous_foods",[]) or []),
                str(row.get("culture_notes","")),
                " ".join(row.get("slang_examples",[]) or []),
                " ".join(row.get("places",[]) or []),
                " ".join(row.get("recipes",[]) or []),
            ]).lower()
            return (search.lower() in blob) if search else True

        filtered = df[df.apply(keep, axis=1)]
        st.caption(f"Showing {len(filtered)} of {len(df)} districts")

        for _, r in filtered.sort_values(["state","district"]).iterrows():
            with st.expander(f"{r['district']} — {r['state']}"):
                c1, c2 = st.columns([2,1])
                with c1:
                    st.markdown("**Traditions:**")
                    st.write(", ".join(r.get("traditions") or []) or "—")
                    st.markdown("**Famous foods:**")
                    st.write(", ".join(r.get("famous_foods") or []) or "—")
                    st.markdown("**Culture notes:**")
                    st.write(r.get("culture_notes") or "—")
                    st.markdown("**Famous places (temples/forts, etc.):**")
                    places = r.get("places") or []
                    st.write("\n".join([f"- {p}" for p in places]) or "—")
                    st.markdown("**Recipes (signature dishes):**")
                    recs = r.get("recipes") or []
                    st.write("\n".join([f"- {p}" for p in recs]) or "—")

                with c2:
                    st.markdown("**Sample slang:**")
                    slang = r.get("slang_examples") or []
                    st.write("\n".join([f"- {s}" for s in slang]) or "—")

                # Suggest addition/correction (records into JSONL corpus)
                with st.form(f"suggest_{r['state']}_{r['district']}"):
                    suggestion = st.text_area(
                        "Suggest addition/correction (traditions, foods, slang, places, recipes, notes)",
                        height=90
                    )
                    submitted = st.form_submit_button("Submit suggestion")
                    if submitted and suggestion.strip():
                        append_jsonl(SUBMISSIONS, {
                            "type": "DistrictSuggestion",
                            "state": r["state"],
                            "district": r["district"],
                            "suggestion": suggestion.strip(),
                            "by": st.session_state.username,
                            "ts": datetime.datetime.utcnow().isoformat() + "Z",
                        })
                        st.success("Thanks! Your suggestion was recorded.")

        st.download_button(
            "Download district dataset (JSON)",
            data=json.dumps(data, ensure_ascii=False, indent=2),
            file_name="districts_ap_ts.json"
        )

def page_assist():
    st.header("Assist — Multilingual (prototype)")
    st.caption("Tiny open-source model (default: t5-small) with graceful fallback.")
    try:
        from backend.utils.llm import get_llm_response
    except Exception:
        get_llm_response = None
        st.warning("LLM module not found. Using placeholder responses.")

    col1, col2 = st.columns([2, 1])
    with col1:
        user_lang = st.text_input("Language label (display only, e.g., Telugu / Dakhini)")
        msg = st.text_area("Paste text (e.g., proverb/recipe/slang) to summarize/paraphrase/title", height=120)
    with col2:
        intent = st.radio("Action", ["Summarize", "Paraphrase", "Title"], index=0)

    if st.button("Send", type="primary"):
        if msg.strip():
            st.session_state.chat.append(("you", msg))
            if get_llm_response:
                i = intent.lower()
                try:
                    reply = get_llm_response(msg, language=(user_lang or "en"), intent=i)  # type: ignore
                except Exception:
                    reply = f"[{(user_lang or 'en').upper()} assistant] (fallback due to error) {msg[:120]}"
            else:
                reply = f"[{(user_lang or 'en').upper()} assistant] You said: {msg}"
            st.session_state.chat.append(("ai", reply))

    for who, m in st.session_state.chat[-20:]:
        st.write(("🧑 " if who=="you" else "🤖 ") + m)

def page_learn():
    st.header("Learn")
    st.markdown(
        """
        **Focus**: Telangana & Andhra Pradesh  
        - Culture spans festivals like **Bonalu, Bathukamma, Brahmotsavam, Dasara**, and regional fairs.  
        - Food identities include **Gongura, Karam Dosa, Pesarattu, Ragi/Jonna rotte, Haleem, Biryani**.  
        - Slang varies by city/region (e.g., **Hyderabad Deccani** expressions).

        **How to contribute**
        - Add accurate district slang (short phrases), famous foods, places, and local traditions.
        - Provide brief explanations/contexts; avoid personal data.
        - Respect community guidelines and cultural sensitivity.
        """
    )

def page_contribute():
    st.header("Contribute (Proverbs / Recipes / Slang)")
    with st.form("contrib_form"):
        contrib_type = st.selectbox("Type", ["Proverb", "Family Recipe", "Meme Caption", "Slang"])
        language = st.text_input("Language / Dialect (e.g., Telugu, Dakhini Urdu, Santali)")
        region = st.text_input("Region / District / City")
        title = st.text_input("Title (short)")
        text = st.text_area("Your text (e.g., proverb, full recipe, or slang with meaning)")
        username = st.text_input("Your name (optional)", value=st.session_state.username or "")
        agree = st.checkbox("I agree to open-source my text under CC BY 4.0 license.", value=True)
        submitted = st.form_submit_button("Save")
    if submitted:
        if not text.strip() or not language.strip():
            st.error("Language and text are required.")
        elif not agree:
            st.error("Please accept the open-source license to submit.")
        else:
            st.session_state.username = (username or "").strip()
            record = {
                "type": contrib_type,
                "language": (language or "").strip(),
                "region": (region or "").strip(),
                "title": (title or "").strip(),
                "text": (text or "").strip(),
                "username": (username or "").strip(),
                "ts": datetime.datetime.utcnow().isoformat() + "Z",
            }
            append_jsonl(SUBMISSIONS, record)
            st.success("Saved! 🙌")

def page_about():
    st.header("About / Team")
    st.write("BhashaSanskriti — AP & TS Culture Explorer.")
    st.write("Team: add names & roles here.")
    st.write("Contact: support@bhashasanskriti.com")

# ---------- App flow ----------
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    auth_screen()
else:
    selection = dashboard_sidebar()
    if selection == "Home": page_home()
    elif selection == "Explore": page_explore()
    elif selection == "Assist": page_assist()
    elif selection == "Learn": page_learn()
    elif selection == "Contribute": page_contribute()
    elif selection == "About/Team": page_about()
