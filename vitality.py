import streamlit as st
import pandas as pd

# Load boss stats
csv_path = "C:/Users/as500/OneDrive/Desktop/youtube data/Boss_Statss.csv"
df = pd.read_csv(csv_path)

# Columns for negations
neg_cols = ["Standard", "Slash", "Strike", "Pierce", "Magic", "Holy", "Fire", "Lightning"]

def apply_defense(damage, defense):
    """Apply defense scaling (simplified Elden Ring formula)."""
    if defense <= 0:
        return damage
    return damage * (damage / (damage + defense))

def vitality_ledger():
    st.title("Vitality Ledger")
    st.markdown(
        "Calculate **effective HP** of any boss given your weapon AR and damage types. "
        "This simulates in-game negations and defense scaling."
    )

    # Boss name
    boss_name = st.text_input("Enter Boss Name").strip()

    if boss_name:
        boss_row = df[df["Boss Name"].str.lower() == boss_name.lower()]
        if boss_row.empty:
            st.error(f"Boss '{boss_name}' not found in stats.")
            return
        r = boss_row.iloc[0]

        boss_hp = float(r["Health"])
        boss_def = float(r["Defense"]) if "Defense" in r.index else 0.0

        # Select AR types
        ar_types = st.multiselect(
            "Select your AR types",
            options=neg_cols,
            default=["Standard"]
        )

        player_ars = {}
        for t in ar_types:
            player_ars[t] = st.number_input(
                f"Enter your {t} AR", min_value=0.0, value=0.0, step=10.0
            )

        # Only calculate if player entered ARs
        if any(val > 0 for val in player_ars.values()):
            total_damage_per_hit = 0.0
            neg_used = {}

            for t, ar in player_ars.items():
                matched_cols = [c for c in neg_cols if t.lower() == c.lower()]
                if matched_cols:
                    neg = float(r[matched_cols[0]]) / 100.0
                    neg_used[t] = f"{r[matched_cols[0]]}%"
                else:
                    neg = 0.0
                    neg_used[t] = "0% (none)"

                dmg_after_def = apply_defense(ar, boss_def)
                final_dmg = dmg_after_def * (1 - neg)

                total_damage_per_hit += final_dmg

            hits_needed = float("inf") if total_damage_per_hit <= 0 else boss_hp / total_damage_per_hit

            # Results
            st.subheader("Boss Breakdown")
            st.write(f"**Boss**: {boss_name}")
            st.write(f"**HP**: {boss_hp}")
            st.write(f"**Defense**: {boss_def}")
            st.write(f"**Negations Used**: {neg_used}")
            st.write(f"**Effective Damage per Hit**: {total_damage_per_hit:.2f}")
            st.write(f"**Effective HP (after reductions)**: {boss_hp:.2f}")
            st.write(f"**Estimated Hits Needed**: {hits_needed:.1f}")
