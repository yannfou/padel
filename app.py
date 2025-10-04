import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

# -------------------------------
# Sidebar : saisie des équipes et paramètres
st.sidebar.header("Configuration du tournoi")
equipes = []
for i in range(1, 13):
    nom = st.sidebar.text_input(f"Nom de l'équipe {i}", f"Equipe {i}")
    equipes.append(nom)

st.sidebar.header("Paramètres du tournoi")
heure_debut = st.sidebar.time_input("Heure de début du tournoi", value=datetime.strptime("09:00", "%H:%M").time())
duree_match = timedelta(minutes=45)
terrains = st.sidebar.number_input("Nombre de terrains", min_value=1, max_value=4, value=2)

# -------------------------------
# Dictionnaires de résultats
resultats_prelim = {}
resultats_principal = {}
resultats_consolante = {}
resultats_3e_place_consolante = {}
resultats_3e_place_principal = {}
resultats_mini_quarts = {}

# -------------------------------
# Fonction pour générer horaires par « vague » de matchs
def generer_horaires_par_vague(matchs, heure_depart, duree, terrains=2):
    """
    Retourne une liste d'horaires pour chaque match, en respectant le nombre de terrains par créneau.
    Tous les matchs dans le même créneau ont le même horaire.
    """
    horaires = []
    current = heure_depart
    i = 0
    while i < len(matchs):
        nb_matchs = min(terrains, len(matchs) - i)
        for j in range(nb_matchs):
            horaires.append(current.strftime("%H:%M"))
        i += nb_matchs
        current += duree
    return horaires, current

# -------------------------------
# Fonction générique pour saisir les scores avec horaires
def saisir_scores(matchs, resultats, prefix, horaires=None):
    for i, (e1, e2) in enumerate(matchs):
        if not e1 or not e2:
            continue
        cols = st.columns([2,1,1,2,1])
        cols[0].write(e1)
        score1 = cols[1].number_input("", 0, 99, key=f"{prefix}_{i}_1")
        score2 = cols[2].number_input("", 0, 99, key=f"{prefix}_{i}_2")
        cols[3].write(e2)
        if horaires:
            cols[4].write(horaires[i])
        if score1 > score2:
            resultats[f"{prefix}_{i}"] = {"gagnant": e1, "perdant": e2}
        elif score2 > score1:
            resultats[f"{prefix}_{i}"] = {"gagnant": e2, "perdant": e1}
        else:
            resultats[f"{prefix}_{i}"] = {}

# -------------------------------
st.title("Tournoi de Padel")
current_time = datetime.combine(datetime.today(), heure_debut)

# -------------------------------
# Tour préliminaire
st.header("Tour préliminaire")
prelim_matches = [(equipes[4], equipes[5]),
                  (equipes[6], equipes[7]),
                  (equipes[8], equipes[9]),
                  (equipes[10], equipes[11])]
horaires_prelim, current_time = generer_horaires_par_vague(prelim_matches, current_time, duree_match, terrains)
saisir_scores(prelim_matches, resultats_prelim, "Prelim", horaires_prelim)

gagnants_prelim = [resultats_prelim.get(f"Prelim_{i}", {}).get("gagnant") for i in range(4)]
perdants_prelim = [resultats_prelim.get(f"Prelim_{i}", {}).get("perdant") for i in range(4)]

# -------------------------------
# 1/4 de finale tableau principal
st.header("1/4 de finale - Tableau Principal")
if all(gagnants_prelim):
    quart_matches = [(equipes[0], gagnants_prelim[0]),
                     (equipes[1], gagnants_prelim[1]),
                     (equipes[2], gagnants_prelim[2]),
                     (equipes[3], gagnants_prelim[3])]
    horaires_quart, current_time = generer_horaires_par_vague(quart_matches, current_time, duree_match, terrains)
    saisir_scores(quart_matches, resultats_principal, "Quart", horaires_quart)

gagnants_quarts = [resultats_principal.get(f"Quart_{i}", {}).get("gagnant") for i in range(4)]
perdants_quarts = [resultats_principal.get(f"Quart_{i}", {}).get("perdant") for i in range(4)]

# -------------------------------
# Mini-tableau des perdants des 1/4
st.header("Mini-tableau des perdants des 1/4")
if all(perdants_quarts):
    mini_quarts = [(perdants_quarts[0], perdants_quarts[1]),
                   (perdants_quarts[2], perdants_quarts[3])]
    horaires_mini1, current_time = generer_horaires_par_vague(mini_quarts, current_time, duree_match, terrains)
    saisir_scores(mini_quarts, resultats_mini_quarts, "Mini_Quart", horaires_mini1)

    # Match pour 5/6 et 7/8
    gagnants_mini = [resultats_mini_quarts.get("Mini_Quart_0", {}).get("gagnant"),
                     resultats_mini_quarts.get("Mini_Quart_1", {}).get("gagnant")]
    perdants_mini = [resultats_mini_quarts.get("Mini_Quart_0", {}).get("perdant"),
                     resultats_mini_quarts.get("Mini_Quart_1", {}).get("perdant")]

    if all(gagnants_mini):
        matchs_5_6 = [(gagnants_mini[0], gagnants_mini[1])]
        horaires_5_6, current_time = generer_horaires_par_vague(matchs_5_6, current_time, duree_match, terrains)
        saisir_scores(matchs_5_6, resultats_consolante, "5_6", horaires_5_6)

    if all(perdants_mini):
        matchs_7_8 = [(perdants_mini[0], perdants_mini[1])]
        horaires_7_8, current_time = generer_horaires_par_vague(matchs_7_8, current_time, duree_match, terrains)
        saisir_scores(matchs_7_8, resultats_consolante, "7_8", horaires_7_8)

# -------------------------------
# 1/2 finale consolante
st.header("1/2 finale - Consolante")
if len(perdants_prelim) == 4:
    demi_cons = [(perdants_prelim[0], perdants_prelim[1]),
                 (perdants_prelim[2], perdants_prelim[3])]
    horaires_cons, current_time = generer_horaires_par_vague(demi_cons, current_time, duree_match, terrains)
    for i, m in enumerate(demi_cons):
        saisir_scores([m], resultats_consolante, f"Demi_Cons_{i}", [horaires_cons[i]])

gagnants_demi_cons = [resultats_consolante.get("Demi_Cons_0_0", {}).get("gagnant"),
                      resultats_consolante.get("Demi_Cons_1_0", {}).get("gagnant")]
perdants_demi_cons = [resultats_consolante.get("Demi_Cons_0_0", {}).get("perdant"),
                      resultats_consolante.get("Demi_Cons_1_0", {}).get("perdant")]

# -------------------------------
# 1/2 finale tableau principal
st.header("1/2 finale - Tableau Principal")
if all(gagnants_quarts):
    demi_matches = [(gagnants_quarts[0], gagnants_quarts[1]),
                    (gagnants_quarts[2], gagnants_quarts[3])]
    horaires_demi, current_time = generer_horaires_par_vague(demi_matches, current_time, duree_match, terrains)
    saisir_scores(demi_matches, resultats_principal, "Demi", horaires_demi)

gagnants_demi = [resultats_principal.get(f"Demi_{i}", {}).get("gagnant") for i in range(2)]
perdants_demi = [resultats_principal.get(f"Demi_{i}", {}).get("perdant") for i in range(2)]

# -------------------------------
# Matchs pour les 3e places (simultanés)
troisieme_main_match = (perdants_demi[0], perdants_demi[1])
petite_cons_match = (perdants_demi_cons[0], perdants_demi_cons[1])

st.header("3e place - Tableau Principal et Consolante")
matchs_3e_place = [troisieme_main_match, petite_cons_match]
horaires_3e, current_time = generer_horaires_par_vague(matchs_3e_place, current_time, duree_match, terrains)
saisir_scores([troisieme_main_match], resultats_3e_place_principal, "3e_place", [horaires_3e[0]])
saisir_scores([petite_cons_match], resultats_3e_place_consolante, "Consolante_3e", [horaires_3e[1]])

# -------------------------------
# Matchs finales (simultanés)
finale_main_match = (gagnants_demi[0], gagnants_demi[1])
finale_cons_match = (gagnants_demi_cons[0], gagnants_demi_cons[1])

st.header("Finale - Tableau Principal et Consolante")
matchs_finale = [finale_main_match, finale_cons_match]
horaires_finale, current_time = generer_horaires_par_vague(matchs_finale, current_time, duree_match, terrains)
saisir_scores([finale_main_match], resultats_principal, "Finale", [horaires_finale[0]])
saisir_scores([finale_cons_match], resultats_consolante, "Consolante_Finale", [horaires_finale[1]])

# -------------------------------
# Classement intégral
st.header("Classement intégral")
classement = []

# 1er et 2e
finale_main_res = resultats_principal.get("Finale_0", {})
if finale_main_res.get("gagnant"):
    classement.append(finale_main_res["gagnant"])
if finale_main_res.get("perdant"):
    classement.append(finale_main_res["perdant"])

# 3e et 4e
troisieme_main_res = resultats_3e_place_principal.get("3e_place_0", {})
if troisieme_main_res.get("gagnant"):
    classement.append(troisieme_main_res["gagnant"])
if troisieme_main_res.get("perdant"):
    classement.append(troisieme_main_res["perdant"])

# 5e à 8e
places_5_6 = resultats_consolante.get("5_6_0", {})
if places_5_6.get("gagnant"):
    classement.append(places_5_6["gagnant"])
if places_5_6.get("perdant"):
    classement.append(places_5_6["perdant"])
places_7_8 = resultats_consolante.get("7_8_0", {})
if places_7_8.get("gagnant"):
    classement.append(places_7_8["gagnant"])
if places_7_8.get("perdant"):
    classement.append(places_7_8["perdant"])

# 9e à 12e
cons_finale_res = resultats_consolante.get("Consolante_Finale_0", {})
if cons_finale_res.get("gagnant"):
    classement.append(cons_finale_res["gagnant"])
if cons_finale_res.get("perdant"):
    classement.append(cons_finale_res["perdant"])
cons_petite_res = resultats_3e_place_consolante.get("Consolante_3e_0", {})
if cons_petite_res.get("gagnant"):
    classement.append(cons_petite_res["gagnant"])
if cons_petite_res.get("perdant"):
    classement.append(cons_petite_res["perdant"])

# Ajouter les équipes restantes si certaines n'ont pas joué
for e in equipes:
    if e not in classement:
        classement.append(e)

# Affichage
df_classement = pd.DataFrame({
    "Rang": range(1, len(classement)+1),
    "Equipe": classement
})
st.table(df_classement)
