import os, random, re
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Frozen Game", page_icon="⚔️", layout="wide",
                   initial_sidebar_state="collapsed")

GROUP = {"IRON": "LOW", "BRONZE": "LOW", "SILVER": "LOW",
         "GOLD": "MID", "PLATINUM": "MID", "EMERALD": "MID",
         "DIAMOND": "HIGH", "MASTER": "HIGH", "GRANDMASTER": "HIGH",
         "CHALLENGER": "HIGH"}
TOL = 4                      # game-length guess counts if within +-4 minutes
MAX_LEN = 60                 # slider upper limit
ROLES = ["Top", "Jungle", "Mid", "ADC", "Support"]
BLUE, RED, GOLD = "#2db4e8", "#e5485d", "#c8aa6e"

ICON_FIX = {"FiddleSticks": "Fiddlesticks"}
DISPLAY = {"MonkeyKing": "Wukong", "KSante": "K'Sante", "Chogath": "Cho'Gath",
           "Khazix": "Kha'Zix", "Kaisa": "Kai'Sa", "Velkoz": "Vel'Koz",
           "KogMaw": "Kog'Maw", "RekSai": "Rek'Sai", "Belveth": "Bel'Veth",
           "Leblanc": "LeBlanc", "DrMundo": "Dr. Mundo", "JarvanIV": "Jarvan IV",
           "Nunu": "Nunu & Willump", "RenataGlasc": "Renata Glasc",
           "FiddleSticks": "Fiddlesticks"}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&display=swap');
#MainMenu, footer, header {visibility:hidden}
.stApp{background:radial-gradient(1200px 500px at 50% -10%,#14213d 0%,#0a0e1a 60%);
font-family:'Inter',sans-serif}
.block-container{padding-top:1.5rem;max-width:1250px}
h1,h2,h3,h4,.brand{font-family:'Cinzel',serif!important}
.hero{display:flex;justify-content:space-between;align-items:center;
padding:18px 26px;border:1px solid #c8aa6e55;border-radius:6px;
background:linear-gradient(90deg,#0f1b3d,#0a0e1a 55%,#3a1215);margin-bottom:14px}
.brand{font-size:2rem;color:#c8aa6e;letter-spacing:4px;margin:0}
.sub{color:#94a3b8;font-size:.85rem;margin-top:2px;letter-spacing:1px}
.strip{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.stat{background:#0f1626;border:1px solid #c8aa6e33;border-radius:6px;
padding:10px;text-align:center}
.stat b{display:block;font-family:'Cinzel',serif;font-size:1.6rem;color:#c8aa6e}
.stat span{font-size:.7rem;color:#8b97ab;letter-spacing:2px}
.panel{background:#0f1626;border:1px solid #ffffff10;border-radius:6px;
padding:14px;margin-bottom:12px}
.sect{font-family:'Cinzel',serif;color:#c8aa6e;letter-spacing:3px;font-size:.95rem;
margin:18px 0 8px;border-bottom:1px solid #c8aa6e33;padding-bottom:6px}
.barlabel{display:flex;justify-content:space-between;font-size:.85rem;color:#cbd5e1}
.bar{display:flex;height:10px;border-radius:5px;overflow:hidden;margin-top:8px}
.bar div{height:100%}
.tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin-bottom:12px}
.tiles.five{grid-template-columns:repeat(5,1fr)}
.tiles.four{grid-template-columns:repeat(4,1fr)}
.tile{background:#0f1626;border:1px solid #c8aa6e33;border-radius:6px;
padding:10px 6px;text-align:center}
.tile-label{font-size:.7rem;color:#8b97ab;letter-spacing:1.5px;text-transform:uppercase}
.tile-val{font-family:'Cinzel',serif;font-size:1.5rem;margin-top:4px;color:#e2e8f0}
.tile-val .dash{color:#475569;margin:0 8px}
.bl{color:#2db4e8}.rd{color:#e5485d}
.dim{opacity:.45}
.note{color:#8b97ab;font-size:.8rem;margin:-4px 0 10px}

/* ---------- scoreboard ---------- */
.tb{background:#0b111c;border:1px solid #ffffff12;border-radius:4px;
margin-bottom:16px;overflow-x:auto}
.tb-in{min-width:780px}
.tb-head,.tr{display:grid;align-items:center;
grid-template-columns:56px minmax(240px,1fr) 150px 110px 150px 100px}
.tb-head{padding:10px 0 10px 4px;color:#8b97ab;font-size:.7rem;letter-spacing:1.5px;
text-transform:uppercase;text-align:center}
.tb-title{grid-column:1 / 3;display:flex;align-items:center;gap:14px;
text-align:left;padding-left:12px;font-family:'Cinzel',serif;font-size:1.25rem;
letter-spacing:2px;color:#e2e8f0;text-transform:none}
.tb-title i{color:#475569;font-style:normal;font-size:.7rem}
.tb-title b{font-weight:700}
.tb-title span{font-size:1rem;letter-spacing:1px;color:#cbd5e1}
.coin{display:inline-block;width:12px;height:12px;border-radius:50%;
background:#e0b94f;margin-right:7px;vertical-align:-1px}
.tr{position:relative;height:58px;margin:2px 0;border-left:4px solid #475569;
background:#111a29;overflow:hidden}
.tr .art{position:absolute;left:56px;top:0;height:100%;width:min(460px,58%);
object-fit:cover;object-position:50% 18%;opacity:.9;
-webkit-mask-image:linear-gradient(90deg,#000 35%,transparent 100%);
mask-image:linear-gradient(90deg,#000 35%,transparent 100%)}
.tr > div{position:relative;z-index:1}
.lvl{font-family:'Cinzel',serif;font-weight:700;font-size:1.55rem;color:#f1efe7;
text-align:center;text-shadow:0 1px 4px #000}
.nm{padding-left:150px;line-height:1.25}
.nm b{display:block;font-size:.98rem;color:#fff;text-shadow:0 1px 4px #000}
.nm small{color:#c3cad6;font-size:.78rem;text-shadow:0 1px 3px #000}
.cell{text-align:center;line-height:1.3}
.cell b{display:block;font-size:.95rem;color:#e8ebf2;font-weight:600}
.cell small{color:#8b97ab;font-size:.76rem}
.meter{display:block;height:4px;background:#2a3344;border-radius:2px;margin:3px 22px 2px}
.meter i{display:block;height:100%;background:#d3d9e6;border-radius:2px}

.rev{background:#0f1626;border:1px solid #c8aa6e33;border-top:3px solid #c8aa6e;
border-radius:6px;padding:14px;color:#e2e8f0}
.rev h4{margin:0 0 8px;color:#c8aa6e;letter-spacing:2px;font-size:.95rem}
.rev p{margin:4px 0;font-size:.92rem}
.real{color:#c8aa6e;font-weight:600}
div.stButton>button{border-radius:4px;letter-spacing:1.5px;font-weight:600}
div.stButton>button[kind="primary"]{background:linear-gradient(180deg,#c8aa6e,#a08040);
color:#0a0e1a;border:none}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- data ----------
@st.cache_data
def get_version():
    try:
        url = "https://ddragon.leagueoflegends.com/api/versions.json"
        return requests.get(url, timeout=5).json()[0]
    except Exception:
        return "14.24.1"


@st.cache_resource
def load_all():
    df = pd.read_csv("lol_snapshots.csv").drop_duplicates(["matchId", "minute"])
    minutes = {mid: g["minute"].astype(int).tolist() for mid, g in df.groupby("matchId")}
    return df.set_index(["matchId", "minute"]).sort_index(), minutes


if not os.path.exists("lol_snapshots.csv"):
    st.error("lol_snapshots.csv not found. Run the collect_snapshots cell first.")
    st.stop()

DATA, MINUTES = load_all()
MATCH_IDS = list(MINUTES)
VER = get_version()

ss = st.session_state
for key in ("score", "rounds", "streak", "best", "nonce"):
    ss.setdefault(key, 0)
ss.setdefault("locked", False)
ss.setdefault("hint", False)


def new_round():
    mid = random.choice(MATCH_IDS)
    ss.mid = mid
    ss.minute = int(random.choice(MINUTES[mid]))      # random frozen minute (10-30)
    ss.locked = False
    ss.hint = False
    ss.nonce += 1


if "mid" not in ss:
    new_round()

with st.sidebar:
    st.markdown("### How to play")
    st.markdown("1. Read the board at a random minute (10-30)\n"
                "2. Predict the winner, game length and lobby rank\n3. Lock in\n\n"
                "**1 point each:** winner, length (±4 min), rank group.\n\n"
                "**Hints** cost 1 point. They describe the rest of the game, "
                "both teams combined, so they never say who wins.")
    if st.button("Reset score"):
        for key in ("score", "rounds", "streak", "best"):
            ss[key] = 0


# ---------- helpers ----------
def icon_name(champ):
    return ICON_FIX.get(champ, champ)


def splash(champ):
    return f"https://ddragon.leagueoflegends.com/cdn/img/champion/centered/{icon_name(champ)}_0.jpg"


def pretty(champ):
    if champ in DISPLAY:
        return DISPLAY[champ]
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", champ)


def gold_bar(row):
    b, r = int(row["blueGold"]), int(row["redGold"])
    share = b / (b + r) * 100
    who = "Blue" if b >= r else "Red"
    return ('<div class="panel"><div class="barlabel">'
            f'<b style="color:{BLUE}">{b:,}</b>'
            f'<span>TEAM GOLD · {who} leads by {abs(b - r):,}</span>'
            f'<b style="color:{RED}">{r:,}</b></div>'
            f'<div class="bar"><div style="width:{share:.1f}%;'
            f'background:{BLUE}"></div><div style="width:{100 - share:.1f}%;'
            f'background:{RED}"></div></div></div>')


def pair(b, r):
    cb = "" if b >= r else " dim"
    cr = "" if r >= b else " dim"
    return (f'<span class="bl{cb}">{b}</span><span class="dash">–</span>'
            f'<span class="rd{cr}">{r}</span>')


def objectives(row):
    items = [("⚔️", "Kills", "Kills"), ("🏰", "Towers", "Towers"),
             ("🐉", "Dragons", "Dragons"), ("🪲", "Void Grubs", "Grubs"),
             ("👁️", "Rift Herald", "Heralds"), ("👹", "Barons", "Barons")]
    h = '<div class="tiles">'
    for ic, label, key in items:
        b, r = int(row["blue" + key]), int(row["red" + key])
        h += (f'<div class="tile"><div class="tile-label">{ic} {label}</div>'
              f'<div class="tile-val">{pair(b, r)}</div></div>')
    return h + "</div>"


def scoreboard(row, team, minute):
    color = BLUE if team == "blue" else RED
    title = "BLUE TEAM" if team == "blue" else "RED TEAM"
    ids = range(1, 6) if team == "blue" else range(6, 11)
    tk = sum(int(row[f"p{p}_k"]) for p in ids)
    td = sum(int(row[f"p{p}_d"]) for p in ids)
    ta = sum(int(row[f"p{p}_a"]) for p in ids)
    tg = sum(int(row[f"p{p}_gold"]) for p in ids)
    tv = sum(int(row[f"p{p}_wards"]) + int(row[f"p{p}_wardKills"]) for p in ids)
    max_gold = max(int(row[f"p{p}_gold"]) for p in range(1, 11))

    h = ('<div class="tb"><div class="tb-in"><div class="tb-head">'
         f'<div class="tb-title"><b style="color:{color}">{title}</b><i>◆</i>'
         f'<span>⚔ {tk} / {td} / {ta}</span><i>◆</i>'
         f'<span><em class="coin"></em>{tg:,}</span><i>◆</i><span>👁 {tv}</span></div>'
         '<div>K / D / A</div><div>CS</div><div>Gold</div><div>Vision</div></div>')
    for pid in ids:
        champ = row[f"p{pid}_champ"]
        k, d, a = int(row[f"p{pid}_k"]), int(row[f"p{pid}_d"]), int(row[f"p{pid}_a"])
        cs, gold = int(row[f"p{pid}_cs"]), int(row[f"p{pid}_gold"])
        lv = int(row[f"p{pid}_level"])
        wards, wk = int(row[f"p{pid}_wards"]), int(row[f"p{pid}_wardKills"])
        vis = wards + wk
        kda = (k + a) / max(d, 1)
        h += (f'<div class="tr" style="border-left-color:{color}">'
              f'<img class="art" alt="" src="{splash(champ)}">'
              f'<div class="lvl">{lv}</div>'
              f'<div class="nm"><b>{pretty(champ)}</b><small>{ROLES[(pid - 1) % 5]}</small></div>'
              f'<div class="cell"><b>{k} / {d} / {a}</b><small>{kda:.1f} KDA</small></div>'
              f'<div class="cell"><b>{cs}</b><small>{cs / minute:.1f} / min</small></div>'
              f'<div class="cell"><b>{gold:,}</b>'
              f'<span class="meter"><i style="width:{gold / max_gold * 100:.0f}%"></i></span>'
              f'<small>{gold / minute:.0f} / min</small></div>'
              f'<div class="cell"><b>{vis}</b><small>{wards} placed · {wk} cleared</small></div></div>')
    return h + "</div></div>"


def hints_html(row):
    """Hints about the REST of the game, both teams combined: no winner information."""
    tiles = [("Kills from here on", f'{int(row["hintKills"])}'),
             ("Towers falling from here on", f'{int(row["hintTowers"])}'),
             ("Barons slain from here on", f'{int(row["hintBarons"])}'),
             ("Gold lead changes hands", f'{int(row["hintLeadChanges"])}×'),
             ("Biggest gold lead (either team)", f'{int(row["hintPeakLead"]):,}')]
    h = '<div class="tiles five">'
    for label, val in tiles:
        h += (f'<div class="tile"><div class="tile-label">{label}</div>'
              f'<div class="tile-val">{val}</div></div>')
    return (h + '</div><div class="note">Both teams combined, counted after the frozen '
            'minute. These show how the rest of the game plays out, not who wins.</div>')


def final_html(row):
    team = str(row["soulTeam"])
    soul_type = "" if pd.isna(row["soulType"]) else str(row["soulType"])
    if team == "None":
        soul = '<span style="color:#8b97ab">No soul</span>'
    else:
        c = BLUE if team == "Blue" else RED
        soul = f'<span style="color:{c}">{team}</span>'
        if soul_type:
            soul += f' <small style="color:#8b97ab">{soul_type}</small>'
    return ('<div class="tiles four">'
            '<div class="tile"><div class="tile-label">Dragon soul</div>'
            f'<div class="tile-val" style="font-size:1.2rem">{soul}</div></div>'
            '<div class="tile"><div class="tile-label">Final barons</div>'
            f'<div class="tile-val">{pair(int(row["blueFinalBarons"]), int(row["redFinalBarons"]))}</div></div>'
            '<div class="tile"><div class="tile-label">Final towers</div>'
            f'<div class="tile-val">{pair(int(row["blueFinalTowers"]), int(row["redFinalTowers"]))}</div></div>'
            '<div class="tile"><div class="tile-label">Final kills</div>'
            f'<div class="tile-val">{pair(int(row["blueFinalKills"]), int(row["redFinalKills"]))}</div></div>'
            '</div>')


# ---------- current round ----------
mid, minute = ss.mid, ss.minute
row = DATA.loc[(mid, minute)]
true_winner = "Blue" if row["blueWins"] == 1 else "Red"
true_group = GROUP.get(str(row["rank"]), "HIGH")
real_len = float(row["gameDurationMin"])
true_len = min(real_len, MAX_LEN)

# ---------- header ----------
avg = ss.score / ss.rounds if ss.rounds else 0
st.markdown(f'<div class="hero"><div><p class="brand">MINUTE {minute}</p>'
            '<div class="sub">A REAL RANKED GAME, FROZEN. PREDICT HOW IT ENDS.'
            '</div></div></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="strip">'
    f'<div class="stat"><b>{ss.rounds}</b><span>ROUNDS</span></div>'
    f'<div class="stat"><b>{ss.score}</b><span>SCORE</span></div>'
    f'<div class="stat"><b>{avg:.1f}</b><span>AVG / ROUND</span></div>'
    f'<div class="stat"><b>{ss.streak}</b><span>STREAK (BEST {ss.best})</span></div>'
    '</div>', unsafe_allow_html=True)

# ---------- board ----------
st.markdown(gold_bar(row), unsafe_allow_html=True)
st.markdown(f'<div class="sect">OBJECTIVES AT MINUTE {minute}</div>', unsafe_allow_html=True)
st.markdown(objectives(row), unsafe_allow_html=True)
st.markdown('<div class="sect">SCOREBOARD</div>', unsafe_allow_html=True)
st.markdown(scoreboard(row, "blue", minute), unsafe_allow_html=True)
st.markdown(scoreboard(row, "red", minute), unsafe_allow_html=True)

# ---------- prediction ----------
st.markdown('<div class="sect">YOUR PREDICTION</div>', unsafe_allow_html=True)
n = ss.nonce
g1, g2, g3 = st.columns(3)
with g1:
    my_winner = st.radio("Who wins?", ["Blue", "Red"], horizontal=True,
                         key=f"w{n}", disabled=ss.locked)
with g2:
    my_len = st.slider("Game ends at minute", minute + 1, MAX_LEN,
                       min(minute + 10, MAX_LEN), key=f"l{n}", disabled=ss.locked)
with g3:
    my_group = st.radio("Lobby rank", ["LOW", "MID", "HIGH"], horizontal=True,
                        key=f"r{n}", disabled=ss.locked)
st.caption("LOW = Iron–Silver · MID = Gold–Emerald · HIGH = Diamond+")

if not ss.locked:
    if not ss.hint:
        if st.button("💡 REVEAL HINTS (−1 POINT)", use_container_width=True):
            ss.hint = True
            st.rerun()
    else:
        st.markdown('<div class="sect">HINTS FROM LATER IN THE GAME</div>',
                    unsafe_allow_html=True)
        st.markdown(hints_html(row), unsafe_allow_html=True)

    if st.button("LOCK IN MY GUESS", type="primary", use_container_width=True):
        wok = my_winner == true_winner
        lok = abs(my_len - true_len) <= TOL
        gok = my_group == true_group
        pts = int(wok) + int(lok) + int(gok)
        if ss.hint:
            pts = max(0, pts - 1)
        ss.result = dict(w=my_winner, l=my_len, g=my_group, pts=pts,
                         ok=(wok, lok, gok), hint=ss.hint)
        ss.score += pts
        ss.rounds += 1
        ss.streak = ss.streak + 1 if pts >= 2 else 0
        ss.best = max(ss.best, ss.streak)
        ss.locked = True
        st.rerun()
else:
    res = ss.result
    wok, lok, gok = res["ok"]

    def mark(ok):
        return "✅" if ok else "❌"

    st.markdown('<div class="sect">RESULT</div>', unsafe_allow_html=True)
    r1, r2, r3 = st.columns(3)
    r1.markdown(
        '<div class="rev"><h4>WINNER</h4>'
        f'<p>You: {res["w"]} {mark(wok)}</p>'
        f'<p class="real">Real: {true_winner}</p></div>',
        unsafe_allow_html=True)
    r2.markdown(
        '<div class="rev"><h4>GAME LENGTH</h4>'
        f'<p>You: {res["l"]} min {mark(lok)}</p>'
        f'<p class="real">Real: {real_len:.0f} min</p></div>',
        unsafe_allow_html=True)
    r3.markdown(
        '<div class="rev"><h4>LOBBY RANK</h4>'
        f'<p>You: {res["g"]} {mark(gok)}</p>'
        f'<p class="real">Real: {true_group} ({str(row["rank"]).title()})</p></div>',
        unsafe_allow_html=True)
    note = " (hint penalty applied)" if res["hint"] else ""
    st.success(f"You scored {res['pts']} / 3 this round{note}")
    st.markdown('<div class="sect">HOW THE GAME UNFOLDED</div>', unsafe_allow_html=True)
    st.markdown(final_html(row), unsafe_allow_html=True)
    if st.button("NEXT MATCH", type="primary", use_container_width=True):
        new_round()
        st.rerun()
