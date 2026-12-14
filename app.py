import streamlit as st
import os
import json
import datetime

# ============================================
# CONFIGURATION GÉNÉRALE
# ============================================

LISTE_MATIERES = ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]

DOSSIER_AGENDA = "agenda"
FICHIER_EXAMENS = os.path.join(DOSSIER_AGENDA, "examens.json")

# ============================================
# FONCTIONS POUR L'AGENDA (lecture/écriture JSON)
# ============================================

def charger_examens():
    """Lit le fichier JSON et renvoie la liste des examens.
    Si le fichier n'existe pas encore, renvoie une liste vide."""
    if not os.path.exists(FICHIER_EXAMENS):
        return []
    with open(FICHIER_EXAMENS, "r", encoding="utf-8") as f:
        return json.load(f)

def sauvegarder_examens(liste_examens):
    """Écrit la liste des examens dans le fichier JSON."""
    os.makedirs(DOSSIER_AGENDA, exist_ok=True)
    with open(FICHIER_EXAMENS, "w", encoding="utf-8") as f:
        json.dump(liste_examens, f, ensure_ascii=False, indent=2)

# ============================================
# TITRE PRINCIPAL
# ============================================

st.title("📚 Organisation Scolaire de Marius")

# ============================================
# NAVIGATION (menu dans la barre latérale)
# ============================================

page = st.sidebar.radio(
    "Navigation",
    ["📂 Mes cours", "🗓️ Agenda Examens"]
)

# ============================================
# PAGE 1 : MES COURS (Palier 1, inchangé)
# ============================================

if page == "📂 Mes cours":

    st.write("Bienvenue dans ton espace personnel pour organiser tes cours et tes révisions !")
    st.success("L'application fonctionne correctement !")

    matiere = st.selectbox("Choisis la matière :", LISTE_MATIERES)

    with st.form("formulaire_ajout_cours"):
        fichier = st.file_uploader("Dépose ton cours ici (PDF ou photo) :", type=["pdf", "jpg", "jpeg", "png"])
        date_cours = st.date_input("📅 Date du cours :")
        commentaire = st.text_area("💬 Commentaire (optionnel) :", placeholder="Ex : chapitre sur les marchés, à revoir avant le contrôle")
        bouton_envoyer = st.form_submit_button("💾 Enregistrer le cours")

    if bouton_envoyer:
        if fichier is not None:
            dossier_matiere = os.path.join("cours", matiere)
            os.makedirs(dossier_matiere, exist_ok=True)
            chemin_fichier = os.path.join(dossier_matiere, fichier.name)

            with open(chemin_fichier, "wb") as f:
                f.write(fichier.getbuffer())

            with open(chemin_fichier + ".infos.txt", "w", encoding="utf-8") as f:
                f.write(f"Date du cours : {date_cours}\n")
                f.write(f"Commentaire : {commentaire}\n")

            st.success(f"✅ Fichier '{fichier.name}' enregistré pour {matiere} !")
        else:
            st.warning("⚠️ Merci de déposer un fichier avant d'enregistrer.")

    st.subheader(f"📂 Tes cours en {matiere}")

    dossier_matiere = os.path.join("cours", matiere)

    if os.path.exists(dossier_matiere):
        fichiers = [
            f for f in os.listdir(dossier_matiere)
            if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")
        ]

        if fichiers:
            for nom_fichier in fichiers:
                chemin_fichier = os.path.join(dossier_matiere, nom_fichier)
                chemin_infos = chemin_fichier + ".infos.txt"
                chemin_resume = chemin_fichier + ".resume.txt"

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(f"📄 {nom_fichier}")
                    if os.path.exists(chemin_infos):
                        with open(chemin_infos, "r", encoding="utf-8") as f:
                            contenu_infos = f.read()
                        st.caption(contenu_infos.replace("\n", " — "))

                with col2:
                    if st.button("🗑️ Supprimer", key=f"suppr_{matiere}_{nom_fichier}"):
                        os.remove(chemin_fichier)
                        if os.path.exists(chemin_infos):
                            os.remove(chemin_infos)
                        if os.path.exists(chemin_resume):
                            os.remove(chemin_resume)
                        st.success(f"🗑️ '{nom_fichier}' supprimé !")
                        st.rerun()

                with st.expander("📝 Résumé et exercices (Claude)"):
                    contenu_resume_existant = ""
                    if os.path.exists(chemin_resume):
                        with open(chemin_resume, "r", encoding="utf-8") as f:
                            contenu_resume_existant = f.read()

                    cle_mode_edition = f"edition_{matiere}_{nom_fichier}"
                    if cle_mode_edition not in st.session_state:
                        st.session_state[cle_mode_edition] = not bool(contenu_resume_existant)

                    if st.session_state[cle_mode_edition]:
                        nouveau_resume = st.text_area(
                            "Colle ici le résumé de Claude :",
                            value=contenu_resume_existant,
                            key=f"resume_{matiere}_{nom_fichier}",
                            height=200
                        )
                        if st.button("💾 Enregistrer le résumé", key=f"save_resume_{matiere}_{nom_fichier}"):
                            with open(chemin_resume, "w", encoding="utf-8") as f:
                                f.write(nouveau_resume)
                            st.session_state[cle_mode_edition] = False
                            st.success("✅ Résumé enregistré !")
                            st.rerun()
                    else:
                        st.markdown(contenu_resume_existant)
                        if st.button("✏️ Modifier le résumé", key=f"edit_resume_{matiere}_{nom_fichier}"):
                            st.session_state[cle_mode_edition] = True
                            st.rerun()

                st.divider()
        else:
            st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")
    else:
        st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")

# ============================================
# PAGE 2 : AGENDA EXAMENS (Palier 2, nouveau)
# ============================================

else:
    st.header("🗓️ Agenda des Examens")

    # --- Formulaire d'ajout d'un examen ---
    with st.form("formulaire_ajout_examen"):
        matiere_examen = st.selectbox("Matière de l'examen :", LISTE_MATIERES, key="matiere_examen")
        date_examen = st.date_input("📅 Date de l'examen :", key="date_examen")
        commentaire_examen = st.text_input("💬 Précision (optionnel) :", placeholder="Ex : contrôle sur le chapitre 3")
        bouton_ajouter_examen = st.form_submit_button("➕ Ajouter cet examen")

    if bouton_ajouter_examen:
        liste_examens = charger_examens()
        liste_examens.append({
            "matiere": matiere_examen,
            "date": str(date_examen),
            "commentaire": commentaire_examen
        })
        sauvegarder_examens(liste_examens)
        st.success(f"✅ Examen de {matiere_examen} ajouté pour le {date_examen} !")
        st.rerun()

    st.divider()

    # --- Affichage de la liste des examens ---
    liste_examens = charger_examens()

    if liste_examens:
        aujourd_hui = datetime.date.today()

        # On trie les examens du plus proche au plus loin
        liste_examens_triee = sorted(liste_examens, key=lambda e: e["date"])

        for index, examen in enumerate(liste_examens_triee):
            date_examen_obj = datetime.date.fromisoformat(examen["date"])
            jours_restants = (date_examen_obj - aujourd_hui).days

            # Détermination du message et de la couleur selon l'urgence
            if jours_restants < 0:
                emoji = "⚪"
                message = f"Examen de {examen['matiere']} passé le {date_examen_obj.strftime('%d/%m/%Y')}"
            elif jours_restants == 0:
                emoji = "🔴"
                message = f"C'est aujourd'hui : contrôle de {examen['matiere']} !"
            elif jours_restants == 1:
                emoji = "🔴"
                message = f"Plus qu'1 jour avant le contrôle de {examen['matiere']} !"
            elif jours_restants <= 3:
                emoji = "🔴"
                message = f"Plus que {jours_restants} jours avant le contrôle de {examen['matiere']} !"
            elif jours_restants <= 7:
                emoji = "🟠"
                message = f"Plus que {jours_restants} jours avant le contrôle de {examen['matiere']} !"
            else:
                emoji = "🟢"
                message = f"Plus que {jours_restants} jours avant le contrôle de {examen['matiere']} !"

            col1, col2 = st.columns([5, 1])

            with col1:
                st.write(f"{emoji} **{message}**")
                legende = f"📅 {date_examen_obj.strftime('%d/%m/%Y')}"
                if examen["commentaire"]:
                    legende += f" — {examen['commentaire']}"
                st.caption(legende)

            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_examen_{index}"):
                    liste_examens.remove(examen)
                    sauvegarder_examens(liste_examens)
                    st.success("🗑️ Examen supprimé !")
                    st.rerun()

            st.divider()
    else:
        st.info("Aucun examen enregistré pour l'instant. Ajoute ton premier examen ci-dessus !")