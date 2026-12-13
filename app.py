import streamlit as st
import os

# ===============================
# TITRE ET INTRODUCTION
# ===============================
st.title("📚 Organisation Scolaire de Marius")
st.write("Bienvenue dans ton espace personnel pour organiser tes cours et tes révisions !")
st.success("L'application fonctionne correctement !")

# ===============================
# CHOIX DE LA MATIÈRE
# ===============================
matiere = st.selectbox(
    "Choisis la matière :",
    ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]
)

# ===============================
# FORMULAIRE D'AJOUT D'UN COURS
# ===============================
with st.form("formulaire_ajout_cours"):
    fichier = st.file_uploader(
        "Dépose ton cours ici (PDF ou photo) :",
        type=["pdf", "jpg", "jpeg", "png"]
    )
    date_cours = st.date_input("📅 Date du cours :")
    commentaire = st.text_area(
        "💬 Commentaire (optionnel) :",
        placeholder="Ex : chapitre sur les marchés, à revoir avant le contrôle"
    )
    bouton_enregistrer = st.form_submit_button("💾 Enregistrer le cours")

    if bouton_enregistrer:
        if fichier is not None:
            # On crée le dossier de la matière s'il n'existe pas encore
            dossier_matiere = os.path.join("cours", matiere)
            os.makedirs(dossier_matiere, exist_ok=True)

            # On enregistre le fichier du cours
            chemin_fichier = os.path.join(dossier_matiere, fichier.name)
            with open(chemin_fichier, "wb") as f:
                f.write(fichier.getbuffer())

            # On enregistre les infos (date + commentaire) dans un fichier jumeau
            chemin_infos = chemin_fichier + ".infos.txt"
            with open(chemin_infos, "w", encoding="utf-8") as f:
                f.write(f"Date du cours : {date_cours}\n")
                f.write(f"Commentaire : {commentaire}\n")

            st.success(f"✅ Fichier '{fichier.name}' enregistré pour {matiere} !")
        else:
            st.warning("⚠️ Merci de déposer un fichier avant d'enregistrer.")

st.divider()

# ===============================
# AFFICHAGE DE LA LISTE DES COURS
# ===============================
st.subheader(f"📂 Tes cours en {matiere}")

dossier_matiere = os.path.join("cours", matiere)

if os.path.exists(dossier_matiere):
    # On récupère tous les fichiers SAUF les .infos.txt et .resume.txt
    fichiers = [
        f for f in os.listdir(dossier_matiere)
        if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")
    ]

    if fichiers:
        for nom_fichier in fichiers:
            chemin_fichier = os.path.join(dossier_matiere, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            # --- Affichage du nom du fichier + bouton supprimer ---
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"📄 {nom_fichier}")
                # On affiche les infos (date + commentaire) si elles existent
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

            # --- Lecture du résumé existant (s'il y en a un) ---
            contenu_resume_existant = ""
            if os.path.exists(chemin_resume):
                with open(chemin_resume, "r", encoding="utf-8") as f:
                    contenu_resume_existant = f.read()

            # --- Zone résumé / exercices (Claude) ---
            with st.expander("📝 Résumé et exercices (Claude)"):

                # Clé unique pour se souvenir du mode (édition ou lecture)
                cle_mode_edition = f"edition_{matiere}_{nom_fichier}"

                # Si on n'a jamais défini ce mode :
                # - pas de résumé -> on ouvre direct l'édition
                # - résumé déjà présent -> on reste en lecture
                if cle_mode_edition not in st.session_state:
                    st.session_state[cle_mode_edition] = not bool(contenu_resume_existant)

                # MODE ÉDITION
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

                # MODE LECTURE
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