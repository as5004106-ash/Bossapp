# app.py
import streamlit as st
import pandas as pd
import math

CSV_PATH = "C:/Users/as500/OneDrive/Desktop/youtube data/Boss_Statss.csv"
NEG_COLS = ["Standard", "Slash", "Strike", "Pierce", "Magic", "Holy", "Fire", "Lightning"]


@st.cache_data
def load_df(path):
    return pd.read_csv(path)

df = load_df(CSV_PATH)


st.markdown(
    """
    <style>
    /* --- Boss Dropdown (clean border + no glowing stick) --- */
    div[data-baseweb="select"] {
        background-color: #1e1e1e !important;
        color: #f5f5f5 !important;
        border: 2px solid #c9aa71 !important;  /* golden border */
        border-radius: 6px !important;
    }
    div[data-baseweb="select"]:focus-within {
        border-color: #e5c07b !important;
        box-shadow: 0 0 5px #e5c07b !important;
    }
    div[data-baseweb="select"] input {
        caret-color: transparent !important; /* remove glowing cursor */
    }

    /* --- Fix Multi-select Tags (damage types) --- */
    div[data-baseweb="tag"] {
        background-color: #2a2a2a !important;  /* dark pill background */
        border: 1px solid #c9aa71 !important;  /* golden border */
        border-radius: 6px !important;
        padding: 2px 6px !important;
    }
    div[data-baseweb="tag"] span {
        color: #f0d98c !important;  /* golden text */
        font-weight: 600 !important;
    }
    div[data-baseweb="tag"] svg {
        fill: #f0d98c !important; /* golden X instead of red */
    }

    /* --- Remove red highlight on active/focused pills --- */
    div[data-baseweb="tag"]:focus-within {
        background-color: #3a3a3a !important;
        border-color: #e5c07b !important;
        box-shadow: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)



def apply_defense(damage, defense):
    if defense <= 0:
        return damage
    return damage * (damage / (damage + defense))

def vitality_ledger_page():
    st.header("Vitality Ledger")
    st.write("Calculate effective HP & estimated hits to kill given your AR split.")

    boss_name = st.selectbox("Choose boss", sorted(df["Boss Name"].unique()))
    r = df[df["Boss Name"] == boss_name].iloc[0]
    boss_hp = float(r["Health"])
    boss_def = float(r.get("Defense", 0.0))

    st.markdown(f"**Boss HP:** {boss_hp:.0f} — **Defense:** {boss_def:.1f}")

    types = st.multiselect("Select damage types in your build", NEG_COLS, default=["Standard"])
    ar_inputs = {}
    cols = st.columns(max(1, len(types)))
    for i, t in enumerate(types):
        with cols[i]:
            ar = st.number_input(f"{t} AR", min_value=0.0, value=0.0, step=1.0, key=f"ar_{t}")
            ar_inputs[t] = float(ar)

    # calculate only if any AR > 0
    if any(v > 0 for v in ar_inputs.values()):
        total_final = 0.0
        breakdown = []
        for t, ar in ar_inputs.items():
            neg = float(r[t]) if t in r and not pd.isna(r[t]) else 0.0
            after_def = apply_defense(ar, boss_def)
            final = after_def * (1 - neg/100.0)
            breakdown.append((t, ar, round(after_def,2), round(neg,2), round(final,2)))
            total_final += final

        hits_needed = math.inf if total_final <= 0 else boss_hp / total_final
        st.subheader("Results")
        st.write(f"Total effective damage per hit: **{total_final:.2f}**")
        st.write(f"Estimated hits to defeat boss: **{hits_needed:.1f}**")

        df_break = pd.DataFrame(breakdown, columns=["Damage Type","Raw AR","After Defense","Negation %","Final Contribution"])
        st.dataframe(df_break, use_container_width=True)
    else:
        st.info("Enter AR values (>0) for at least one damage type to calculate.")

def resistance_page():
    st.header("Status Resistance (Afflictions)")
    boss_name = st.selectbox("Choose boss for status analysis", sorted(df["Boss Name"].unique()), key="res_boss")
    r = df[df["Boss Name"] == boss_name].iloc[0]
    status_groups = {
        "Poison": ["Poison 1","Poison 2","Poison 3","Poison 4"],
        "Rot": ["Rot 1","Rot 2","Rot 3","Rot 4"],
        "Bleed": ["Bleed 1","Bleed 2","Bleed 3","Bleed 4"],
        "Frost": ["Frost 1","Frost 2","Frost 3","Frost 4"],
        "Sleep": ["Sleep 1","Sleep 2","Sleep 3","Sleep 4"],
        "Madness": ["Madness 1","Madness 2","Madness 3","Madness 4"]
    }
    status = st.selectbox("Select status to evaluate", [""] + list(status_groups.keys()))
    if status:
        buildup = st.number_input(f"Enter {status} buildup per hit", min_value=0.0, value=0.0, step=1.0)
        cols = status_groups[status]
        resistances = [float(r[c]) for c in cols if c in r and not pd.isna(r[c])]
        if not resistances:
            st.write("No data for this status on this boss.")
        else:
            from math import ceil
            hits = []
            for val in resistances:
                if val >= 9999:
                    hits.append("Immune")
                elif buildup <= 0:
                    hits.append(math.inf)
                else:
                    hits.append(ceil(val / buildup))
            st.write("Resistances:", resistances)
            st.write("Estimated hits to proc each stage:", hits)
            # verdict
            numeric_hits = [h for h in hits if isinstance(h, int)]
            if not numeric_hits:
                st.write("Verdict: Ineffective or data missing.")
            else:
                m = min(numeric_hits)
                if m <= 6: verdict = "Highly effective"
                elif m <= 10: verdict = "Effective"
                elif m <= 14: verdict = "Barely effective"
                else: verdict = "Not effective"
                st.write("Verdict:", verdict)

def elemental_page():
    st.header("Elemental Matchup")
    boss_name = st.selectbox("Choose boss for elemental matchup", sorted(df["Boss Name"].unique()), key="elem_boss")
    r = df[df["Boss Name"] == boss_name].iloc[0]
    neg_map = {}
    immune = []
    for col in NEG_COLS:
        if col in r and not pd.isna(r[col]):
            val = float(r[col])
            if val >= 9999:
                immune.append(col)
            else:
                neg_map[col] = val
    if neg_map:
        min_val = min(neg_map.values()); max_val = max(neg_map.values())
        weakest = [k for k,v in neg_map.items() if v==min_val]
        strongest = [k for k,v in neg_map.items() if v==max_val]
    else:
        weakest = strongest = []
    st.write("Weakest to:", weakest)
    st.write("Strongest against:", strongest)
    if immune: st.write("Immune to:", immune)

# ----------------- Navigation -----------------
st.sidebar.title("Codex Navigation")
page = st.sidebar.selectbox("Choose path", ["Home", "Vitality Ledger", "Status Resistance", "Elemental Matchup"])

if page == "Home":
    st.title("Elden Ring Boss Analysis Codex")
    st.write("Home: read the intro and choose a page from the sidebar.")
    st.markdown(
    """
    ---
    ## Welcome, Tarnished
    This codex is not merely a tool, but a mirror into the hidden mechanics that govern the mightiest foes of the Lands Between.  
    Each page of this archive offers a different lens — health, resistances, elemental vulnerabilities, and status afflictions — to prepare you for battle against gods, demigods, and horrors alike.  

    Whether you seek only knowledge, or the path to victory, the choice is yours.  

    ---
    ## The Vitality Ledger
    A chronicle of endurance.  
    Here you may enter your own armament’s strength, and learn the **true effective health** of a chosen foe.  
    It reveals how many strikes, imbued with your power, must be delivered before even the strongest shall fall.  
    In this way, the Ledger lays bare the disparity between mere numbers and the harsh reality of combat.  

    ---
    ## The Resistance Table
    A record of hidden defenses.  
    Every foe carries unseen bulwarks against status ailments — poison, rot, frost, bleed, sleep, and worse.  
    Within this table, the resistances are unveiled. By comparing your chosen buildup against their thresholds, you shall know whether your affliction may take hold... or whether such efforts are futile.  

    ---
    ## The Elemental Codex
    An accounting of affinities.  
    Demigods and monstrosities alike are not equally bound to flame, lightning, holy radiance, or the chill of frost.  
    The Codex reveals which element pierces their form most effectively, and which they repel with unyielding force.  
    It is said that even the mightiest fall swiftly when struck by their truest weakness.  

    ---
    ## The Affliction Records
    The most esoteric of archives.  
    This section gathers together the tale of a foe’s greatest vulnerabilities and their most guarded immunities.  
    Here you will learn what status ailments may swiftly topple them, and which they endure beyond mortal comprehension.  
    Many who misjudge this balance have perished before their quarry ever faltered.  

    ---
    ## How to Proceed
    Use the sidebar to traverse these archives.  
    Each page is a path, each path a form of preparation.  
    Know that the Codex is not a prophecy, but a guide — and even armed with knowledge, you must still prove yourself in battle.  
    """
)
elif page == "Vitality Ledger":
    vitality_ledger_page()
elif page == "Status Resistance":
    resistance_page()
elif page == "Elemental Matchup":
    elemental_page()
