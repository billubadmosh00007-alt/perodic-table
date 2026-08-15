import os
import pandas as pd
import requests
import plotly.express as px
import streamlit as st
import datetime
import base64

@st.cache_data
def load_data():
    """Fetches the periodic table data."""
    os.makedirs('data', exist_ok=True)
    file_path = 'data/periodic_table_v2.csv' 
    
    if not os.path.exists(file_path):
        url = "https://raw.githubusercontent.com/Bowserinator/Periodic-Table-JSON/master/PeriodicTableJSON.json"
        response = requests.get(url)
        data = response.json()['elements']
        df = pd.DataFrame(data)
        
        # Clean up category names
        df['category'] = df['category'].str.replace('unknown, probably ', '')
        df['category'] = df['category'].str.replace('unknown, predicted to be ', '')
        df['category'] = df['category'].apply(lambda x: x if pd.notnull(x) else 'unknown properties')
        
        # Define synthetic elements
        synthetic_nums = [43, 61] + list(range(95, 119))
        df['Nature'] = df['number'].apply(lambda x: 'Synthetic' if x in synthetic_nums else 'Naturally Occurring')
        
        # Injecting Oxidation State Data
        ox_states = {
            'H': '1, -1', 'He': '0', 'Li': '1', 'Be': '2', 'B': '3', 'C': '4, 2, -4', 'N': '5, 4, 3, 2, 1, -1, -2, -3',
            'O': '-2, -1', 'F': '-1', 'Ne': '0', 'Na': '1', 'Mg': '2', 'Al': '3', 'Si': '4, -4', 'P': '5, 3, -3',
            'S': '6, 4, 2, -2', 'Cl': '7, 5, 3, 1, -1', 'Ar': '0', 'K': '1', 'Ca': '2', 'Sc': '3', 'Ti': '4, 3',
            'V': '5, 4, 3, 2', 'Cr': '6, 3, 2', 'Mn': '7, 4, 3, 2', 'Fe': '3, 2', 'Co': '3, 2', 'Ni': '2, 3',
            'Cu': '2, 1', 'Zn': '2', 'Ga': '3', 'Ge': '4', 'As': '5, 3, -3', 'Se': '6, 4, -2', 'Br': '5, 1, -1',
            'Kr': '0', 'Rb': '1', 'Sr': '2', 'Y': '3', 'Zr': '4', 'Nb': '5', 'Mo': '6', 'Tc': '7', 'Ru': '4, 3',
            'Rh': '3', 'Pd': '2, 4', 'Ag': '1', 'Cd': '2', 'In': '3', 'Sn': '4, 2', 'Sb': '5, 3, -3', 'Te': '6, 4, -2',
            'I': '7, 5, 1, -1', 'Xe': '0, 2, 4, 6', 'Cs': '1', 'Ba': '2', 'La': '3', 'Ce': '3, 4', 'Pr': '3', 'Nd': '3',
            'Pm': '3', 'Sm': '3, 2', 'Eu': '3, 2', 'Gd': '3', 'Tb': '3, 4', 'Dy': '3', 'Ho': '3', 'Er': '3', 'Tm': '3',
            'Yb': '3, 2', 'Lu': '3', 'Hf': '4', 'Ta': '5', 'W': '6', 'Re': '7, 4', 'Os': '4, 8', 'Ir': '4, 3',
            'Pt': '4, 2', 'Au': '3, 1', 'Hg': '2, 1', 'Tl': '1, 3', 'Pb': '2, 4', 'Bi': '3', 'Po': '4, 2', 'At': '-1, 1, 3, 5, 7',
            'Rn': '0, 2', 'Fr': '1', 'Ra': '2', 'Ac': '3', 'Th': '4', 'Pa': '5', 'U': '6, 5, 4, 3', 'Np': '5, 6, 4, 3',
            'Pu': '4, 5, 6, 3', 'Am': '3, 4', 'Cm': '3', 'Bk': '3, 4', 'Cf': '3', 'Es': '3', 'Fm': '3', 'Md': '3',
            'No': '2, 3', 'Lr': '3', 'Rf': '4', 'Db': '5', 'Sg': '6', 'Bh': '7', 'Hs': '8', 'Mt': 'Unknown', 
            'Ds': 'Unknown', 'Rg': 'Unknown', 'Cn': '2', 'Nh': 'Unknown', 'Fl': 'Unknown', 'Mc': 'Unknown', 
            'Lv': 'Unknown', 'Ts': 'Unknown', 'Og': 'Unknown'
        }
        # Map the dictionary to the dataframe
        df['oxidation_states'] = df['symbol'].map(ox_states).fillna("Unknown")
        
        df.to_csv(file_path, index=False)
        
    return pd.read_csv(file_path)

def load_css():
    """Injects custom CSS for the periodic table grid and UI elements."""
    return """
    <style>
    .ptable-container { overflow-x: auto; padding-bottom: 20px; }
    .ptable { display: grid; grid-template-columns: repeat(18, minmax(45px, 1fr)); gap: 5px; min-width: 800px; }
    .element { border-radius: 6px; padding: 4px; color: #1E1E1E !important; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); transition: transform 0.2s, box-shadow 0.2s; cursor: pointer; height: 65px; border: 1px solid rgba(0,0,0,0.05); text-decoration: none !important; }
    .element:hover { transform: scale(1.15); box-shadow: 0 8px 16px rgba(0,0,0,0.3); z-index: 10; position: relative; color: #1E1E1E !important; }
    .highlight-el { border: 3px solid #00FF00 !important; box-shadow: 0 0 15px #00FF00 !important; animation: pulse 1.5s infinite; z-index: 5; }
    @keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.05); } 100% { transform: scale(1); } }
    .el-num { font-size: 0.65rem; align-self: flex-start; line-height: 1; font-weight: 600; opacity: 0.7;}
    .el-sym { font-size: 1.1rem; font-weight: 800; line-height: 1.2; }
    .el-name { font-size: 0.55rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
    .diatomic-nonmetal { background-color: #A2E4B8; } .polyatomic-nonmetal { background-color: #A2E4B8; } .reactive-nonmetal { background-color: #A2E4B8; } .noble-gas { background-color: #C1E1EC; } .alkali-metal { background-color: #FFB3B3; } .alkaline-earth-metal { background-color: #FFD9B3; } .metalloid { background-color: #D1D1E0; } .post-transition-metal { background-color: #C2F0C2; } .transition-metal { background-color: #FFC2E0; } .lanthanide { background-color: #E6CCFF; } .actinide { background-color: #FFCCE6; } .unknown-properties { background-color: #E0E0E0; }
    .legend-container { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 15px; font-size: 0.8rem; }
    .legend-item { display: flex; align-items: center; gap: 5px; }
    .legend-color { width: 15px; height: 15px; border-radius: 3px; border: 1px solid #ccc; }
    </style>
    """

def generate_periodic_table_html(df, highlight_list=None):
    if highlight_list is None: highlight_list = []
    html = '<div class="ptable-container"><div class="ptable">'
    for y in range(1, 11):
        for x in range(1, 19):
            el = df[(df['xpos'] == x) & (df['ypos'] == y)]
            if not el.empty:
                row = el.iloc[0]
                cat_class = str(row['category']).lower().replace(' ', '-')
                highlight_class = "highlight-el" if row['symbol'] in highlight_list else ""
                
                html += f'<a href="/?element={row["symbol"]}" target="_self" class="element {cat_class} {highlight_class}" style="grid-column: {x}; grid-row: {y};" title="{row["name"]} ({row["symbol"]}) - {row["category"].title()}">'
                html += f'<span class="el-num">{row["number"]}</span><span class="el-sym">{row["symbol"]}</span><span class="el-name">{row["name"]}</span>'
                html += '</a>'
    html += '</div></div>'
    return html

def generate_legend_html():
    categories = {'Alkali Metal': '#FFB3B3', 'Alkaline Earth Metal': '#FFD9B3', 'Transition Metal': '#FFC2E0', 'Post-transition Metal': '#C2F0C2', 'Metalloid': '#D1D1E0', 'Nonmetal': '#A2E4B8', 'Noble Gas': '#C1E1EC', 'Lanthanide': '#E6CCFF', 'Actinide': '#FFCCE6', 'Unknown Properties': '#E0E0E0'}
    html = '<div class="legend-container">'
    for name, color in categories.items():
        html += f'<div class="legend-item"><div class="legend-color" style="background-color: {color};"></div><span>{name}</span></div>'
    html += '</div>'
    return html

def get_csv_download_link(df, filename="periodic_table.csv", text="Download Dataset as CSV"):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}" class="stButton" style="display:inline-block; padding:0.5em 1em; background-color:#FF4B4B; color:white; border-radius:4px; text-decoration:none;">{text}</a>'

# ==========================================
# MAIN STREAMLIT APP UI
# ==========================================
st.set_page_config(page_title="Interactive Digital Periodic Table ", page_icon="🧪", layout="wide", initial_sidebar_state="expanded")

with st.spinner("Initializing Periodic Table Data..."):
    df = load_data()

st.markdown(load_css(), unsafe_allow_html=True)

# Sidebar (Removed "Quiz & Fun" option)
st.sidebar.title("🧪 Navigation")
menu = st.sidebar.radio("Go to:", ["Table View & Search", "Compare Elements", "Statistics Dashboard", "Education & History"])
st.sidebar.markdown("---")
st.sidebar.info("Developed with Python & Streamlit.")
st.sidebar.markdown(get_csv_download_link(df), unsafe_allow_html=True)

# --- VIEWS ---
if menu == "Table View & Search":
    st.title("The Making of Periodic Table")
    
    # ---------------------------------------------------------
    # CLICKABLE ELEMENT LOGIC: Renders ABOVE the table
    # ---------------------------------------------------------
    params = st.query_params
    clicked_element = params.get("element")
    
    if clicked_element:
        el_data = df[df['symbol'] == clicked_element].iloc[0]
        
        st.markdown(f"""
        <div style="background-color: #2e303e; padding: 20px; border-radius: 10px; border-left: 5px solid #FF4B4B; margin-bottom: 20px;">
            <h2 style="margin-top: 0;">📖 Details: {el_data['name']} ({el_data['symbol']})</h2>
        </div>
        """, unsafe_allow_html=True)
        
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        metric_col1.metric("Atomic Number", el_data['number'])
        metric_col2.metric("Category", str(el_data['category']).title())
        metric_col3.metric("Atomic Mass", f"{el_data['atomic_mass']} u")
        metric_col4.metric("Phase at RT", str(el_data['phase']))
        
        # --- CHEMICAL PROPERTIES SECTION ---
        st.markdown("#### Chemical Properties")
        chem_col1, chem_col2, chem_col3 = st.columns(3)
        chem_col1.metric("Oxidation Number(s)", str(el_data.get('oxidation_states', 'Unknown')))
        chem_col2.metric("Electron Config", str(el_data.get('electron_configuration', 'N/A')))
        chem_col3.metric("Electronegativity", str(el_data.get('electronegativity_pauling', 'N/A')))
        
        st.info("💡 **Note on Bond Properties:** Bond Order, Bond Length, and Bond Enthalpy are properties of **chemical bonds between atoms** (like an O-H bond in water or a C=C double bond), rather than properties of isolated elements. Therefore, they do not have standard single values on the periodic table!")
        # -----------------------------------------

        st.markdown("#### Summary & History")
        st.info(el_data.get('summary', 'No summary available.'))
        st.write(f"**Discovered By:** {el_data.get('discovered_by', 'Unknown')} | **Year:** {el_data.get('discovery_year', 'Ancient')}")
        
        if st.button("✖ Close Details"):
            if "element" in st.query_params:
                del st.query_params["element"]
            st.rerun()
            
        st.markdown("---")

    # ---------------------------------------------------------
    # RENDER THE SEARCH & TABLE 
    # ---------------------------------------------------------
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    with col1: search_term = st.text_input("🔍 Search by Name, Symbol, or Atomic Number", "")
    with col2: filter_cat = st.selectbox("Filter Category", ["All"] + sorted(df['category'].dropna().unique().tolist()))
    with col3: filter_phase = st.selectbox("Filter Phase", ["All"] + sorted(df['phase'].dropna().unique().tolist()))
    with col4: filter_group = st.selectbox("Filter Group", ["All"] + sorted(df['group'].dropna().unique().tolist()))
        
    highlight_symbols = []
    if search_term:
        query = str(search_term).strip().lower()
        mask = (df['name'].str.lower().str.contains(query, na=False) | (df['symbol'].str.lower() == query) | (df['number'].astype(str) == query))
        highlight_symbols.extend(df[mask]['symbol'].tolist())
    
    st.markdown("### Categories")
    st.markdown(generate_legend_html(), unsafe_allow_html=True)
    
    if filter_cat != "All": highlight_symbols.extend(df[df['category'] == filter_cat]['symbol'].tolist())
    if filter_phase != "All": highlight_symbols.extend(df[df['phase'] == filter_phase]['symbol'].tolist())
    if filter_group != "All" and filter_group != "-": highlight_symbols.extend(df[df['group'] == filter_group]['symbol'].tolist())
        
    highlight_symbols = list(set(highlight_symbols))
    
    st.markdown(generate_periodic_table_html(df, highlight_symbols), unsafe_allow_html=True)
    
    if search_term and len(highlight_symbols) > 0:
        st.success(f"Found {len(highlight_symbols)} element(s) matching your criteria! (Highlighted in glowing green)")

elif menu == "Compare Elements":
    st.title("⚖️ Compare Elements")
    element_list = sorted(df['name'].tolist())
    
    col1, col2 = st.columns(2)
    with col1:
        el1_name = st.selectbox("Select Element 1", element_list, index=0)
        el1 = df[df['name'] == el1_name].iloc[0]
    with col2:
        el2_name = st.selectbox("Select Element 2", element_list, index=7)
        el2 = df[df['name'] == el2_name].iloc[0]
        
    st.markdown("---")
    comp_df = pd.DataFrame({
        "Property": ["Symbol", "Atomic Number", "Atomic Mass", "Category", "Phase", "Density (g/cm³)", "Melting Point (K)", "Boiling Point (K)", "Discovered Year"],
        f"{el1['name']}": [el1['symbol'], el1['number'], el1['atomic_mass'], el1['category'], el1['phase'], el1.get('density'), el1.get('melt'), el1.get('boil'), el1.get('discovery_year')],
        f"{el2['name']}": [el2['symbol'], el2['number'], el2['atomic_mass'], el2['category'], el2['phase'], el2.get('density'), el2.get('melt'), el2.get('boil'), el2.get('discovery_year')]
    })
    st.table(comp_df.set_index("Property"))

elif menu == "Statistics Dashboard":
    st.title("📊 Statistics Dashboard")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Elements", len(df))
    m2.metric("Metals (Approx)", len(df[df['category'].str.contains('metal', na=False)]))
    m3.metric("Nonmetals", len(df[df['category'].str.contains('nonmetal|noble', na=False)]))
    m4.metric("Naturally Occurring", len(df[df['Nature'] == 'Naturally Occurring']))
    m5.metric("Synthetic", len(df[df['Nature'] == 'Synthetic']))
    
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        cat_counts = df['category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']
        st.plotly_chart(px.pie(cat_counts, names='Category', values='Count', title='Elements by Category', hole=0.4), use_container_width=True)
    with c2:
        phase_counts = df['phase'].fillna('Unknown').value_counts().reset_index()
        phase_counts.columns = ['Phase', 'Count']
        st.plotly_chart(px.bar(phase_counts, x='Phase', y='Count', title='Phase at Room Temperature', color='Phase'), use_container_width=True)

elif menu == "Education & History":
    st.title("📚 Education & History")
    
    st.markdown("""
    ### How to Read the Table
    * **Atomic Number:** The number of protons in the nucleus. This defines the element.
    * **Symbol:** A 1- or 2-letter abbreviation of the element's name.
    * **Atomic Mass:** The weighted average mass of the atoms in a naturally occurring sample.
    
    ---
    
    ### Timeline: History of the Periodic Table
    
    **1789**
    Antoine Lavoisier, now known as the "father of modern chemistry," publishes a list of 33 elements or “simple substances,” as he calls them. Although his list includes things such as heat and light, it is a major departure from previous thinking about elements. For Lavoisier, an element represents the final stage of chemical decomposition. This view moves away from earlier metaphysical notions about the nature of elements and emphasizes what can be observed and measured.

    **1805**
    John Dalton, a Manchester schoolteacher and a Quaker, revives the atomic theory of ancient Greek philosophers while making it quantitative. Dalton also provides a new list of elements but his includes the relative weights of atoms of each element compared with an atom of hydrogen, which is assigned a weight of one unit. This development provides a basis from which other chemists can begin to discern relationships between different elements and is an essential step in the development of the periodic table.

    **1829**
    Wolfgang Döbereiner, a chemist working in Jena, Germany, draws on John Dalton’s atomic weights to discover triads, which are relationships among several groups of three elements whereby one of the three elements is the average of the two others in two respects. For example, a sodium atom has about the same weight as the averaged weights of lithium and potassium. Also, sodium’s chemical reactivity is the average of lithium and potassium. Triads thus hint at mathematical relationships between different elements, representing a foreshadowing of the discovery of chemical periodicity.

    **1862-1867**
    Over a period of about five years, multiple scientists independently develop significant precursors to the periodic table. The first is French geologist Alexandre-Emile Béguyer De Chancourtois, who arranges the elements in a line in order of increasing atomic weight. This line is then arranged in a helical fashion around a metal cylinder so that similar elements fall along vertical lines drawn along the length of the cylinder. Soon after, John Alexander Reina Newlands and William Odling, working independently in England, publish two-dimensional periodic tables, as does Gustavus Heinrichs, a Danish exile working in the United States. None of these systems receive much credit for a variety of reasons both scientific and sociological.

    **1868**
    Julius Lothar Meyer, a German chemist, publishes a number of periodic tables that represent the discovery of a fully mature table system. However, although he successfully accommodates most of the more than 60 then-known elements, Lothar Meyer fails to predict any new or missing elements, with one exception. He made a tentative prediction for the existence of a single element that he believed would have an atomic weight of 44.55. This element would eventually be discovered in Sweden and named scandium. Its weight when first measured was 44.6.

    **1869**
    Dmitri Mendeleev, a Siberian by birth, working in St. Petersburg, Russia, publishes his first of many periodic tables and predicts the existence of four new elements that he provisionally names eka-aluminum, eka-silicon, eka-boron, and eka-manganese. Within fifteen years, the first three of these elements are discovered by other chemists and are called respectively gallium, scandium, and germanium, thus serving to solidify Mendeleev’s reputation as the leading discoverer of the periodic table. The fourth of his initial predictions is synthesized in 1937 and named technetium.

    **1894**
    Chemical Reviews. March 8, 2017. Volume 117, Issue 5. Halogen chemistry plays a central role in the manufacture of various chemicals, pharmaceuticals, and polymers, and has potential applications in natural-gas upgrading. Having a closed halogen loop allows these processes to operate efficiently and sustainably. To this end, the design of suitable heterogeneous catalysts is of key importance.

    **1895-1897**
    In three successive years, X-rays, radioactivity, and the electron are discovered, all of which have a profound impact on the study of the elements, the periodic table, and chemistry in general. X-rays lead to an experimental method to precisely identify each element. The discoveries of radioactivity and the electron show atoms are not indivisible as Dalton had supposed, but have a sub-structure. In 1900, Max Planck introduced his quantum of action. These discoveries together would soon explain why elements fall into groups on the periodic table.

    **1913-1914**
    In 1913, Niels Bohr, working in Copenhagen, publishes the first explanation of why certain elements fall into particular groups in the periodic table. This feature arises because of the analogous electron arrangements in concentric shells around the nucleus of an atom. Between 1913 and 1914, Henry Moseley, in Manchester and later Oxford, establishes experimentally that elements are more accurately ordered according to an ordinal number, subsequently named “atomic number,” than if ordered according to atomic weight, as had been the custom up to this point. Moseley’s method also provides the means to uniquely identify any particular element, as well as indicating the number of elements that remained to be discovered between the naturally occurring elements from hydrogen (Z = 1) and uranium (Z = 92).

    **1937**
    The first artificially produced element is discovered in Palermo, Sicily by Emilio Segrè and coworkers. This element had been synthesized in a particle accelerator at the University of California, Berkeley, where Segrè had worked, before being sent to Italy for analysis. This was to be the first of what are now about 30 artificially produced elements, including promethium (Z = 61) and astatine (Z = 85), in addition to 26 transuranic elements. The most recent discoveries of such elements are nihonium (Z = 103), moscovium (Z = 105), tennessine (Z = 117), and oganesson (Z = 118).

    **1939**
    The first transuranic element, synthesized at the University of California, Berkeley by Edwin Mattison McMillan and Philip Hauge Abelson, is neptunium. This is followed by the synthesis of plutonium by Glenn T. Seaborg in 1941 in the same laboratory. Seaborg would contribute to the synthesis of a total of 10 such transuranic elements, including element 106, which is named seaborgium in his honor. He would also propose a modification to the periodic table that features the actinides as part of the f-block rather than as d-block elements. Similar arrangements were independently proposed earlier by Alfred Werner and Charles Janet.
    """)