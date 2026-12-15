import streamlit as st
import os
import json
from datetime import date, datetime, timedelta

# ==================== CONFIGURATION ====================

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

# ==================== FONCTIONS UTILITAIRES ====================

def creer_dossiers():
    """Crée tous les dossiers nécessaires au fonctionnement de l'application."""
    os.makedirs(DOSSIER_AGENDA, exist_ok=True)
    for matiere in LISTE_MATIERES:
        os.makedirs(os.path.join(DOSSIER_COURS, matiere), exist_ok=True)
        os.makedirs(os.path.join(DOSSIER_EXERCICES, matiere), exist_ok=True)


def charger_examens():
    """Charge la liste des examens depuis le fichier JSON."""
    if not os.path.exists(FICHIER_EXAMENS):
        return []
    with open(FICHIER_EXAMENS, "r", encoding="utf-8") as f:
        return json.load(f)


def sauvegarder_examens(liste_examens):
    """Sauvegarde la liste des examens dans le fichier JSON."""
    with open(FICHIER_EXAMENS, "w", encoding="utf-8") as f:
        json.dump(liste_examens, f, ensure_ascii=False, indent=2)


def lister_cours_matiere(matiere):
    """Retourne la liste des fichiers de cours pour une matière (sans les fichiers jumeaux)."""
    dossier = os.path.join(DOSSIER_COURS, matiere)
    if not os.path.exists(dossier):
        return []
    fichiers = os.listdir(dossier)
    cours = [f for f in fichiers if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")]
    return sorted(cours)


def formater_date(date_obj):
    """Formate une date en français : 'Lundi 15/01/2024'."""
    jour_semaine = JOURS_SEMAINE[date_obj.weekday()]
    return f"{jour_semaine} {date_obj.strftime('%d/%m/%Y')}"


def generer_planning():
    """Génère un planning de révision réparti entre aujourd'hui et chaque examen."""
    examens = charger_examens()
    aujourd_hui = date.today()
    planning = []

    for examen in examens:
        date_examen = datetime.strptime(examen["date"], "%Y-%m-%d").date()
        jours_restants = (date_examen - aujourd_hui).days

        if jours_restants <= 0:
            continue

        matiere = examen["matiere"]
        cours_matiere = lister_cours_matiere(matiere)
        nb_cours = len(cours_matiere)

        if nb_cours == 0:
            continue

        nb_creneaux = nb_cours + 1
        pas = jours_restants / nb_creneaux

        for i, nom_cours in enumerate(cours_matiere):
            jour_seance = aujourd_hui + timedelta(days=round(pas * (i + 1)))
            if jour_seance >= date_examen:
                jour_seance = date_examen - timedelta(days=1)
            planning.append({
                "date": jour_seance,
                "matiere": matiere,
                "action": f"Réviser : {nom_cours}"
            })

        date_revision_generale = date_examen - timedelta(days=1)
        planning.append({
            "date": date_revision_generale,
            "matiere": matiere,
            "action": "🔁 Révision générale avant l'examen"
        })

    planning.sort(key=lambda x: x["date"])
    return planning


# ==================== FONCTIONS EXERCICES (PALIER 4) ====================

def parser_exercices(texte):
    """
    Découpe un texte collé au format :
    Q: question
    R: réponse

    (ligne vide entre chaque bloc)
    en une liste de dictionnaires {"question": ..., "reponse": ..., "statut": "non_fait"}
    """
    questions = []
    blocs = texte.strip().split("\n\n")

    for bloc in blocs:
        lignes = bloc.strip().split("\n")
        question = ""
        reponse = ""
        for ligne in lignes:
            ligne = ligne.strip()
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
    """Retourne la liste des fichiers de quiz (.json) pour une matière."""
    dossier = os.path.join(DOSSIER_EXERCICES, matiere)
    if not os.path.exists(dossier):
        return []
    fichiers = [f for f in os.listdir(dossier) if f.endswith(".json")]
    return sorted(fichiers)


def charger_quiz(matiere, nom_fichier):
    """Charge un quiz depuis son fichier JSON."""
    chemin = os.path.join(DOSSIER_EXERCICES, matiere, nom_fichier)
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


def sauvegarder_quiz(matiere, nom_fichier, quiz):
    """Sauvegarde un quiz dans son fichier JSON."""
    chemin = os.path.join(DOSSIER_EXERCICES, matiere, nom_fichier)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(quiz, f, ensure_ascii=False, indent=2)


# ==================== INITIALISATION ====================

creer_dossiers()

st.set_page_config(page_title="Organisation de Marius", page_icon="📚")
st.title("📚 Organisation Scolaire de Marius")

page = st.sidebar.radio(
    "Navigation",
    ["📂 Mes cours", "🗓️ Agenda Examens", "📋 Planning de Révisions", "📝 Exercices & Quiz"]
)

# ==================== PAGE : MES COURS ====================

if page == "📂 Mes cours":
    st.header("📂 Mes cours")

    matiere_choisie = st.selectbox("Choisis une matière", LISTE_MATIERES)

    st.subheader(f"➕ Ajouter un cours en {matiere_choisie}")

    with st.form("formulaire_ajout_cours"):
        fichier_upload = st.file_uploader(
            "Choisis un fichier (PDF, photo)",
            type=["pdf", "jpg", "jpeg", "png"]
        )
        date_cours = st.date_input("Date du cours", value=date.today())
        commentaire_cours = st.text_input("Commentaire (ex: Chapitre 3 - Les sociétés)")
        bouton_ajout = st.form_submit_button("💾 Enregistrer le cours")

        if bouton_ajout:
            if fichier_upload is not None:
                dossier_matiere = os.path.join(DOSSIER_COURS, matiere_choisie)
                chemin_fichier = os.path.join(dossier_matiere, fichier_upload.name)

                with open(chemin_fichier, "wb") as f:
                    f.write(fichier_upload.getbuffer())

                infos = {
                    "date": str(date_cours),
                    "commentaire": commentaire_cours
                }
                chemin_infos = chemin_fichier + ".infos.txt"
                with open(chemin_infos, "w", encoding="utf-8") as f:
                    json.dump(infos, f, ensure_ascii=False, indent=2)

                st.success(f"✅ Cours '{fichier_upload.name}' ajouté !")
                st.rerun()
            else:
                st.warning("⚠️ Choisis d'abord un fichier.")

    st.subheader(f"📑 Cours en {matiere_choisie}")

    liste_cours = lister_cours_matiere(matiere_choisie)

    if not liste_cours:
        st.info("Aucun cours enregistré pour cette matière.")
    else:
        for nom_fichier in liste_cours:
            dossier_matiere = os.path.join(DOSSIER_COURS, matiere_choisie)
            chemin_fichier = os.path.join(dossier_matiere, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            commentaire_affiche = ""
            if os.path.exists(chemin_infos):
                with open(chemin_infos, "r", encoding="utf-8") as f:
                    infos = json.load(f)
                    commentaire_affiche = infos.get("commentaire", "")

            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"📄 **{nom_fichier}**" + (f" — {commentaire_affiche}" if commentaire_affiche else ""))
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_{matiere_choisie}_{nom_fichier}"):
                    os.remove(chemin_fichier)
                    if os.path.exists(chemin_infos):
                        os.remove(chemin_infos)
                    if os.path.exists(chemin_resume):
                        os.remove(chemin_resume)
                    st.rerun()

            with st.expander("📝 Résumé Claude.ai"):
                cle_edition = f"edition_{matiere_choisie}_{nom_fichier}"
                cle_textarea = f"textarea_{matiere_choisie}_{nom_fichier}"

                resume_existant = ""
                if os.path.exists(chemin_resume):
                    with open(chemin_resume, "r", encoding="utf-8") as f:
                        resume_existant = f.read()

                if cle_edition not in st.session_state:
                    st.session_state[cle_edition] = (resume_existant == "")

                if st.session_state[cle_edition]:
                    texte_resume = st.text_area(
                        "Colle ici le résumé généré par Claude.ai",
                        value=resume_existant,
                        key=cle_textarea,
                        height=200
                    )
                    if st.button("💾 Sauvegarder le résumé", key=f"save_{matiere_choisie}_{nom_fichier}"):
                        with open(chemin_resume, "w", encoding="utf-8") as f:
                            f.write(texte_resume)
                        st.session_state[cle_edition] = False
                        st.rerun()
                else:
                    st.markdown(resume_existant)
                    if st.button("✏️ Modifier", key=f"modif_{matiere_choisie}_{nom_fichier}"):
                        st.session_state[cle_edition] = True
                        st.rerun()

# ==================== PAGE : AGENDA EXAMENS ====================

elif page == "🗓️ Agenda Examens":
    st.header("🗓️ Agenda des Examens")

    st.subheader("➕ Ajouter un examen")

    with st.form("formulaire_ajout_examen"):
        matiere_examen = st.selectbox("Matière", LISTE_MATIERES)
        date_examen = st.date_input("Date de l'examen", value=date.today())
        commentaire_examen = st.text_input("Commentaire (ex: Chapitre 3 - Les sociétés)")
        bouton_ajout_examen = st.form_submit_button("💾 Ajouter l'examen")

        if bouton_ajout_examen:
            examens = charger_examens()
            examens.append({
                "matiere": matiere_examen,
                "date": str(date_examen),
                "commentaire": commentaire_examen
            })
            sauvegarder_examens(examens)
            st.success("✅ Examen ajouté !")
            st.rerun()

    st.subheader("📅 Examens à venir")

    examens = charger_examens()

    if not examens:
        st.info("Aucun examen enregistré.")
    else:
        aujourd_hui = date.today()
        examens_tries = sorted(examens, key=lambda e: e["date"])

        for index, examen in enumerate(examens_tries):
            date_exam_obj = datetime.strptime(examen["date"], "%Y-%m-%d").date()
            jours_restants = (date_exam_obj - aujourd_hui).days

            if jours_restants < 0:
                pastille = "⚪"
                texte_statut = f"passé le {date_exam_obj.strftime('%d/%m/%Y')}"
            elif jours_restants == 0:
                pastille = "🔴"
                texte_statut = "C'est aujourd'hui !"
            elif jours_restants == 1:
                pastille = "🔴"
                texte_statut = "Plus qu'1 jour !"
            elif jours_restants <= 3:
                pastille = "🔴"
                texte_statut = f"Plus que {jours_restants} jours"
            elif jours_restants <= 7:
                pastille = "🟠"
                texte_statut = f"Plus que {jours_restants} jours"
            else:
                pastille = "🟢"
                texte_statut = f"Plus que {jours_restants} jours"

            couleur_matiere = COULEURS_MATIERES.get(examen["matiere"], "")

            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{pastille} {couleur_matiere} **{examen['matiere']}** — {texte_statut}")
                st.caption(f"📅 {date_exam_obj.strftime('%d/%m/%Y')} — {examen.get('commentaire', '')}")
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_examen_{index}"):
                    examens.remove(examen)
                    sauvegarder_examens(examens)
                    st.rerun()

# ==================== PAGE : PLANNING DE RÉVISIONS ====================

elif page == "📋 Planning de Révisions":
    st.header("📋 Planning de Révisions")
    st.caption("Ce planning répartit automatiquement tes séances de révision entre aujourd'hui et chaque examen, en fonction du nombre de cours que tu as enregistrés.")

    planning = generer_planning()

    if not planning:
        st.info("Aucun planning à afficher. Ajoute au moins un examen à venir et un cours dans la matière correspondante.")
    else:
        date_precedente = None
        for seance in planning:
            if seance["date"] != date_precedente:
                st.subheader(formater_date(seance["date"]))
                date_precedente = seance["date"]

            couleur = COULEURS_MATIERES.get(seance["matiere"], "")
            st.write(f"{couleur} **{seance['matiere']}** — {seance['action']}")

# ==================== PAGE : EXERCICES & QUIZ ====================

elif page == "📝 Exercices & Quiz":
    st.header("📝 Exercices & Quiz")

    matiere_quiz = st.selectbox("Choisis une matière", LISTE_MATIERES, key="select_matiere_quiz")

    st.subheader(f"➕ Ajouter un quiz en {matiere_quiz}")

    with st.form("formulaire_ajout_quiz"):
        titre_quiz = st.text_input("Titre du quiz (ex: Chapitre 3 - Les sociétés)")
        texte_exercices = st.text_area(
            "Colle ici les questions/réponses générées par Claude.ai",
            height=250,
            placeholder="Q: Qu'est-ce qu'une SARL ?\nR: Une Société à Responsabilité Limitée...\n\nQ: Autre question ?\nR: Autre réponse..."
        )
        bouton_ajout_quiz = st.form_submit_button("💾 Enregistrer le quiz")

        if bouton_ajout_quiz:
            if titre_quiz.strip() == "":
                st.warning("⚠️ Donne un titre au quiz.")
            elif texte_exercices.strip() == "":
                st.warning("⚠️ Colle d'abord le texte des exercices.")
            else:
                questions = parser_exercices(texte_exercices)
                if not questions:
                    st.error("❌ Aucune question détectée. Vérifie le format (Q: ... / R: ... avec une ligne vide entre chaque bloc).")
                else:
                    quiz = {
                        "titre": titre_quiz,
                        "questions": questions
                    }
                    nom_fichier_quiz = titre_quiz.strip().replace(" ", "_").replace("/", "-") + ".json"
                    sauvegarder_quiz(matiere_quiz, nom_fichier_quiz, quiz)
                    st.success(f"✅ Quiz '{titre_quiz}' enregistré avec {len(questions)} question(s) !")
                    st.rerun()

    st.subheader(f"📚 Quiz disponibles en {matiere_quiz}")

    liste_quiz = lister_quiz_matiere(matiere_quiz)

    if not liste_quiz:
        st.info("Aucun quiz enregistré pour cette matière.")
    else:
        for nom_fichier_quiz in liste_quiz:
            quiz = charger_quiz(matiere_quiz, nom_fichier_quiz)

            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"### 📝 {quiz['titre']}")
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_quiz_{matiere_quiz}_{nom_fichier_quiz}"):
                    chemin = os.path.join(DOSSIER_EXERCICES, matiere_quiz, nom_fichier_quiz)
                    os.remove(chemin)
                    st.rerun()

            nb_questions = len(quiz["questions"])
            nb_reussies = len([q for q in quiz["questions"] if q["statut"] == "reussi"])
            st.caption(f"Progression : {nb_reussies}/{nb_questions} question(s) réussie(s)")

            for i, question_data in enumerate(quiz["questions"]):
                cle_voir = f"voir_{matiere_quiz}_{nom_fichier_quiz}_{i}"

                if question_data["statut"] == "reussi":
                    pastille_statut = "✅"
                elif question_data["statut"] == "a_revoir":
                    pastille_statut = "🔁"
                else:
                    pastille_statut = "⚪"

                with st.expander(f"{pastille_statut} Q{i+1} : {question_data['question']}"):
                    if cle_voir not in st.session_state:
                        st.session_state[cle_voir] = False

                    if st.session_state[cle_voir]:
                        st.markdown(f"**Réponse :** {question_data['reponse']}")
                    else:
                        if st.button("👁️ Voir la réponse", key=f"bouton_voir_{matiere_quiz}_{nom_fichier_quiz}_{i}"):
                            st.session_state[cle_voir] = True
                            st.rerun()

                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("✅ J'ai réussi", key=f"reussi_{matiere_quiz}_{nom_fichier_quiz}_{i}"):
                            quiz["questions"][i]["statut"] = "reussi"
                            sauvegarder_quiz(matiere_quiz, nom_fichier_quiz, quiz)
                            st.rerun()
                    with col_b:
                        if st.button("🔁 À revoir", key=f"revoir_{matiere_quiz}_{nom_fichier_quiz}_{i}"):
                            quiz["questions"][i]["statut"] = "a_revoir"
                            sauvegarder_quiz(matiere_quiz, nom_fichier_quiz, quiz)
                            st.rerun()