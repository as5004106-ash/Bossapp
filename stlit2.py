import streamlit as st
from vitality import vitality_ledger

# inside your app.py, near top
import streamlit as st

pages = ["Home","Vitality Ledger","Status Resistance","Elemental Matchup"]
if "page" not in st.session_state:
    st.session_state.page = "Home"

# buttons
for p in pages:
    if st.sidebar.button(p, key=f"btn_{p}"):
        st.session_state.page = p

page = st.session_state.page
# then run the page function based on `page`

st.sidebar.markdown("## Codex Navigation")  # big title

# Options
pages = ["Home", "Vitality Ledger", "Resistance Table", "Elemental Codex", "Affliction Records"]

# Create big clickable buttons instead of radio dots
page = None
for p in pages:
    if st.sidebar.button(p, use_container_width=True):
        page = p


if page is None:
    page = "Home"

# --- Page Content Handling ---


if page == "Home":
 st.title("Elden Ring Boss Analysis Codex")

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
    st.title("Vitality Ledger")
    vitality_ledger()

elif page == "Resistance Table":
    st.title("Resistance Table")
    st.write("Work in progress: analyze status buildup effectiveness here.")

elif page == "Elemental Codex":
    st.title("Elemental Codex")
    st.write("Work in progress: show elemental weakness/strength here.")

elif page == "Affliction Records":
    st.title("Affliction Records")
    st.write("Work in progress: summarize strongest and weakest status affinities here.")