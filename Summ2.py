import pandas as pd
import math

# ---------------- CONFIG ----------------
CSV_PATH = "C:/Users/as500/OneDrive/Desktop/youtube data/Boss_Statss.csv"
ELEMENTAL_COLS = ["Standard","Slash","Strike","Pierce","Magic","Holy","Fire","Lightning"]
STATUS_GROUPS = {
    "Poison": ["Poison 1","Poison 2","Poison 3","Poison 4"],
    "Rot": ["Rot 1","Rot 2","Rot 3","Rot 4"],
    "Bleed": ["Bleed 1","Bleed 2","Bleed 3","Bleed 4"],
    "Frost": ["Frost 1","Frost 2","Frost 3","Frost 4"],
    "Sleep": ["Sleep 1","Sleep 2","Sleep 3","Sleep 4"],
    "Madness": ["Madness 1","Madness 2","Madness 3","Madness 4"]
}
IMMUNE_THRESHOLD = 9999

# ---------------- LOAD CSV ----------------
df = pd.read_csv(CSV_PATH)
df.columns = df.columns.str.strip()

# ---------------- INPUTS ----------------
boss_name = input("Enter boss name: ").strip()
boss_row = df[df["Boss Name"].str.lower() == boss_name.lower()]

if boss_row.empty:
    raise SystemExit(f"Boss '{boss_name}' not found.")

r = boss_row.iloc[0]

# --- Stagger / Stance ---
try:
    player_ar = float(input("Enter hypothetical AR for stagger calculation: ").strip())
except:
    raise SystemExit("Invalid AR. Must be a number.")

stance_hp = float(r.get("Stance", 0.0))
if stance_hp >= IMMUNE_THRESHOLD:
    stagger_hits = "Immune"
else:
    stagger_hits = math.ceil(stance_hp / player_ar)
    
# --- Elemental Matchup ---
weakest = {}
strongest = {}
immune = []

for col in ELEMENTAL_COLS:
    val = float(r[col])
    if val >= IMMUNE_THRESHOLD:
        immune.append(col)
    else:
        weakest[col] = val
        strongest[col] = val

# Identify weakest/strongest ignoring immune
if weakest:
    min_neg_val = min(weakest.values())
    weakest_type = [k for k,v in weakest.items() if v == min_neg_val]
    max_neg_val = max(strongest.values())
    strongest_type = [k for k,v in strongest.items() if v == max_neg_val]
else:
    weakest_type = []
    strongest_type = []

# --- Status Matchup ---
status_vulnerable = {}
status_resistant = {}
status_immune = []

for status, cols in STATUS_GROUPS.items():
    vals = [float(r[c]) for c in cols if c in r]
    if not vals:
        continue
    if all(v >= IMMUNE_THRESHOLD for v in vals):
        status_immune.append(status)
        continue
    avg_val = sum(vals)/len(vals)
    status_vulnerable[status] = avg_val
    status_resistant[status] = avg_val

if status_vulnerable:
    min_val = min(status_vulnerable.values())
    most_vulnerable = [k for k,v in status_vulnerable.items() if v == min_val]
    max_val = max(status_resistant.values())
    most_resistant = [k for k,v in status_resistant.items() if v == max_val]
else:
    most_vulnerable = []
    most_resistant = []

# ---------------- PRINT SUMMARY ----------------
print("\n--- Boss Summary ---")
print(f"Boss: {boss_name}")
print(f"[Stance]")
if stagger_hits == "Immune":
    print(f"Boss Stance HP: {stance_hp} -> Immune to stagger")
else:
    print(f"Boss Stance HP: {stance_hp} -> Stagger in ~{stagger_hits} hits")

print("\n[Elemental Matchup]")
print(f"Weakest to: {', '.join(weakest_type) if weakest_type else 'None'}")
print(f"Strongest against: {', '.join(strongest_type) if strongest_type else 'None'}")
if immune:
    print(f"Immune to: {', '.join(immune)}")

print("\n[Status Matchup]")
print(f"Most vulnerable to: {', '.join(most_vulnerable) if most_vulnerable else 'None'}")
print(f"Most resistant to: {', '.join(most_resistant) if most_resistant else 'None'}")
if status_immune:
    print(f"Immune to: {', '.join(status_immune)}")
