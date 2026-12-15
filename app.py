import streamlit as st
import os
import json
import datetime

# ===================== CONSTANTES =====================

LISTE_MATIERES = ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]

DOSSIER_COURS = "cours"
DOSSIER_AGENDA = "agenda"
FICHIER_EXAMENS = os.path.join(DOSSIER_AGENDA, "examens.json")

JOURS_SEMAINE = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

COULEURS_MATIERES = {
    "Management": "🟦",
    "Droit": "🟪",
    "Économie": "🟧",
    "Sciences de Gestion": "🟩",
    "Français": "🟨",
    "Maths": "🟥",
    "Espagnol": "🟫",
}

# ===================== FONCTIONS UTILES =====================

def creer_dossiers():
    if not os.path.exists(DOSSIER_COURS):
        os.makedirs(DOSSIER_COURS)
    for matiere in LISTE_MATIERES:
        chemin = os.path.join(DOSSIER_COURS, matiere)
        if not os.path.exists(chemin):
            os.makedirs(chemin)
    if not os.path.exists(DOSSIER_AGENDA):
        os.makedirs(DOSSIER_AGENDA)

creer_dossiers()


def charger_examens():
    if not os.path.exists(FICHIER_EXAMENS):
        return []
    with open(FICHIER_EXAMENS, "r", encoding="utf-8") as f:
        return json.load(f)


def sauvegarder_examens(liste_examens):
    with open(FICHIER_EXAMENS, "w", encoding="utf-8") as f:
        json.dump(liste_examens, f, ensure_ascii=False, indent=2)


def lister_cours_matiere(matiere):
    dossier = os.path.join(DOSSIER_COURS, matiere)
    if not os.path.exists(dossier):
        return []
    fichiers = os.listdir(dossier)
    cours = [
        f for f in fichiers
        if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")
    ]
    return cours


def formater_date(date_obj):
    jour_nom = JOURS_SEMAINE[date_obj.weekday()]
    return f"{jour_nom} {date_obj.strftime('%d/%m/%Y')}"


def generer_planning():
    examens = charger_examens()
    aujourd_hui = datetime.date.today()
    planning = []

    for examen in examens:
        date_examen = datetime.date.fromisoformat(examen["date"])
        jours_restants = (date_examen - aujourd_hui).days

        if jours_restants <= 0:
            continue

        matiere = examen["matiere"]
        cours_matiere = lister_cours_matiere(matiere)

        if len(cours_matiere) == 0:
            continue

        nb_cours = len(cours_matiere)
        nb_creneaux = nb_cours + 1
        pas = jours_restants / nb_creneaux

        for i, nom_cours in enumerate(cours_matiere):
            jour_seance = aujourd_hui + datetime.timedelta(days=round(pas * (i + 1)))
            if jour_seance >= date_examen:
                jour_seance = date_examen - datetime.timedelta(days=1)
            planning.append({
                "date": jour_seance,
                "matiere": matiere,
                "action": f"Réviser : {nom_cours}",
            })

        planning.append({
            "date": date_examen - datetime.timedelta(days=1),
            "matiere": matiere,
            "action": "🔁 Révision générale avant l'examen",
        })

    planning_trie = sorted(planning, key=lambda p: p["date"])
    return planning_trie


# ===================== CONFIGURATION DE LA PAGE =====================

st.set_page_config(page_title="Organisation de Marius", page_icon="📚")

st.title("📚 Organisation Scolaire de Marius")

page = st.sidebar.radio("Navigation", ["📂 Mes cours", "🗓️ Agenda Examens", "📋 Planning de Révisions"])

# ===================== PAGE 1 : MES COURS =====================

if page == "📂 Mes cours":
    st.header("📂 Mes cours")

    with st.form("formulaire_ajout_cours"):
        matiere_choisie = st.selectbox("Matière :", LISTE_MATIERES, key="matiere_cours")
        fichier_upload = st.file_uploader("📎 Choisis un fichier (PDF, photo)", type=["pdf", "jpg", "jpeg", "png"])
        date_cours = st.date_input("📅 Date du cours :", key="date_cours")
        commentaire_cours = st.text_input("💬 Commentaire (optionnel) :", placeholder="Ex : chapitre 3 sur le droit du travail")
        valider_cours = st.form_submit_button("➕ Ajouter ce cours")

    if valider_cours:
        if fichier_upload is not None:
            dossier_matiere = os.path.join(DOSSIER_COURS, matiere_choisie)
            chemin_fichier = os.path.join(dossier_matiere, fichier_upload.name)

            with open(chemin_fichier, "wb") as f:
                f.write(fichier_upload.getbuffer())

            chemin_infos = chemin_fichier + ".infos.txt"
            with open(chemin_infos, "w", encoding="utf-8") as f:
                f.write(f"{date_cours}\n{commentaire_cours}")

            st.success(f"✅ Cours « {fichier_upload.name} » ajouté dans {matiere_choisie} !")
            st.rerun()
        else:
            st.warning("⚠️ Choisis un fichier avant de valider.")

    st.divider()

    matiere_affichee = st.selectbox("📁 Voir les cours de :", LISTE_MATIERES, key="matiere_affichage")
    liste_fichiers = lister_cours_matiere(matiere_affichee)

    if len(liste_fichiers) == 0:
        st.info(f"Aucun cours enregistré pour {matiere_affichee} pour l'instant.")
    else:
        for nom_fichier in liste_fichiers:
            chemin_fichier = os.path.join(DOSSIER_COURS, matiere_affichee, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            infos_texte = ""
            if os.path.exists(chemin_infos):
                with open(chemin_infos, "r", encoding="utf-8") as f:
                    infos_texte = f.read()

            colonne_nom, colonne_suppr = st.columns([4, 1])

            with colonne_nom:
                st.markdown(f"**📄 {nom_fichier}**")
                if infos_texte:
                    st.caption(infos_texte.replace("\n", " — "))

            with colonne_suppr:
                if st.button("🗑️ Supprimer", key=f"suppr_{matiere_affichee}_{nom_fichier}"):
                    os.remove(chemin_fichier)
                    if os.path.exists(chemin_infos):
                        os.remove(chemin_infos)
                    if os.path.exists(chemin_resume):
                        os.remove(chemin_resume)
                    st.rerun()

            cle_edition = f"edition_{matiere_affichee}_{nom_fichier}"

            with st.expander("📝 Résumé / Exercices (collé depuis Claude.ai)"):
                resume_existant = ""
                if os.path.exists(chemin_resume):
                    with open(chemin_resume, "r", encoding="utf-8") as f:
                        resume_existant = f.read()

                mode_edition = st.session_state.get(cle_edition, False)

                if mode_edition or resume_existant == "":
                    nouveau_resume = st.text_area(
                        "Colle ici le résumé ou les exercices :",
                        value=resume_existant,
                        key=f"textarea_{matiere_affichee}_{nom_fichier}",
                        height=200,
                    )
                    if st.button("💾 Enregistrer", key=f"save_{matiere_affichee}_{nom_fichier}"):
                        with open(chemin_resume, "w", encoding="utf-8") as f:
                            f.write(nouveau_resume)
                        st.session_state[cle_edition] = False
                        st.rerun()
                else:
                    st.markdown(resume_existant)
                    if st.button("✏️ Modifier le résumé", key=f"modif_{matiere_affichee}_{nom_fichier}"):
                        st.session_state[cle_edition] = True
                        st.rerun()

# ===================== PAGE 2 : AGENDA EXAMENS =====================

elif page == "🗓️ Agenda Examens":
    st.header("🗓️ Agenda des Examens")

    with st.form("formulaire_ajout_examen"):
        matiere_examen = st.selectbox("Matière de l'examen :", LISTE_MATIERES, key="matiere_examen")
        date_examen = st.date_input("📅 Date de l'examen :", key="date_examen")
        commentaire_examen = st.text_input("💬 Précision (optionnel) :", placeholder="Ex : contrôle sur le chapitre 3")
        valider_examen = st.form_submit_button("➕ Ajouter cet examen")

    if valider_examen:
        examens = charger_examens()
        examens.append({
            "matiere": matiere_examen,
            "date": str(date_examen),
            "commentaire": commentaire_examen,
        })
        sauvegarder_examens(examens)
        st.success("✅ Examen ajouté à l'agenda !")
        st.rerun()

    st.divider()

    examens = charger_examens()

    if len(examens) == 0:
        st.info("Aucun examen enregistré pour l'instant. Utilise le formulaire ci-dessus pour en ajouter un.")
    else:
        examens_tries = sorted(examens, key=lambda e: e["date"])
        aujourd_hui = datetime.date.today()

        for index, examen in enumerate(examens_tries):
            date_examen_obj = datetime.date.fromisoformat(examen["date"])
            jours_restants = (date_examen_obj - aujourd_hui).days

            if jours_restants < 0:
                pastille = "⚪"
                texte_jours = f"passé le {date_examen_obj.strftime('%d/%m/%Y')}"
            elif jours_restants == 0:
                pastille = "🔴"
                texte_jours = "C'est aujourd'hui !"
            elif jours_restants == 1:
                pastille = "🔴"
                texte_jours = "Plus qu'1 jour !"
            elif jours_restants <= 3:
                pastille = "🔴"
                texte_jours = f"Plus que {jours_restants} jours"
            elif jours_restants <= 7:
                pastille = "🟠"
                texte_jours = f"Plus que {jours_restants} jours"
            else:
                pastille = "🟢"
                texte_jours = f"Plus que {jours_restants} jours"

            colonne_info, colonne_suppr = st.columns([4, 1])

            with colonne_info:
                st.markdown(f"{pastille} **{examen['matiere']}** — {texte_jours}")
                legende = f"📅 {date_examen_obj.strftime('%d/%m/%Y')}"
                if examen.get("commentaire"):
                    legende += f" — {examen['commentaire']}"
                st.caption(legende)

            with colonne_suppr:
                if st.button("🗑️ Supprimer", key=f"suppr_examen_{index}"):
                    examens.remove(examen)
                    sauvegarder_examens(examens)
                    st.rerun()

            st.divider()

# ===================== PAGE 3 : PLANNING DE REVISIONS =====================

else:
    st.header("📋 Planning de Révisions")
    st.caption("Ce planning est généré automatiquement à partir de tes examens et de tes cours enregistrés.")

    planning = generer_planning()

    if len(planning) == 0:
        st.info(
            "Aucun planning pour l'instant. Pour qu'un planning apparaisse ici, il faut :\n\n"
            "- un examen à venir dans l'agenda 🗓️\n"
            "- au moins un cours enregistré dans cette matière 📂"
        )
    else:
        date_precedente = None
        for seance in planning:
            if seance["date"] != date_precedente:
                st.subheader(formater_date(seance["date"]))
                date_precedente = seance["date"]

            couleur_matiere = COULEURS_MATIERES.get(seance["matiere"], "⬜")
            st.markdown(f"{couleur_matiere} **{seance['matiere']}** — {seance['action']}")