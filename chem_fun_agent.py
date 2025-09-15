# chem_fun_agent.py
import streamlit as st
from pubchempy import get_compounds
import random

st.set_page_config(page_title="Fun Chemistry Facts Agent", layout="centered")

fun_templates = [
    "Did you know? {Name} is widely used in {usecase}.",
    "{Name} has a molar mass of {mass} g/mol — basically {analogy}!",
    "Without {Name}, {funny_use} would never be possible.",
    "{Name} is more common in your life than you think — it hides in {context}."
]

fun_contexts = {
    "caffeine": ("energy drinks", "pulling all-nighters"),
    "ethanol": ("wine & beer", "weekend fun and sanitizers"),
    "water": ("everywhere", "life as we know it"),
    "aspirin": ("medicine cabinets", "pain-free exam seasons"),
    "glucose": ("food metabolism", "your brain's fuel")
}

st.title("🔬 Fun Chemistry Facts Agent")
st.write("Enter a chemical compound name (e.g., `caffeine`, `aspirin`) and get quick facts + a quirky fun fact!")

compound_name = st.text_input("Compound name").strip().lower()

@st.cache_data(ttl=60*60)  # cache results for an hour
def fetch_compound(name):
    try:
        comps = get_compounds(name, 'name')
        if not comps:
            return None, "No match"
        c = comps[0]
        return {
            'name': name,
            'display_name': c.iupac_name or c.common_name or name.capitalize(),
            'formula': c.molecular_formula,
            'mass': float(c.molecular_weight) if c.molecular_weight else None,
            'synonyms': c.synonyms[:5] if c.synonyms else []
        }, None
    except Exception as e:
        return None, str(e)

if compound_name:
    info, err = fetch_compound(compound_name)
    if err:
        st.error(f"Error: {err}")
    elif not info:
        st.error("Couldn't find that compound. Try common names like `caffeine`, `water`, `aspirin`, `ethanol`, `glucose`.")
    else:
        st.subheader(info['display_name'])
        st.markdown(f"**Formula:** `{info['formula']}`")
        if info['mass'] is not None:
            st.markdown(f"**Molar mass:** {info['mass']:.2f} g/mol")
        if info['synonyms']:
            st.markdown("**Synonyms:** " + ", ".join(info['synonyms']))
        # Build fun fact
        name_cap = info['display_name']
        mass = info['mass'] or 0
        analogy = "your thesis weight" if mass > 150 else "a sugar cube"
        if compound_name in fun_contexts:
            context, funny_use = fun_contexts[compound_name]
            fact = random.choice(fun_templates).format(
                Name=name_cap,
                mass=f"{mass:.2f}",
                analogy=analogy,
                usecase=context,
                funny_use=funny_use,
                context=context
            )
        else:
            fact = f"Fun fact: {name_cap} (formula {info['formula']}) has a molar mass of {mass:.2f} g/mol."
        st.success(fact)

st.write("---")
st.caption("Built with PubChem & PubChemPy • Share your favorite molecule in the comments!")

