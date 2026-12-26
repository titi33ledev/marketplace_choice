import streamlit as st
from liste_marketplaces import (ajouter_details, charger_donnees,
                                charger_referentiel, filtrer_marketplaces)

st.set_page_config(page_title="Marketplace Choice", layout="wide")

data = charger_donnees()
referentiel = charger_referentiel()

# Tranches de panier moyen : la position dans la liste donne le segment (1 à 4)
PANIERS = {
    "Maison & Habitat": ["0-499", "500-999", "1000-1499", "1500+"],
    "Mode & Chaussures": ["0-49", "50-99", "100-199", "200+"],
    "Bébé & Enfants": ["0-99", "100-199", "200-499", "500+"],
    "Sport": ["0-49", "50-149", "150-299", "300+"],
    "Beauté & Santé": ["0-99", "100-199", "200-499", "500+"],
    "DIY & Jardin": ["0-499", "500-999", "1000-1499", "1500+"],
    "High-Tech & Électroménager": ["0-99", "100-299", "300-699", "700+"],
}
TYPES = {
    "Un mixte des deux": (1, 2, 3, 4),
    "Marketplaces Généralistes": (1, 2),
    "Marketplaces Spécialisées": (3, 4),
}
COLONNES = {
    "site": "Marketplace", "pays": "Pays", "score_100": "Score /100", "avis": "Avis",
    "visites_mois_M": "Visites/mois (M)", "dropshipping": "Dropshipping",
    "channable": "Channable", "commission_pct": "Commission (%)",
    "abonnement_mois_eur": "Abonnement (€/mois)", "notes": "À savoir", "source": "Source",
}


def tableau(df):
    st.dataframe(
        df[list(COLONNES)].rename(columns=COLONNES), hide_index=True, use_container_width=True,
        column_config={
            "Score /100": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d"),
            "Source": st.column_config.LinkColumn(),
        },
    )


st.title("Trouvez votre marketplace idéale 🎯")
st.markdown("Vous allez pouvoir savoir quelles sont les marketplaces qui répondent le plus à vos produits.")

onglet_choix, onglet_tout = st.tabs(["Par produit", "Classement complet"])

with onglet_choix:
    c1, c2, c3 = st.columns(3)
    categorie = c1.selectbox("Catégorie", list(PANIERS))
    panier = c2.selectbox("Panier moyen (€)", PANIERS[categorie])
    type_choisi = c3.selectbox("Type de marketplace", list(TYPES))
    f1, f2, f3 = st.columns(3)
    hors_france = f1.checkbox("Hors France uniquement", value=True)
    channable = f2.checkbox("Compatible Channable uniquement", value=False)
    sans_interdit = f3.checkbox("Masquer si dropshipping interdit", value=True)

    segment = PANIERS[categorie].index(panier) + 1
    resultat = filtrer_marketplaces(categorie, segment, TYPES[type_choisi], data)
    details, sans_fiche = ajouter_details(resultat, referentiel, hors_france, channable, sans_interdit)

    if details.empty and not sans_fiche:
        st.write("Aucune marketplace ne correspond à vos critères de sélection.")
    if not details.empty:
        tableau(details)
    if sans_fiche:
        st.caption("Aussi dans la liste, sans fiche détaillée (non filtrées) : " + ", ".join(sans_fiche))

with onglet_tout:
    tableau(referentiel.sort_values("score_100", ascending=False))
    st.caption("Les poids du score se changent dans l'onglet « Critères » du fichier Excel.")
