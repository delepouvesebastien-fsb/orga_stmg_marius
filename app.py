import streamlit as st
import os
import json
from datetime import date, datetime, timedelta

# ========== CONFIGURATION ==========

LISTE_MATIERES = ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]

DOSSIER_COURS = "cours"
DOSSIER_AGENDA = "agenda"
DOSSIER_EXERCICES = "exercices"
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

# ========== FONCTIONS UTILES ==========

def creer_dossiers():
    os.makedirs(DOSSIER_AGENDA, exist_ok=True)
    for matiere in LISTE_MATIERES:
        os.makedirs(os.path.join(DOSSIER_COURS, matiere), exist_ok=True)
        os.makedirs(os.path.join(DOSSIER_EXERCICES, matiere), exist_ok=True)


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
    cours = [f for f in fichiers if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")]
    return cours


def formater_date(date_obj):
    jour_semaine = JOURS_SEMAINE[date_obj.weekday()]
    return f"{jour_semaine} {date_obj.strftime('%d/%m/%Y')}"


def generer_planning():
    examens = charger_examens()
    aujourd_hui = date.today()
    planning = []

    for examen in examens:
        date_examen = datetime.strptime(examen["date"], "%Y-%m-%d").date()
        jours_restants = (date_examen - aujourd_hui).days

        if jours_restants <= 0:
            continue

        matiere = examen["matiere"]
        liste_cours = lister_cours_matiere(matiere)
        nb_cours = len(liste_cours)

        if nb_cours == 0:
            continue

        nb_creneaux = nb_cours + 1
        pas = jours_restants / nb_creneaux

        for i, nom_cours in enumerate(liste_cours):
            jours_a_ajouter = round(pas * (i + 1))
            date_seance = aujourd_hui + timedelta(days=jours_a_ajouter)

            if date_seance >= date_examen:
                date_seance = date_examen - timedelta(days=1)

            planning.append({
                "date": date_seance,
                "matiere": matiere,
                "action": f"Réviser : {nom_cours}"
            })

        date_veille = date_examen - timedelta(days=1)
        planning.append({
            "date": date_veille,
            "matiere": matiere,
            "action": "🔁 Révision générale avant l'examen"
        })

    planning.sort(key=lambda x: x["date"])
    return planning


def parser_exercices(texte):
    blocs = texte.strip().split("\n\n")
    questions = []
    for bloc in blocs:
        lignes = bloc.strip().split("\n")
        question = ""
        reponse = ""
        for ligne in lignes:
            if ligne.startswith("Q:"):
                question = ligne[2:].strip()
            elif ligne.startswith("R:"):
                reponse = ligne[2:].strip()
        if question and reponse:
            questions.append({
                "question": question,
                "reponse": reponse,
                "statut": "non_fait"
            })
    return questions


def lister_quiz_matiere(matiere):
    dossier = os.path.join(DOSSIER_EXERCICES, matiere)
    if not os.path.exists(dossier):
        return []
    fichiers = [f for f in os.listdir(dossier) if f.endswith(".json")]
    return fichiers


def charger_quiz(matiere, nom_fichier):
    chemin = os.path.join(DOSSIER_EXERCICES, matiere, nom_fichier)
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


def sauvegarder_quiz(matiere, nom_fichier, quiz):
    chemin = os.path.join(DOSSIER_EXERCICES, matiere, nom_fichier)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(quiz, f, ensure_ascii=False, indent=2)


def calculer_statistiques():
    stats_par_matiere = {}
    total_global = {"non_fait": 0, "reussi": 0, "a_revoir": 0, "total": 0}

    for matiere in LISTE_MATIERES:
        fichiers_quiz = lister_quiz_matiere(matiere)
        stats = {"non_fait": 0, "reussi": 0, "a_revoir": 0, "total": 0}

        for nom_fichier in fichiers_quiz:
            quiz = charger_quiz(matiere, nom_fichier)
            for question in quiz["questions"]:
                statut = question["statut"]
                stats[statut] += 1
                stats["total"] += 1

        if stats["total"] > 0:
            stats_par_matiere[matiere] = stats
            total_global["non_fait"] += stats["non_fait"]
            total_global["reussi"] += stats["reussi"]
            total_global["a_revoir"] += stats["a_revoir"]
            total_global["total"] += stats["total"]

    return stats_par_matiere, total_global


# ========== CONFIGURATION DE LA PAGE ==========

st.set_page_config(page_title="Organisation de Marius", page_icon="📚")
creer_dossiers()

st.title("📚 Organisation Scolaire de Marius")

page = st.sidebar.radio(
    "Navigation",
    ["📂 Mes cours", "🗓️ Agenda Examens", "📋 Planning de Révisions", "📝 Exercices & Quiz", "📊 Progression"]
)

# ========== PAGE : MES COURS ==========

if page == "📂 Mes cours":
    st.header("📂 Mes cours")

    matiere_choisie = st.selectbox("Choisis une matière", LISTE_MATIERES)

    st.subheader(f"Ajouter un cours en {matiere_choisie}")

    with st.form("formulaire_ajout_cours"):
        fichier_upload = st.file_uploader("Choisis un fichier (PDF ou photo)", type=["pdf", "jpg", "jpeg", "png"])
        date_cours = st.date_input("Date du cours", value=date.today())
        commentaire = st.text_input("Commentaire (optionnel)")
        bouton_ajouter = st.form_submit_button("Ajouter le cours")

    if bouton_ajouter and fichier_upload is not None:
        dossier_matiere = os.path.join(DOSSIER_COURS, matiere_choisie)
        chemin_fichier = os.path.join(dossier_matiere, fichier_upload.name)

        with open(chemin_fichier, "wb") as f:
            f.write(fichier_upload.getbuffer())

        chemin_infos = chemin_fichier + ".infos.txt"
        with open(chemin_infos, "w", encoding="utf-8") as f:
            f.write(f"Date : {date_cours}\n")
            f.write(f"Commentaire : {commentaire}\n")

        st.success(f"Cours '{fichier_upload.name}' ajouté avec succès !")
        st.rerun()

    st.divider()
    st.subheader(f"Cours en {matiere_choisie}")

    liste_cours = lister_cours_matiere(matiere_choisie)

    if len(liste_cours) == 0:
        st.info("Aucun cours ajouté pour le moment.")
    else:
        for nom_fichier in liste_cours:
            chemin_fichier = os.path.join(DOSSIER_COURS, matiere_choisie, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"📄 **{nom_fichier}**")
                if os.path.exists(chemin_infos):
                    with open(chemin_infos, "r", encoding="utf-8") as f:
                        infos = f.read()
                    st.caption(infos.replace("\n", " | "))

            with col2:
                cle_suppr = f"suppr_{matiere_choisie}_{nom_fichier}"
                if st.button("🗑️ Supprimer", key=cle_suppr):
                    os.remove(chemin_fichier)
                    if os.path.exists(chemin_infos):
                        os.remove(chemin_infos)
                    if os.path.exists(chemin_resume):
                        os.remove(chemin_resume)
                    st.rerun()

            with st.expander("📝 Résumé Claude"):
                cle_edition = f"edition_{matiere_choisie}_{nom_fichier}"
                cle_textarea = f"textarea_{matiere_choisie}_{nom_fichier}"
                cle_save = f"save_{matiere_choisie}_{nom_fichier}"
                cle_modif = f"modif_{matiere_choisie}_{nom_fichier}"

                resume_existant = ""
                if os.path.exists(chemin_resume):
                    with open(chemin_resume, "r", encoding="utf-8") as f:
                        resume_existant = f.read()

                if cle_edition not in st.session_state:
                    st.session_state[cle_edition] = False

                if st.session_state[cle_edition]:
                    nouveau_texte = st.text_area("Colle ton résumé ici", value=resume_existant, key=cle_textarea, height=200)
                    if st.button("💾 Enregistrer", key=cle_save):
                        with open(chemin_resume, "w", encoding="utf-8") as f:
                            f.write(nouveau_texte)
                        st.session_state[cle_edition] = False
                        st.rerun()
                else:
                    if resume_existant:
                        st.markdown(resume_existant)
                    else:
                        st.info("Aucun résumé pour ce cours.")

                    if st.button("✏️ Modifier", key=cle_modif):
                        st.session_state[cle_edition] = True
                        st.rerun()

# ========== PAGE : AGENDA EXAMENS ==========

elif page == "🗓️ Agenda Examens":
    st.header("🗓️ Agenda Examens")

    with st.form("formulaire_ajout_examen"):
        matiere_examen = st.selectbox("Matière", LISTE_MATIERES)
        date_examen = st.date_input("Date de l'examen", value=date.today())
        commentaire_examen = st.text_input("Commentaire (optionnel)")
        bouton_ajouter_examen = st.form_submit_button("Ajouter l'examen")

    if bouton_ajouter_examen:
        examens = charger_examens()
        examens.append({
            "matiere": matiere_examen,
            "date": str(date_examen),
            "commentaire": commentaire_examen
        })
        sauvegarder_examens(examens)
        st.success("Examen ajouté !")
        st.rerun()

    st.divider()
    st.subheader("Examens à venir")

    examens = charger_examens()
    aujourd_hui = date.today()

    if len(examens) == 0:
        st.info("Aucun examen enregistré.")
    else:
        examens_tries = sorted(examens, key=lambda e: e["date"])

        for index, examen in enumerate(examens_tries):
            date_examen_obj = datetime.strptime(examen["date"], "%Y-%m-%d").date()
            jours_restants = (date_examen_obj - aujourd_hui).days
            date_formatee = date_examen_obj.strftime("%d/%m/%Y")

            if jours_restants < 0:
                couleur = "⚪"
                texte_jours = f"passé le {date_formatee}"
            elif jours_restants == 0:
                couleur = "🔴"
                texte_jours = "C'est aujourd'hui !"
            elif jours_restants == 1:
                couleur = "🔴"
                texte_jours = "Plus qu'1 jour !"
            elif jours_restants <= 3:
                couleur = "🔴"
                texte_jours = f"Plus que {jours_restants} jours"
            elif jours_restants <= 7:
                couleur = "🟠"
                texte_jours = f"Plus que {jours_restants} jours"
            else:
                couleur = "🟢"
                texte_jours = f"Plus que {jours_restants} jours"

            col1, col2 = st.columns([5, 1])

            with col1:
                st.write(f"{couleur} **{examen['matiere']}** — {texte_jours}")
                st.caption(f"📅 {date_formatee} — {examen['commentaire']}")

            with col2:
                if st.button("🗑️", key=f"suppr_examen_{index}"):
                    examens.remove(examen)
                    sauvegarder_examens(examens)
                    st.rerun()

# ========== PAGE : PLANNING DE RÉVISIONS ==========

elif page == "📋 Planning de Révisions":
    st.header("📋 Planning de Révisions")
    st.caption("Ce planning est généré automatiquement en fonction de tes examens et de tes cours. Il répartit les séances de révision entre aujourd'hui et chaque examen.")

    planning = generer_planning()

    if len(planning) == 0:
        st.info("Aucune séance de révision à afficher pour le moment. Ajoute des examens et des cours pour générer ton planning !")
    else:
        date_precedente = None

        for seance in planning:
            if seance["date"] != date_precedente:
                st.subheader(formater_date(seance["date"]))
                date_precedente = seance["date"]

            couleur = COULEURS_MATIERES.get(seance["matiere"], "⬜")
            st.write(f"{couleur} **{seance['matiere']}** — {seance['action']}")

# ========== PAGE : EXERCICES & QUIZ ==========

elif page == "📝 Exercices & Quiz":
    st.header("📝 Exercices & Quiz")

    matiere_quiz = st.selectbox("Choisis une matière", LISTE_MATIERES, key="select_matiere_quiz")

    st.subheader(f"Créer un quiz en {matiere_quiz}")

    with st.form("ajout_quiz"):
        titre_quiz = st.text_input("Titre du quiz")
        texte_questions = st.text_area(
            "Colle tes questions/réponses (format Q: ... / R: ... , une ligne vide entre chaque question)",
            height=200
        )
        bouton_creer_quiz = st.form_submit_button("Créer le quiz")

    if bouton_creer_quiz and titre_quiz and texte_questions:
        questions = parser_exercices(texte_questions)

        if len(questions) == 0:
            st.error("Aucune question détectée. Vérifie le format (Q: ... puis R: ...).")
        else:
            nom_fichier = titre_quiz.replace(" ", "_").replace("/", "-") + ".json"
            quiz = {"titre": titre_quiz, "questions": questions}
            sauvegarder_quiz(matiere_quiz, nom_fichier, quiz)
            st.success(f"Quiz '{titre_quiz}' créé avec {len(questions)} question(s) !")
            st.rerun()

    st.divider()
    st.subheader(f"Mes quiz en {matiere_quiz}")

    fichiers_quiz = lister_quiz_matiere(matiere_quiz)

    if len(fichiers_quiz) == 0:
        st.info("Aucun quiz créé pour le moment.")
    else:
        for nom_fichier in fichiers_quiz:
            quiz = charger_quiz(matiere_quiz, nom_fichier)

            nb_total = len(quiz["questions"])
            nb_fait = sum(1 for q in quiz["questions"] if q["statut"] != "non_fait")

            col1, col2 = st.columns([5, 1])
            with col1:
                st.write(f"**{quiz['titre']}**")
                st.caption(f"Progression : {nb_fait}/{nb_total}")
            with col2:
                if st.button("🗑️", key=f"suppr_quiz_{matiere_quiz}_{nom_fichier}"):
                    chemin = os.path.join(DOSSIER_EXERCICES, matiere_quiz, nom_fichier)
                    os.remove(chemin)
                    st.rerun()

            with st.expander(f"Voir les questions de '{quiz['titre']}'"):
                for i, question in enumerate(quiz["questions"]):
                    statut = question["statut"]
                    if statut == "reussi":
                        icone = "✅"
                    elif statut == "a_revoir":
                        icone = "🔁"
                    else:
                        icone = "⚪"

                    st.markdown(f"**{icone} Q{i+1} : {question['question']}**")

                    cle_voir = f"voir_{matiere_quiz}_{nom_fichier}_{i}"
                    if cle_voir not in st.session_state:
                        st.session_state[cle_voir] = False

                    if st.button("👁️ Voir la réponse", key=f"btn_{cle_voir}"):
                        st.session_state[cle_voir] = not st.session_state[cle_voir]
                        st.rerun()

                    if st.session_state[cle_voir]:
                        st.write(f"➡️ {question['reponse']}")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("✅ J'ai réussi", key=f"reussi_{matiere_quiz}_{nom_fichier}_{i}"):
                            quiz["questions"][i]["statut"] = "reussi"
                            sauvegarder_quiz(matiere_quiz, nom_fichier, quiz)
                            st.rerun()
                    with col_b:
                        if st.button("🔁 À revoir", key=f"revoir_{matiere_quiz}_{nom_fichier}_{i}"):
                            quiz["questions"][i]["statut"] = "a_revoir"
                            sauvegarder_quiz(matiere_quiz, nom_fichier, quiz)
                            st.rerun()

                    st.divider()

# ========== PAGE : PROGRESSION ==========

elif page == "📊 Progression":
    st.header("📊 Progression")
    st.caption("Cette page affiche un résumé de ton avancement. Elle ne modifie rien, elle fait juste le bilan.")

    stats_par_matiere, total_global = calculer_statistiques()

    if total_global["total"] == 0:
        st.info("Aucun quiz pour le moment. Crée des quiz dans la page '📝 Exercices & Quiz' pour voir ta progression ici !")
    else:
        st.subheader("🌍 Progression globale")
        pourcentage_global = round((total_global["reussi"] / total_global["total"]) * 100)
        st.progress(pourcentage_global / 100)
        st.write(f"✅ Réussi : {total_global['reussi']} | 🔁 À revoir : {total_global['a_revoir']} | ⚪ Non fait : {total_global['non_fait']} | Total : {total_global['total']}")
        st.write(f"**{pourcentage_global}% de réussite**")

        st.divider()
        st.subheader("📚 Détail par matière")

        for matiere, stats in stats_par_matiere.items():
            couleur = COULEURS_MATIERES.get(matiere, "⬜")
            pourcentage_matiere = round((stats["reussi"] / stats["total"]) * 100)
            st.write(f"{couleur} **{matiere}** — {pourcentage_matiere}% de réussite ({stats['reussi']}/{stats['total']})")
            st.progress(pourcentage_matiere / 100)

        st.divider()
        st.subheader("🔁 Questions à revoir en priorité")

        questions_a_revoir = []
        for matiere in LISTE_MATIERES:
            fichiers_quiz = lister_quiz_matiere(matiere)
            for nom_fichier in fichiers_quiz:
                quiz = charger_quiz(matiere, nom_fichier)
                for question in quiz["questions"]:
                    if question["statut"] == "a_revoir":
                        questions_a_revoir.append((matiere, quiz["titre"], question["question"]))

        if len(questions_a_revoir) == 0:
            st.success("Aucune question à revoir, bravo ! 🎉")
        else:
            for matiere, titre_quiz, question_texte in questions_a_revoir:
                couleur = COULEURS_MATIERES.get(matiere, "⬜")
                st.write(f"{couleur} **{matiere}** ({titre_quiz}) — {question_texte}")