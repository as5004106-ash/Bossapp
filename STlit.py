# boss_summary_app.py
import streamlit as st
import pandas as pd
import numpy as np
import math
from io import StringIO

# ---------------- CONFIG ----------------
CSV_PATH = "C:/Users/as500/OneDrive/Desktop/youtube data/Boss_Statss.csv"

ELEMENTAL_COLUMNS = ["Standard", "Slash", "Strike", "Pierce", "Magic", "Holy", "Fire", "Lightning"]
STATUS_GROUPS = {
    "Poison": ["Poison 1","Poison 2","Poison 3","Poison 4"],
    "Rot": ["Rot 1","Rot 2","Rot 3","Rot 4"],
    "Bleed": ["Bleed 1","Bleed 2","Bleed 3","Bleed 4"],
    "Frost": ["Frost 1","Frost 2","Frost 3","Frost 4"],
    "Sleep": ["Sleep 1","Sleep 2","Sleep 3","Sleep 4"],
    "Madness": ["Madness 1","Madness 2","Madness 3","Madness 4"]
}
IMMUNE_THRESHOLD = 9999
# ----------------------------------------

# Page configuration with custom styling
st.set_page_config(
    page_title="🗡️ Boss Build Advisor", 
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Boss Build Advisor - Optimize your build against any boss!"
    }
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    .section-header {
        font-size: 1.8rem;
        color: #4ECDC4;
        border-bottom: 2px solid #4ECDC4;
        padding-bottom: 0.5rem;
        margin-bottom: 1rem;
    }
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .warning-box {
        background-color: #FFF3CD;
        border: 1px solid #FFEAA7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #D4EDDA;
        border: 1px solid #C3E6CB;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .sidebar .stSelectbox > label {
        font-weight: bold;
        color: #2E86AB;
    }
    .stMetric {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_boss_data(path):
    """Load boss data with error handling and data validation"""
    try:
        df = pd.read_csv(path)
        # Normalize column names
        df.columns = df.columns.str.strip()
        return df, None
    except FileNotFoundError:
        return None, f"File not found: {path}"
    except pd.errors.EmptyDataError:
        return None, "CSV file is empty"
    except Exception as e:
        return None, f"Error reading CSV: {str(e)}"

# Load data with better error handling
bosses, error_msg = load_boss_data(CSV_PATH)
if error_msg:
    st.error(f"⚠️ Could not load boss data: {error_msg}")
    st.info("💡 **Quick Fix Options:**")
    st.code("""
    1. Update CSV_PATH in the script to point to your file
    2. Upload your CSV file to the correct location
    3. Use the file uploader below (if available)
    """)
    
    # Optional file uploader fallback
    uploaded_file = st.file_uploader("Upload Boss Stats CSV", type=['csv'])
    if uploaded_file:
        try:
            bosses = pd.read_csv(uploaded_file)
            bosses.columns = bosses.columns.str.strip()
            st.success("✅ File uploaded successfully!")
        except Exception as e:
            st.error(f"Error processing uploaded file: {e}")
            st.stop()
    else:
        st.stop()

# Validate required columns
required_columns = ["Boss Name"] + ELEMENTAL_COLUMNS + ["Health", "Defense"]
missing_columns = [col for col in required_columns if col not in bosses.columns]
if missing_columns:
    st.error(f"❌ Missing required columns: {missing_columns}")
    st.info("Available columns: " + ", ".join(bosses.columns.tolist()))
    st.stop()

boss_names = sorted(bosses["Boss Name"].dropna().unique().tolist())

# ---------------- SIDEBAR NAVIGATION ----------------
st.sidebar.markdown("# 🗡️ Boss Build Advisor")
st.sidebar.markdown("---")

# Navigation with icons
page_options = {
    "🏥 Health Analysis": "Health Analysis",
    "⚡ Status Resistance": "Status Resistance", 
    "🔥 Elemental Matchup": "Elemental Matchup",
    "📊 Summary Report": "Summary Report"
}

selected_page = st.sidebar.radio(
    "📍 **Navigation**",
    list(page_options.keys()),
    index=0
)
page = page_options[selected_page]

st.sidebar.markdown("---")

# Data source info with better styling
st.sidebar.markdown("### 📁 Data Source")
st.sidebar.info(f"📄 **File:** Boss_Statss.csv\n\n🔢 **Bosses loaded:** {len(boss_names)}\n\n⚠️ **Immunity threshold:** ≥ {IMMUNE_THRESHOLD}")

# ---------------- BOSS SELECTION ----------------
st.sidebar.markdown("### 🎯 Boss Selection")

# Search functionality
boss_search = st.sidebar.text_input(
    "🔍 Search boss name:", 
    value="",
    placeholder="Type boss name here..."
)

# Filter boss names based on search
filtered_bosses = [name for name in boss_names if boss_search.lower() in name.lower()] if boss_search else boss_names

boss_input = st.sidebar.selectbox(
    "📋 Select boss:",
    [""] + filtered_bosses,
    format_func=lambda x: "Choose a boss..." if x == "" else x
)

# Helper functions
def get_boss_row(name):
    """Get boss data row by name"""
    if not name:
        return None
    row = bosses[bosses["Boss Name"].str.lower() == name.lower()]
    return row.iloc[0] if not row.empty else None

def apply_defense_then_neg(ar_value, defense, neg_percent):
    """Apply defense then negation - keeping original calculation logic"""
    if defense <= 0:
        after_def = ar_value
    else:
        after_def = ar_value * (ar_value / (ar_value + defense))
    
    if neg_percent is None or np.isnan(neg_percent):
        neg = 0.0
    else:
        neg = float(neg_percent) / 100.0
    final = after_def * (1.0 - neg)
    return after_def, final

boss_row = get_boss_row(boss_input)

# Show boss info in sidebar if selected
if boss_row is not None:
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 👹 Boss Info")
    st.sidebar.success(f"**{boss_row['Boss Name']}**")
    st.sidebar.metric("💚 Health", f"{float(boss_row.get('Health', 0)):.0f}")
    st.sidebar.metric("🛡️ Defense", f"{float(boss_row.get('Defense', 0)):.1f}")

# ---------------- PAGE: HEALTH ANALYSIS ----------------
if page == "Health Analysis":
    st.markdown('<h1 class="main-header">🏥 Health & Damage Analysis</h1>', unsafe_allow_html=True)
    
    if not boss_row:
        st.markdown("""
        <div class="warning-box">
            <h3>⚠️ No Boss Selected</h3>
            <p>Please select a boss from the sidebar to begin analysis.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        r = boss_row
        
        # Boss overview with better layout
        st.markdown(f'<div class="section-header">👹 {r["Boss Name"]} Overview</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💚 Total Health", f"{float(r.get('Health', 0)):.0f}")
        with col2:
            st.metric("🛡️ Defense", f"{float(r.get('Defense', 0)):.1f}")
        with col3:
            # Calculate average negation
            neg_values = [float(r[col]) for col in ELEMENTAL_COLUMNS if col in r and not pd.isna(r[col]) and float(r[col]) < IMMUNE_THRESHOLD]
            avg_neg = np.mean(neg_values) if neg_values else 0
            st.metric("📊 Avg Negation", f"{avg_neg:.1f}%")

        st.markdown("---")
        
        # Build input section
        st.markdown('<div class="section-header">⚔️ Your Build Configuration</div>', unsafe_allow_html=True)
        
        damage_selection = st.multiselect(
            "🎯 **Select damage types used by your build:**",
            ELEMENTAL_COLUMNS,
            help="Choose all damage types that your weapon/build deals"
        )

        if damage_selection:
            st.markdown("##### 📈 Enter your Attack Rating (AR) for each damage type:")
            
            # Dynamic AR inputs with better layout
            cols = st.columns(len(damage_selection))
            ar_inputs = {}
            
            for i, dt in enumerate(damage_selection):
                with cols[i]:
                    # Add icons for damage types
                    icons = {"Standard": "⚔️", "Slash": "🗡️", "Strike": "🔨", "Pierce": "🏹", 
                            "Magic": "✨", "Holy": "🌟", "Fire": "🔥", "Lightning": "⚡"}
                    icon = icons.get(dt, "💥")
                    
                    ar = st.number_input(
                        f"{icon} {dt} AR", 
                        min_value=0.0, 
                        value=100.0 if i == 0 else 0.0,  # Default first selection to 100
                        step=1.0, 
                        format="%.1f"
                    )
                    ar_inputs[dt] = float(ar)

            # Calculations and results
            boss_def = float(r.get("Defense", 0.0))
            per_type = []
            total_final = 0.0
            total_raw = sum(ar_inputs.values()) if ar_inputs else 0.0

            for dt, ar in ar_inputs.items():
                neg_col_val = float(r[dt]) if dt in r and not pd.isna(r[dt]) else 0.0
                after_def, final = apply_defense_then_neg(ar, boss_def, neg_col_val)
                per_type.append({
                    "🎯 Damage Type": dt,
                    "⚔️ Raw AR": ar,
                    "🛡️ After Defense": round(after_def, 2),
                    "📉 Negation %": round(neg_col_val, 2),
                    "💥 Final Damage": round(final, 2)
                })
                total_final += final

            # Results section
            boss_hp = float(r.get("Health", 0.0))
            hits_needed = math.inf if total_final <= 0 else boss_hp / total_final
            effective_hp_vs_build = boss_hp * (total_raw / total_final) if total_final > 0 and total_raw > 0 else boss_hp

            st.markdown("---")
            st.markdown('<div class="section-header">📊 Analysis Results</div>', unsafe_allow_html=True)
            
            # Key metrics in columns
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("⚔️ Total Raw AR", f"{total_raw:.1f}")
            with col2:
                st.metric("💥 Effective Damage/Hit", f"{total_final:.2f}")
            with col3:
                if np.isfinite(hits_needed):
                    st.metric("🎯 Hits to Kill", f"{hits_needed:.1f}")
                else:
                    st.metric("🎯 Hits to Kill", "∞")
            with col4:
                st.metric("🏥 Effective HP vs Build", f"{effective_hp_vs_build:.1f}")

            # Damage breakdown table
            st.markdown("##### 🔍 Detailed Damage Breakdown")
            df_break = pd.DataFrame(per_type)
            
            # Style the dataframe
            styled_df = df_break.style.format({
                "⚔️ Raw AR": "{:.1f}", 
                "🛡️ After Defense": "{:.2f}", 
                "📉 Negation %": "{:.2f}%", 
                "💥 Final Damage": "{:.2f}"
            }).background_gradient(subset=["💥 Final Damage"], cmap="RdYlGn")
            
            st.dataframe(styled_df, use_container_width=True)
            
            # Performance assessment
            if total_final > 0:
                if hits_needed <= 10:
                    st.success("🎉 **Excellent matchup!** Very efficient against this boss.")
                elif hits_needed <= 20:
                    st.success("✅ **Good matchup!** Reasonably efficient.")
                elif hits_needed <= 40:
                    st.warning("⚠️ **Fair matchup.** Consider optimizing damage types.")
                else:
                    st.error("❌ **Poor matchup.** This build struggles against this boss.")
            
        else:
            st.info("👆 Select at least one damage type above to see analysis results.")

# ---------------- PAGE: STATUS RESISTANCE ----------------
elif page == "Status Resistance":
    st.markdown('<h1 class="main-header">⚡ Status Resistance Analysis</h1>', unsafe_allow_html=True)
    
    if not boss_row:
        st.markdown("""
        <div class="warning-box">
            <h3>⚠️ No Boss Selected</h3>
            <p>Please select a boss from the sidebar to analyze status effects.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        r = boss_row
        st.markdown(f'<div class="section-header">👹 {r["Boss Name"]} Status Analysis</div>', unsafe_allow_html=True)
        
        # Status effect selection with icons
        status_icons = {"Poison": "☠️", "Rot": "🤢", "Bleed": "🩸", "Frost": "❄️", "Sleep": "😴", "Madness": "🤪"}
        status_options = [f"{status_icons.get(status, '⚡')} {status}" for status in STATUS_GROUPS.keys()]
        
        status_choice_display = st.selectbox(
            "🎯 **Select status effect to evaluate:**", 
            [""] + status_options,
            format_func=lambda x: "Choose a status effect..." if x == "" else x
        )
        
        if status_choice_display:
            # Extract actual status name
            status_choice = status_choice_display.split(" ", 1)[1]
            
            col1, col2 = st.columns([1, 1])
            with col1:
                buildup = st.number_input(
                    f"⚡ **{status_choice} buildup per hit:**", 
                    min_value=0.0, 
                    value=50.0,  # Default value
                    step=1.0,
                    help=f"How much {status_choice} buildup your weapon/spell applies per hit"
                )
            
            if buildup > 0:
                cols = STATUS_GROUPS[status_choice]
                resistances = []
                for c in cols:
                    if c in r and not pd.isna(r[c]):
                        resistances.append(float(r[c]))
                
                if not resistances:
                    st.warning("⚠️ No resistance data available for this boss and status effect.")
                else:
                    # Calculate hits to proc for each stage
                    hits_to_proc = []
                    for res in resistances:
                        if res >= IMMUNE_THRESHOLD:
                            hits_to_proc.append("Immune")
                        else:
                            hits_to_proc.append(int(math.ceil(res / buildup)))
                    
                    st.markdown("---")
                    st.markdown('<div class="section-header">📊 Resistance Analysis</div>', unsafe_allow_html=True)
                    
                    # Display results in a nice format
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("##### 🛡️ Boss Resistances")
                        for i, res in enumerate(resistances, 1):
                            if res >= IMMUNE_THRESHOLD:
                                st.error(f"**Stage {i}:** Immune")
                            else:
                                st.info(f"**Stage {i}:** {res:.0f}")
                    
                    with col2:
                        st.markdown("##### 🎯 Hits to Proc")
                        for i, hits in enumerate(hits_to_proc, 1):
                            if hits == "Immune":
                                st.error(f"**Stage {i}:** Immune")
                            elif hits <= 6:
                                st.success(f"**Stage {i}:** {hits} hits")
                            elif hits <= 10:
                                st.success(f"**Stage {i}:** {hits} hits")
                            elif hits <= 14:
                                st.warning(f"**Stage {i}:** {hits} hits")
                            else:
                                st.error(f"**Stage {i}:** {hits} hits")

                    # Overall verdict
                    int_hits = [h for h in hits_to_proc if isinstance(h, int)]
                    if all(isinstance(h, str) and h == "Immune" for h in hits_to_proc):
                        verdict = "❌ **Ineffective** — Boss is immune to this status."
                        st.error(verdict)
                    elif int_hits:
                        min_h = min(int_hits)
                        if min_h <= 6:
                            verdict = "🎉 **Highly effective** (fast procs)."
                            st.success(verdict)
                        elif min_h <= 10:
                            verdict = "✅ **Effective.**"
                            st.success(verdict)
                        elif min_h <= 14:
                            verdict = "⚠️ **Barely effective.**"
                            st.warning(verdict)
                        else:
                            verdict = "❌ **Not effective** in typical combat."
                            st.error(verdict)
                    else:
                        verdict = "❓ **Unable to determine** (no numeric resistances)."
                        st.info(verdict)
                    
                    st.caption("💡 **Effectiveness scale:** ≤6 hits = highly effective, 7–10 = effective, 11–14 = barely effective, ≥15 = not effective.")
            
        else:
            st.info("👆 Select a status effect above to begin analysis.")

# ---------------- PAGE: ELEMENTAL MATCHUP ----------------
elif page == "Elemental Matchup":
    st.markdown('<h1 class="main-header">🔥 Elemental Matchup</h1>', unsafe_allow_html=True)
    
    if not boss_row:
        st.markdown("""
        <div class="warning-box">
            <h3>⚠️ No Boss Selected</h3>
            <p>Please select a boss from the sidebar to view elemental matchups.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        r = boss_row
        st.markdown(f'<div class="section-header">👹 {r["Boss Name"]} Elemental Profile</div>', unsafe_allow_html=True)
        
        # Collect element negations
        neg_map = {}
        immune_list = []
        for col in ELEMENTAL_COLUMNS:
            if col in r and not pd.isna(r[col]):
                val = float(r[col])
                if val >= IMMUNE_THRESHOLD:
                    immune_list.append(col)
                else:
                    neg_map[col] = val

        if not neg_map and not immune_list:
            st.warning("⚠️ No elemental negation data available for this boss.")
        else:
            # Create visual representation
            if neg_map:
                # Sort by negation value
                sorted_negs = dict(sorted(neg_map.items(), key=lambda x: x[1]))
                
                min_val = min(neg_map.values())
                max_val = max(neg_map.values())
                weakest = [k for k,v in neg_map.items() if v == min_val]
                strongest = [k for k,v in neg_map.items() if v == max_val]
                
                # Visual representation with columns
                st.markdown("### 🎯 Damage Type Effectiveness")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### ✅ Most Effective Against")
                    for elem in weakest:
                        st.success(f"**{elem}**: {neg_map[elem]:.1f}% negation")
                
                with col2:
                    st.markdown("#### ❌ Least Effective Against") 
                    for elem in strongest:
                        st.error(f"**{elem}**: {neg_map[elem]:.1f}% negation")
                
                if immune_list:
                    st.markdown("#### 🚫 Completely Immune To")
                    for elem in immune_list:
                        st.error(f"**{elem}**: Immune")
                
                # Detailed breakdown table
                st.markdown("---")
                st.markdown("### 📊 Complete Elemental Breakdown")
                
                # Prepare data for visualization
                elem_data = []
                icons = {"Standard": "⚔️", "Slash": "🗡️", "Strike": "🔨", "Pierce": "🏹", 
                        "Magic": "✨", "Holy": "🌟", "Fire": "🔥", "Lightning": "⚡"}
                
                for elem, neg in sorted_negs.items():
                    effectiveness = "High" if neg <= 20 else "Medium" if neg <= 50 else "Low"
                    elem_data.append({
                        "🎯 Element": f"{icons.get(elem, '💥')} {elem}",
                        "📉 Negation %": f"{neg:.1f}%",
                        "✅ Effectiveness": effectiveness
                    })
                
                for elem in immune_list:
                    elem_data.append({
                        "🎯 Element": f"{icons.get(elem, '💥')} {elem}",
                        "📉 Negation %": "Immune",
                        "✅ Effectiveness": "None"
                    })
                
                df_elem = pd.DataFrame(elem_data)
                st.dataframe(df_elem, use_container_width=True)
                
                # Recommendations
                st.markdown("---")
                st.markdown("### 💡 Build Recommendations")
                
                if weakest:
                    st.success(f"🎯 **Focus on:** {', '.join(weakest)} damage types for maximum effectiveness.")
                if strongest and not immune_list:
                    st.warning(f"⚠️ **Avoid:** {', '.join(strongest)} damage types due to high negation.")
                elif immune_list:
                    st.error(f"🚫 **Never use:** {', '.join(immune_list)} damage types (boss is immune).")

# ---------------- PAGE: SUMMARY REPORT ----------------
elif page == "Summary Report":
    st.markdown('<h1 class="main-header">📊 Complete Build Analysis Report</h1>', unsafe_allow_html=True)

    if not boss_row:
        st.markdown("""
        <div class="warning-box">
            <h3>⚠️ No Boss Selected</h3>
            <p>Please select a boss from the sidebar to generate a comprehensive report.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        r = boss_row
        st.markdown(f'<div class="section-header">📋 Report for {r["Boss Name"]}</div>', unsafe_allow_html=True)
        
        # Build inputs section
        st.markdown("### ⚔️ Configure Your Build")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            damage_selection = st.multiselect(
                "🎯 **Damage types used by your build:**", 
                ELEMENTAL_COLUMNS, 
                key="summary_damage_select",
                help="Select all damage types your build uses"
            )
        
        if damage_selection:
            st.markdown("##### 📈 Enter Attack Rating values:")
            cols = st.columns(len(damage_selection))
            ar_inputs = {}
            for i, dt in enumerate(damage_selection):
                with cols[i]:
                    icons = {"Standard": "⚔️", "Slash": "🗡️", "Strike": "🔨", "Pierce": "🏹", 
                            "Magic": "✨", "Holy": "🌟", "Fire": "🔥", "Lightning": "⚡"}
                    icon = icons.get(dt, "💥")
                    ar = st.number_input(
                        f"{icon} {dt} AR", 
                        min_value=0.0, 
                        value=100.0 if i == 0 else 0.0, 
                        step=1.0, 
                        key=f"summary_{dt}"
                    )
                    ar_inputs[dt] = float(ar)
            
            # Status effect analysis
            st.markdown("---")
            st.markdown("##### ⚡ Optional Status Effect Analysis")
            col1, col2 = st.columns(2)
            
            with col1:
                status_icons = {"Poison": "☠️", "Rot": "🤢", "Bleed": "🩸", "Frost": "❄️", "Sleep": "😴", "Madness": "🤪"}
                status_options = ["None"] + [f"{status_icons.get(status, '⚡')} {status}" for status in STATUS_GROUPS.keys()]
                
                status_choice_display = st.selectbox(
                    "Status effect to analyze:", 
                    status_options, 
                    index=0, 
                    key="summary_status"
                )
                
                status_choice = "None" if status_choice_display == "None" else status_choice_display.split(" ", 1)[1]
            
            with col2:
                status_buildup = 0.0
                if status_choice != "None":
                    status_buildup = st.number_input(
                        f"{status_choice} buildup per hit", 
                        min_value=0.0, 
                        value=50.0, 
                        step=1.0, 
                        key="summary_buildup"
                    )

            # Generate comprehensive report
            st.markdown("---")
            
            # Calculations (keeping original logic)
            boss_hp = float(r.get("Health", 0.0))
            boss_def = float(r.get("Defense", 0.0))
            per_type = []
            total_final = 0.0
            total_raw = sum(ar_inputs.values()) if ar_inputs else 0.0
            
            for dt, ar in ar_inputs.items():
                neg_val = float(r[dt]) if dt in r and not pd.isna(r[dt]) else 0.0
                after_def, final = apply_defense_then_neg(ar, boss_def, neg_val)
                per_type.append((dt, ar, after_def, neg_val, final))
                total_final += final

            hits_needed = math.inf if total_final <= 0 else boss_hp / total_final
            effective_hp_vs_build = boss_hp * (total_raw / total_final) if total_final > 0 and total_raw > 0 else boss_hp

            # Elemental analysis
            neg_map = {c: float(r[c]) for c in ELEMENTAL_COLUMNS if c in r and not pd.isna(r[c]) and float(r[c]) < IMMUNE_THRESHOLD}
            immune_elems = [c for c in ELEMENTAL_COLUMNS if c in r and not pd.isna(r[c]) and float(r[c]) >= IMMUNE_THRESHOLD]
            weakest = min(neg_map, key=neg_map.get) if neg_map else "N/A"
            strongest = max(neg_map, key=neg_map.get) if neg_map else "N/A"

            # Status analysis
            status_notes = {}
            immune_statuses = []
            for s, cols in STATUS_GROUPS.items():
                vals = [float(r[c]) for c in cols if c in r and not pd.isna(r[c])]
                if not vals:
                    continue
                if all(v >= IMMUNE_THRESHOLD for v in vals):
                    immune_statuses.append(s)
                else:
                    status_notes[s] = float(np.mean(vals))
            
            most_vul = min(status_notes, key=status_notes.get) if status_notes else "N/A"
            most_res = max(status_notes, key=status_notes.get) if status_notes else "N/A"

            # Status proc analysis if requested
            status_proc_info = ""
            if status_choice != "None" and status_buildup > 0:
                cols = STATUS_GROUPS[status_choice]
                resistances = [float(r[c]) for c in cols if c in r and not pd.isna(r[c])]
                hits_to_proc = []
                for res in resistances:
                    if res >= IMMUNE_THRESHOLD:
                        hits_to_proc.append("Immune")
                    else:
                        hits_to_proc.append(int(math.ceil(res / status_buildup)))
                
                # Verdict
                ints = [h for h in hits_to_proc if isinstance(h, int)]
                if not ints:
                    proc_verdict = "Ineffective (immune)"
                else:
                    min_h = min(ints)
                    if min_h <= 6:
                        proc_verdict = "Highly effective"
                    elif min_h <= 10:
                        proc_verdict = "Effective"
                    elif min_h <= 14:
                        proc_verdict = "Barely effective"
                    else:
                        proc_verdict = "Not effective"
                status_proc_info = f"{status_choice} proc hits: {hits_to_proc} — Verdict: {proc_verdict}"

            # Build comprehensive report
            st.markdown('<div class="section-header">📄 Generated Report</div>', unsafe_allow_html=True)
            
            # Quick stats overview
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("⚔️ Total Raw AR", f"{total_raw:.1f}")
            with col2:
                st.metric("💥 Effective Damage", f"{total_final:.2f}")
            with col3:
                if np.isfinite(hits_needed):
                    st.metric("🎯 Hits to Kill", f"{hits_needed:.1f}")
                else:
                    st.metric("🎯 Hits to Kill", "∞")
            with col4:
                st.metric("🏥 Effective HP", f"{effective_hp_vs_build:.1f}")

            # Detailed report text
            report_lines = []
            report_lines.append("="*60)
            report_lines.append(f"🗡️ BOSS BUILD ANALYSIS REPORT")
            report_lines.append("="*60)
            report_lines.append("")
            report_lines.append(f"👹 Boss: {r['Boss Name']}")
            report_lines.append(f"💚 Total HP: {boss_hp:.0f}")
            report_lines.append(f"🛡️ Defense: {boss_def:.1f}")
            report_lines.append("")
            report_lines.append("⚔️ DAMAGE ANALYSIS:")
            report_lines.append("-" * 30)
            report_lines.append(f"  📊 Total raw AR: {total_raw:.1f}")
            report_lines.append(f"  💥 Total effective damage/hit: {total_final:.2f}")
            report_lines.append(f"  🏥 Effective HP vs build: {effective_hp_vs_build:.1f}")
            if np.isfinite(hits_needed):
                report_lines.append(f"  🎯 Estimated hits to kill: {hits_needed:.1f}")
                
                # Add performance assessment
                if hits_needed <= 10:
                    report_lines.append(f"  ✅ Assessment: EXCELLENT - Very efficient matchup")
                elif hits_needed <= 20:
                    report_lines.append(f"  ✅ Assessment: GOOD - Reasonably efficient")
                elif hits_needed <= 40:
                    report_lines.append(f"  ⚠️ Assessment: FAIR - Consider optimization")
                else:
                    report_lines.append(f"  ❌ Assessment: POOR - Inefficient matchup")
            else:
                report_lines.append(f"  ❌ Cannot kill with provided AR")
            
            report_lines.append("")
            report_lines.append("🔥 ELEMENTAL MATCHUP:")
            report_lines.append("-" * 30)
            report_lines.append(f"  ✅ Most effective against: {weakest}")
            if weakest != "N/A" and weakest in neg_map:
                report_lines.append(f"     ({neg_map[weakest]:.1f}% negation)")
            report_lines.append(f"  ❌ Least effective against: {strongest}")
            if strongest != "N/A" and strongest in neg_map:
                report_lines.append(f"     ({neg_map[strongest]:.1f}% negation)")
            if immune_elems:
                report_lines.append(f"  🚫 Immune to: {', '.join(immune_elems)}")
            
            report_lines.append("")
            report_lines.append("⚡ STATUS EFFECT PROFILE:")
            report_lines.append("-" * 30)
            report_lines.append(f"  🎯 Most vulnerable to: {most_vul}")
            report_lines.append(f"  🛡️ Most resistant to: {most_res}")
            if immune_statuses:
                report_lines.append(f"  🚫 Immune to: {', '.join(immune_statuses)}")
            
            if status_proc_info:
                report_lines.append("")
                report_lines.append("⚡ STATUS PROC ANALYSIS:")
                report_lines.append("-" * 30)
                report_lines.append(f"  {status_proc_info}")
            
            # Build recommendations
            report_lines.append("")
            report_lines.append("💡 BUILD RECOMMENDATIONS:")
            report_lines.append("-" * 30)
            
            if weakest != "N/A":
                report_lines.append(f"  ✅ Prioritize {weakest} damage for maximum efficiency")
            if immune_elems:
                report_lines.append(f"  🚫 Avoid {', '.join(immune_elems)} damage (boss is immune)")
            if most_vul != "N/A":
                report_lines.append(f"  ⚡ Consider {most_vul} status effects for additional damage")
            if immune_statuses:
                report_lines.append(f"  ❌ Don't rely on {', '.join(immune_statuses)} status effects")
            
            report_lines.append("")
            report_lines.append("="*60)
            report_lines.append(f"Report generated by Boss Build Advisor")
            report_lines.append("="*60)

            report_text = "\n".join(report_lines)
            
            # Display report in expandable section
            with st.expander("📄 **View Full Report**", expanded=False):
                st.code(report_text, language=None)
            
            # Download button with better styling
            st.download_button(
                label="📥 **Download Complete Report (.txt)**",
                data=report_text,
                file_name=f"{r['Boss Name'].replace(' ', '_')}_build_analysis_report.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            # Additional insights section
            st.markdown("---")
            st.markdown("### 🔍 Quick Insights")
            
            insights_col1, insights_col2 = st.columns(2)
            
            with insights_col1:
                st.markdown("#### 🎯 Damage Optimization")
                if weakest != "N/A":
                    st.success(f"✅ Focus on **{weakest}** damage type")
                if immune_elems:
                    st.error(f"🚫 Never use: **{', '.join(immune_elems)}**")
                
                # Damage efficiency rating
                if total_final > 0:
                    efficiency = (total_final / total_raw) * 100 if total_raw > 0 else 0
                    st.metric("⚡ Damage Efficiency", f"{efficiency:.1f}%")
            
            with insights_col2:
                st.markdown("#### ⚡ Status Strategy")
                if most_vul != "N/A":
                    st.success(f"✅ Best status: **{most_vul}**")
                if immune_statuses:
                    st.error(f"🚫 Avoid: **{', '.join(immune_statuses)}**")
                
                # Overall recommendation
                if status_choice != "None" and status_buildup > 0:
                    if "Highly effective" in status_proc_info:
                        st.success("🎉 Status build recommended!")
                    elif "Effective" in status_proc_info:
                        st.success("✅ Status build viable")
                    else:
                        st.warning("⚠️ Status build not optimal")
        
        else:
            st.markdown("""
            <div class="warning-box">
                <h3>⚔️ Configure Your Build</h3>
                <p>Select at least one damage type above to generate a comprehensive analysis report.</p>
            </div>
            """, unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.8rem; padding: 2rem 0;'>
    <p>🗡️ <strong>Boss Build Advisor</strong> | Optimize your builds for maximum effectiveness</p>
    <p>💡 <em>Tip: Experiment with different damage types and status effects to find the perfect build!</em></p>
</div>
""", unsafe_allow_html=True)