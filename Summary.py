import pandas as pd

# Load your boss stats CSV
csv_path = "C:/Users/as500/OneDrive/Desktop/youtube data/Boss_Statss.csv"
df = pd.read_csv(csv_path)

# Columns we’ll use
neg_cols = ["Standard","Slash","Strike","Pierce","Magic","Holy","Fire","Lightning"]

def apply_defense(damage, defense):
    """Apply defense scaling to raw damage (simplified Elden Ring formula)."""
    if defense <= 0:
        return damage
    return damage * (damage / (damage + defense))

# --- MAIN ---
boss_name = input("Enter boss name: ").strip()
boss_row = df[df["Boss Name"].str.lower() == boss_name.lower()]

if boss_row.empty:
    raise SystemExit(f"Boss '{boss_name}' not found.")

r = boss_row.iloc[0]

boss_hp = float(r["Health"])
boss_def = float(r["Defense"]) if "Defense" in r.index else 0.0

# Ask player for AR types
ar_types = [t.strip().capitalize() for t in input("Enter your AR types (comma-separated, e.g., Standard,Fire): ").split(",") if t.strip()]

player_ars = {}
for t in ar_types:
    try:
        ar_val = float(input(f"Enter your {t} AR: ").strip())
    except:
        raise SystemExit("Invalid AR input, must be number.")
    player_ars[t] = ar_val

# Calculate effective damage
total_damage_per_hit = 0.0
neg_used = {}

for t, ar in player_ars.items():
    # match negation col (case-insensitive)
    matched_cols = [c for c in neg_cols if t.lower() in c.lower()]
    if matched_cols:
        neg = float(r[matched_cols[0]]) / 100.0  # convert % to decimal
        neg_used[t] = r[matched_cols[0]]
    else:
        neg = 0.0
        neg_used[t] = "0 (none)"

    # Step 1: apply defense
    dmg_after_def = apply_defense(ar, boss_def)
    # Step 2: apply negation
    final_dmg = dmg_after_def * (1 - neg)

    total_damage_per_hit += final_dmg

# Effective HP is unchanged; damage per hit is reduced
effective_hp = boss_hp
hits_needed = float("inf") if total_damage_per_hit <= 0 else boss_hp / total_damage_per_hit

# --- PRINT RESULTS ---
print("\n--- Boss Breakdown ---")
print(f"Boss: {boss_name}")
print(f"Boss HP: {boss_hp}")
print(f"Boss Defense: {boss_def}")
print(f"Negations used: {neg_used}")
print(f"Total Effective Damage per Hit: {total_damage_per_hit:.2f}")
print(f"Effective HP (after reductions): {effective_hp:.2f}")
print(f"Estimated Hits Needed: {hits_needed:.1f}")
