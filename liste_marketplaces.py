import pandas as pd

FICHIER = "data_marketplaces.xlsx"


def charger_donnees(chemin_fichier=FICHIER):
    df = pd.read_excel(chemin_fichier, sheet_name="Feuil1")
    for col in ("categorie", "marketplaces"):
        df[col] = df[col].str.strip()
    return df


def charger_referentiel(chemin_fichier=FICHIER):
    """Une ligne par site : pays, trafic, dropshipping, frais, score."""
    return pd.read_excel(chemin_fichier, sheet_name="Marketplaces")


def filtrer_marketplaces(categorie, segment, type_marketplaces, data):
    res = data[(data["categorie"] == categorie) & (data["segment_marketplaces"] == segment)]
    if type_marketplaces != (0,):
        res = res[res["types_marketplaces"].isin(type_marketplaces)]
    return res[["categorie", "marketplaces"]]


def ajouter_details(resultat, referentiel, hors_france=True, channable=False, sans_interdit=True):
    """Croise la liste filtrée avec le référentiel.

    Renvoie (détails triés par score, marketplaces sans fiche dans le référentiel).
    """
    noms = resultat["marketplaces"].drop_duplicates()
    fiches = referentiel[referentiel["marketplace"].isin(noms)]
    sans_fiche = sorted(set(noms) - set(referentiel["marketplace"]))
    if hors_france:
        fiches = fiches[fiches["francaise"] != "Oui"]
    if channable:
        fiches = fiches[fiches["channable"] == "Oui"]
    if sans_interdit:
        fiches = fiches[fiches["dropshipping"] != "Interdit"]
    return fiches.sort_values("score_100", ascending=False), sans_fiche
