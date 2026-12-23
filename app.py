import joblib
import pandas as pd
import streamlit as st

from verbasatispyzer.ironie import lire
from verbasatispyzer.modele import expliquer

st.set_page_config(page_title="VerbaSatisPyzer")
charger = st.cache_resource(joblib.load)
modele, lecteur = charger("modeles/satisfaction.joblib"), charger("modeles/lecteur.joblib")

st.title("VerbaSatisPyzer")
st.write("Écrivez un avis : le modèle estime si le client est satisfait et montre les mots qui ont compté.")
avis = st.text_area("Avis", "Livraison rapide, mais le produit ne fonctionne pas.")
if avis.strip():
    r = lire(lambda t: lecteur.probas(t)[:, 1], avis)
    p = r["satisfait"]
    verdict = "Satisfait" if p > .6 else "Pas satisfait" if p < .4 else "Le modèle hésite"
    st.subheader("Ironique : " + verdict.lower() if r["ironie"] else verdict)
    st.progress(float(p), text=f"Probabilité d'être satisfait : {p:.0%}")
    mots = expliquer(modele, avis)
    if mots:
        st.bar_chart(pd.DataFrame(mots, columns=["mot", "poids"]).set_index("mot"), horizontal=True)
        st.caption("À droite, vers « satisfait ». À gauche, vers « pas satisfait ».")
