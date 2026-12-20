import streamlit as st
import os
import json
from datetime import date, datetime, timedelta
from supabase import create_client, Client

# Connexion à la base de données Supabase
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Organisation de Marius", page_icon="📚")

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
    "Espagnol": "🟫"
}

# ---------- FONCTIONS UTILITAIRES ----------

def creer_dossiers():
    os.makedirs(DOSSIER_COURS, exist_ok=True)
    os.makedirs(DOSSIER_AGENDA, exist_ok=True)
    os.makedirs(DOSSIER_EXERCICES, exist_ok=True)
    for matiere in LISTE_MATIERES:
        os.makedirs(os.path.join(DOSSIER_COURS, matiere), exist_ok=True)
        os.makedirs(os.path.join(DOSSIER_EXERCICES, matiere), exist_ok=True)

def charger_examens():
    """Récupère la liste des contrôles depuis Supabase"""
    reponse = supabase.table("controles").select("*").execute()
    liste_controles = []
    for ligne in reponse.data:
        liste_controles.append({
            "id": ligne["id"],
            "matiere": ligne["matiere"],
            "date": ligne["date_controle"],
            "commentaire": ligne["commentaire"]
        })
    return liste_controles

def ajouter_examen(matiere, date_examen, commentaire):
    """Ajoute un nouveau contrôle directement dans Supabase."""
    supabase.table("controles").insert({
        "matiere": matiere,
        "date_controle": str(date_examen),
        "commentaire": commentaire
    }).execute()

def sauvegarder_examens(liste_examens):
    with open(FICHIER_EXAMENS, "w", encoding="utf-8") as f:
        json.dump(liste_examens, f, ensure_ascii=False, indent=2)

def supprimer_examen(id_examen):
    supabase.table("controles").delete().eq("id", id_examen).execute()

def lister_cours_matiere(matiere):
    dossier = os.path.join(DOSSIER_COURS, matiere)
    if not os.path.exists(dossier):
        return []
    fichiers = os.listdir(dossier)
    return [f for f in fichiers if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")]

def formater_date(date_obj):
    jour_semaine = JOURS_SEMAINE[date_obj.weekday()]
    return f"{jour_semaine} {date_obj.strftime('%d/%m/%Y')}"

def obtenir_prochain_examen():
    examens = charger_examens()
    aujourd_hui = date.today()
    examens_futurs = []
    for examen in examens:
        date_examen = datetime.strptime(examen["date"], "%Y-%m-%d").date()
        jours_restants = (date_examen - aujourd_hui).days
        if jours_restants >= 0:
            examens_futurs.append((jours_restants, examen))
    if not examens_futurs:
        return None
    examens_futurs.sort(key=lambda x: x[0])
    return examens_futurs[0]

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
                "action": f"Réviser {nom_cours}"
            })
        jour_revision_generale = date_examen - timedelta(days=1)
        planning.append({
            "date": jour_revision_generale,
            "matiere": matiere,
            "action": "🔁 Révision générale avant le contrôle"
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
            questions.append({"question": question, "reponse": reponse, "statut": "non_fait"})
    return questions

def lister_quiz_matiere(matiere):
    dossier = os.path.join(DOSSIER_EXERCICES, matiere)
    if not os.path.exists(dossier):
        return []
    return [f for f in os.listdir(dossier) if f.endswith(".json")]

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
        for fichier in fichiers_quiz:
            quiz = charger_quiz(matiere, fichier)
            for question in quiz["questions"]:
                stats[question["statut"]] += 1
                stats["total"] += 1
        if stats["total"] > 0:
            stats_par_matiere[matiere] = stats
            total_global["non_fait"] += stats["non_fait"]
            total_global["reussi"] += stats["reussi"]
            total_global["a_revoir"] += stats["a_revoir"]
            total_global["total"] += stats["total"]
    return stats_par_matiere, total_global

# ---------- PROGRAMME PRINCIPAL ----------

creer_dossiers()

st.title("📚 Organisation Scolaire de Marius")

prochain = obtenir_prochain_examen()
st.sidebar.markdown("---")
if prochain is None:
    st.sidebar.info("📅 Aucun contrôle prévu")
else:
    jours_restants, examen = prochain
    if jours_restants == 0:
        st.sidebar.error(f"🔴 {examen['matiere']} : c'est aujourd'hui !")
    elif jours_restants <= 3:
        st.sidebar.error(f"🔴 {examen['matiere']} dans {jours_restants} jour(s)")
    elif jours_restants <= 7:
        st.sidebar.warning(f"🟠 {examen['matiere']} dans {jours_restants} jour(s)")
    else:
        st.sidebar.success(f"🟢 {examen['matiere']} dans {jours_restants} jour(s)")

page = st.sidebar.radio("Navigation", ["🏠 Accueil", "📂 Mes cours", "🗓️ Agenda Contrôles", "📋 Planning de Révisions", "📝 Exercices & Quiz", "📊 Progression"])

# --- Page Accueil ---
if page == "🏠 Accueil":
    st.header("🏠 Accueil")
    st.write("Bonjour Marius ! Voici un résumé de ta situation.")

    if prochain is None:
        st.info("Aucun contrôle n'est prévu pour le moment. Ajoute-en un dans l'onglet 🗓️ Agenda Contrôles !")
    else:
        jours_restants, examen = prochain
        if jours_restants == 0:
            st.error(f"🔴 **{examen['matiere']}** : c'est aujourd'hui !")
        elif jours_restants <= 3:
            st.error(f"🔴 Prochain contrôle : **{examen['matiere']}** dans **{jours_restants} jour(s)**")
        elif jours_restants <= 7:
            st.warning(f"🟠 Prochain contrôle : **{examen['matiere']}** dans **{jours_restants} jour(s)**")
        else:
            st.success(f"🟢 Prochain contrôle : **{examen['matiere']}** dans **{jours_restants} jour(s)**")

    stats_par_matiere, total_global = calculer_statistiques()
    if total_global["total"] > 0:
        pourcentage = round((total_global["reussi"] / total_global["total"]) * 100)
        st.write(f"📊 Tu as réussi **{pourcentage}%** de tes questions de quiz au total.")

    st.markdown("---")
    st.caption("Utilise le menu à gauche pour naviguer dans l'application.")

# --- Page Mes cours ---
elif page == "📂 Mes cours":
    st.header("📂 Mes cours")

    matiere_selectionnee = st.selectbox("Choisis une matière", LISTE_MATIERES)

    # --- Bouton pour afficher/masquer le formulaire ---
    if "afficher_form_cours" not in st.session_state:
        st.session_state["afficher_form_cours"] = False

    col_bouton1, col_bouton2 = st.columns([1, 4])
    with col_bouton1:
        if not st.session_state["afficher_form_cours"]:
            if st.button("➕ Ajouter un cours"):
                st.session_state["afficher_form_cours"] = True
                st.rerun()
        else:
            if st.button("✖️ Annuler"):
                st.session_state["afficher_form_cours"] = False
                st.rerun()

    if st.session_state["afficher_form_cours"]:
        with st.form("formulaire_ajout_cours"):
            fichier_uploade = st.file_uploader("Ajoute un cours (PDF ou photo)", type=["pdf", "jpg", "jpeg", "png"])
            date_cours = st.date_input("Date du cours", value=date.today())
            commentaire = st.text_input("Commentaire (optionnel)")
            valider = st.form_submit_button("Enregistrer le cours")

            if valider:
                if fichier_uploade is None:
                    st.warning("⚠️ Choisis un fichier avant de valider.")
                else:
                    chemin_dossier = os.path.join(DOSSIER_COURS, matiere_selectionnee)
                    chemin_fichier = os.path.join(chemin_dossier, fichier_uploade.name)
                    with open(chemin_fichier, "wb") as f:
                        f.write(fichier_uploade.getbuffer())

                    chemin_infos = chemin_fichier + ".infos.txt"
                    with open(chemin_infos, "w", encoding="utf-8") as f:
                        f.write(f"Date : {date_cours}\nCommentaire : {commentaire}")

                    st.session_state["afficher_form_cours"] = False
                    st.success("✅ Cours enregistré avec succès !")
                    st.rerun()

    st.markdown("---")
    st.subheader(f"{COULEURS_MATIERES[matiere_selectionnee]} Cours de {matiere_selectionnee}")

    liste_cours = lister_cours_matiere(matiere_selectionnee)

    if not liste_cours:
        st.info("Aucun cours enregistré pour cette matière.")
    else:
        for nom_fichier in liste_cours:
            chemin_fichier = os.path.join(DOSSIER_COURS, matiere_selectionnee, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"📄 **{nom_fichier}**")
                if os.path.exists(chemin_infos):
                    with open(chemin_infos, "r", encoding="utf-8") as f:
                        st.caption(f.read())
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_{matiere_selectionnee}_{nom_fichier}"):
                    os.remove(chemin_fichier)
                    if os.path.exists(chemin_infos):
                        os.remove(chemin_infos)
                    if os.path.exists(chemin_resume):
                        os.remove(chemin_resume)
                    st.success("✅ Cours supprimé.")
                    st.rerun()

            with st.expander("📝 Résumé Claude"):
                cle_edition = f"edition_{matiere_selectionnee}_{nom_fichier}"
                cle_textarea = f"textarea_{matiere_selectionnee}_{nom_fichier}"

                resume_existant = ""
                if os.path.exists(chemin_resume):
                    with open(chemin_resume, "r", encoding="utf-8") as f:
                        resume_existant = f.read()

                if cle_edition not in st.session_state:
                    st.session_state[cle_edition] = False

                if st.session_state[cle_edition]:
                    texte_resume = st.text_area("Colle ton résumé ici", value=resume_existant, key=cle_textarea, height=200)
                    if st.button("💾 Enregistrer", key=f"save_{matiere_selectionnee}_{nom_fichier}"):
                        with open(chemin_resume, "w", encoding="utf-8") as f:
                            f.write(texte_resume)
                        st.session_state[cle_edition] = False
                        st.success("✅ Résumé enregistré !")
                        st.rerun()
                else:
                    if resume_existant:
                        st.markdown(resume_existant)
                    else:
                        st.caption("Aucun résumé pour le moment.")
                    if st.button("✏️ Modifier", key=f"modif_{matiere_selectionnee}_{nom_fichier}"):
                        st.session_state[cle_edition] = True
                        st.rerun()

# --- Page Agenda Examens ---
elif page == "🗓️ Agenda Contrôles":
    st.header("🗓️ Agenda Contrôles")

    examens = charger_examens()

    # --- Bouton pour afficher/masquer le formulaire ---
    if "afficher_form_examen" not in st.session_state:
        st.session_state["afficher_form_examen"] = False

    col_bouton1, col_bouton2 = st.columns([1, 4])
    with col_bouton1:
        if not st.session_state["afficher_form_examen"]:
            if st.button("➕ Ajouter un contrôle"):
                st.session_state["afficher_form_examen"] = True
                st.rerun()
        else:
            if st.button("✖️ Annuler"):
                st.session_state["afficher_form_examen"] = False
                st.rerun()

    if st.session_state["afficher_form_examen"]:
        with st.form("formulaire_ajout_examen"):
            matiere_examen = st.selectbox("Matière", LISTE_MATIERES)
            date_examen = st.date_input("Date du contrôle", value=date.today())
            commentaire_examen = st.text_input("Commentaire (optionnel)")
            valider_examen = st.form_submit_button("Ajouter le contrôle")

            if valider_examen:
                ajouter_examen(matiere_examen, date_examen, commentaire_examen)
                st.session_state["afficher_form_examen"] = False
                st.success("✅ Contrôle ajouté avec succès !")
                st.rerun()

    st.markdown("---")
    st.subheader("Contrôles à venir")

    if not examens:
        st.info("Aucun contrôle enregistré.")
    else:
        aujourd_hui = date.today()
        for index, examen in enumerate(examens):
            date_obj = datetime.strptime(examen["date"], "%Y-%m-%d").date()
            jours_restants = (date_obj - aujourd_hui).days

            if jours_restants < 0:
                icone = "⚪"
                texte_jours = f"passé le {date_obj.strftime('%d/%m/%Y')}"
            elif jours_restants == 0:
                icone = "🔴"
                texte_jours = "C'est aujourd'hui !"
            elif jours_restants == 1:
                icone = "🔴"
                texte_jours = "Plus qu'1 jour !"
            elif jours_restants <= 3:
                icone = "🔴"
                texte_jours = f"Plus que {jours_restants} jours !"
            elif jours_restants <= 7:
                icone = "🟠"
                texte_jours = f"Dans {jours_restants} jours"
            else:
                icone = "🟢"
                texte_jours = f"Dans {jours_restants} jours"

            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{icone} **{examen['matiere']}** — {texte_jours}")
                st.caption(f"📅 {date_obj.strftime('%d/%m/%Y')} — {examen['commentaire']}")
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_examen_{index}"):
                        supprimer_examen(examen["id"])
                        st.success("✅ Contrôle supprimé.")
                        st.rerun()

# --- Page Planning de Révisions ---
elif page == "📋 Planning de Révisions":
    st.header("📋 Planning de Révisions")
    st.caption("Ce planning est généré automatiquement en répartissant tes cours jusqu'à la date de chaque contrôle.")

    planning = generer_planning()

    if not planning:
        st.info("Aucun planning à afficher. Ajoute des contrôles et des cours pour générer ton planning.")
    else:
        date_precedente = None
        for seance in planning:
            if seance["date"] != date_precedente:
                st.subheader(formater_date(seance["date"]))
                date_precedente = seance["date"]
            couleur = COULEURS_MATIERES.get(seance["matiere"], "⬜")
            st.write(f"{couleur} **{seance['matiere']}** — {seance['action']}")

# --- Page Exercices & Quiz ---
elif page == "📝 Exercices & Quiz":
    st.header("📝 Exercices & Quiz")

    matiere_quiz = st.selectbox("Choisis une matière", LISTE_MATIERES, key="select_matiere_quiz")

    # --- Bouton pour afficher/masquer le formulaire ---
    if "afficher_form_quiz" not in st.session_state:
        st.session_state["afficher_form_quiz"] = False

    col_bouton1, col_bouton2 = st.columns([1, 4])
    with col_bouton1:
        if not st.session_state["afficher_form_quiz"]:
            if st.button("➕ Ajouter un quiz"):
                st.session_state["afficher_form_quiz"] = True
                st.rerun()
        else:
            if st.button("✖️ Annuler"):
                st.session_state["afficher_form_quiz"] = False
                st.rerun()

    if st.session_state["afficher_form_quiz"]:
        with st.form("ajout_quiz"):
            titre_quiz = st.text_input("Titre du quiz (ex: Chapitre 1 - La communication)")
            texte_exercices = st.text_area(
                "Colle tes questions/réponses au format :\nQ: question\nR: réponse\n\n(une ligne vide entre chaque bloc)",
                height=200
            )
            valider_quiz = st.form_submit_button("Créer le quiz")

            if valider_quiz:
                if not titre_quiz or not texte_exercices:
                    st.warning("⚠️ Remplis le titre et les questions avant de valider.")
                else:
                    questions = parser_exercices(texte_exercices)
                    if not questions:
                        st.warning("⚠️ Aucune question détectée. Vérifie le format Q:/R:")
                    else:
                        nom_fichier_quiz = titre_quiz.replace(" ", "_").replace("/", "-") + ".json"
                        quiz_data = {"titre": titre_quiz, "questions": questions}
                        sauvegarder_quiz(matiere_quiz, nom_fichier_quiz, quiz_data)
                        st.session_state["afficher_form_quiz"] = False
                        st.success("✅ Quiz créé avec succès !")
                        st.rerun()

    st.markdown("---")
    st.subheader(f"{COULEURS_MATIERES[matiere_quiz]} Quiz de {matiere_quiz}")

    liste_fichiers_quiz = lister_quiz_matiere(matiere_quiz)

    if not liste_fichiers_quiz:
        st.info("Aucun quiz enregistré pour cette matière.")
    else:
        for fichier in liste_fichiers_quiz:
            quiz = charger_quiz(matiere_quiz, fichier)

            nb_reussi = sum(1 for q in quiz["questions"] if q["statut"] == "reussi")
            nb_total = len(quiz["questions"])

            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"📘 **{quiz['titre']}**")
            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_quiz_{matiere_quiz}_{fichier}"):
                    os.remove(os.path.join(DOSSIER_EXERCICES, matiere_quiz, fichier))
                    st.success("✅ Quiz supprimé.")
                    st.rerun()

            st.caption(f"Progression : {nb_reussi}/{nb_total}")
            st.progress(nb_reussi / nb_total if nb_total > 0 else 0)

            with st.expander("Voir les questions"):
                for i, question in enumerate(quiz["questions"]):
                    if question["statut"] == "reussi":
                        icone_statut = "✅"
                    elif question["statut"] == "a_revoir":
                        icone_statut = "🔁"
                    else:
                        icone_statut = "⚪"

                    with st.expander(f"{icone_statut} Q{i+1} : {question['question']}"):
                        cle_voir = f"voir_{matiere_quiz}_{fichier}_{i}"
                        if cle_voir not in st.session_state:
                            st.session_state[cle_voir] = False

                        if st.button("👁️ Voir la réponse", key=f"btn_{cle_voir}"):
                            st.session_state[cle_voir] = True
                            st.rerun()

                        if st.session_state[cle_voir]:
                            st.write(f"**Réponse :** {question['reponse']}")

                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("✅ J'ai réussi", key=f"reussi_{matiere_quiz}_{fichier}_{i}"):
                                quiz["questions"][i]["statut"] = "reussi"
                                sauvegarder_quiz(matiere_quiz, fichier, quiz)
                                st.balloons()
                                nb_reussi_apres = sum(1 for q in quiz["questions"] if q["statut"] == "reussi")
                                if nb_reussi_apres == nb_total:
                                    st.success("🎉 Bravo, tu as terminé ce quiz à 100% !")
                                st.rerun()
                        with col_b:
                            if st.button("🔁 À revoir", key=f"revoir_{matiere_quiz}_{fichier}_{i}"):
                                quiz["questions"][i]["statut"] = "a_revoir"
                                sauvegarder_quiz(matiere_quiz, fichier, quiz)
                                st.rerun()

# --- Page Progression ---
elif page == "📊 Progression":
    st.header("📊 Progression")

    stats_par_matiere, total_global = calculer_statistiques()

    if total_global["total"] == 0:
        st.info("Aucun quiz enregistré pour le moment. Crée des quiz dans l'onglet 📝 Exercices & Quiz pour voir ta progression ici.")
    else:
        st.subheader("🌍 Progression globale")
        pourcentage_global = round((total_global["reussi"] / total_global["total"]) * 100)
        st.progress(pourcentage_global / 100)
        st.write(f"{pourcentage_global}% de réussite globale ({total_global['reussi']}/{total_global['total']} questions)")

        st.markdown("---")
        st.subheader("📚 Détail par matière")
        for matiere, stats in stats_par_matiere.items():
            pourcentage = round((stats["reussi"] / stats["total"]) * 100)
            st.write(f"{COULEURS_MATIERES[matiere]} **{matiere}** — {pourcentage}% ({stats['reussi']}/{stats['total']})")
            st.progress(pourcentage / 100)

        st.markdown("---")
        st.subheader("🔁 Questions à revoir en priorité")
        questions_a_revoir = []
        for matiere in LISTE_MATIERES:
            fichiers = lister_quiz_matiere(matiere)
            for fichier in fichiers:
                quiz = charger_quiz(matiere, fichier)
                for question in quiz["questions"]:
                    if question["statut"] == "a_revoir":
                        questions_a_revoir.append((matiere, quiz["titre"], question["question"]))

        if not questions_a_revoir:
            st.success("Aucune question à revoir, bravo ! 🎉")
        else:
            for matiere, titre_quiz, question in questions_a_revoir:
                st.write(f"{COULEURS_MATIERES[matiere]} **{matiere}** ({titre_quiz}) — {question}")