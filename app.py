import streamlit as st
import os

# ===========================================
# 🏠 TITRE ET INTRODUCTION
# ===========================================
st.title("📚 Organisation Scolaire de Marius")
st.write("Bienvenue dans ton espace personnel pour organiser tes cours, tes révisions et tes examens !")
st.success("L'application fonctionne correctement !")

# ===========================================
# 📖 CHOIX DE LA MATIÈRE
# ===========================================
matiere = st.selectbox(
    "Choisis la matière :",
    ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]
)

# ===========================================
# 📥 FORMULAIRE D'AJOUT D'UN COURS
# ===========================================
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
    submit = st.form_submit_button("💾 Enregistrer le cours")

    if submit:
        if fichier is not None:
            # Création du dossier de la matière s'il n'existe pas
            dossier_matiere = os.path.join("cours", matiere)
            os.makedirs(dossier_matiere, exist_ok=True)

            # Enregistrement du fichier (écriture binaire)
            chemin_fichier = os.path.join(dossier_matiere, fichier.name)
            with open(chemin_fichier, "wb") as f:
                f.write(fichier.getbuffer())

            # Enregistrement des informations (date + commentaire) dans un fichier jumeau
            chemin_infos = chemin_fichier + ".infos.txt"
            with open(chemin_infos, "w", encoding="utf-8") as f:
                f.write(f"Date du cours : {date_cours}\n")
                f.write(f"Commentaire : {commentaire}\n")

            st.success(f"✅ Fichier '{fichier.name}' enregistré pour {matiere} !")
        else:
            st.warning("⚠️ Merci de déposer un fichier avant d'enregistrer.")

# ===========================================
# 📂 AFFICHAGE DE LA LISTE DES COURS
# ===========================================
st.subheader(f"📂 Tes cours en {matiere}")

dossier_matiere = os.path.join("cours", matiere)

if os.path.exists(dossier_matiere):
    # On récupère tous les fichiers, en excluant les fichiers jumeaux (.infos.txt et .resume.txt)
    fichiers = [
        f for f in os.listdir(dossier_matiere)
        if not f.endswith(".infos.txt") and not f.endswith(".resume.txt")
    ]

    if fichiers:
        for nom_fichier in fichiers:
            chemin_fichier = os.path.join(dossier_matiere, nom_fichier)
            chemin_infos = chemin_fichier + ".infos.txt"
            chemin_resume = chemin_fichier + ".resume.txt"

            # --- Ligne principale : nom du fichier + bouton supprimer ---
            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(f"📄 {nom_fichier}")

                # Affichage des infos (date + commentaire) si elles existent
                if os.path.exists(chemin_infos):
                    with open(chemin_infos, "r", encoding="utf-8") as f:
                        contenu_infos = f.read()
                    st.caption(contenu_infos.replace("\n", " — "))

            with col2:
                if st.button("🗑️ Supprimer", key=f"suppr_{matiere}_{nom_fichier}"):
                    # Suppression du cours et de ses fichiers jumeaux
                    os.remove(chemin_fichier)
                    if os.path.exists(chemin_infos):
                        os.remove(chemin_infos)
                    if os.path.exists(chemin_resume):
                        os.remove(chemin_resume)
                    st.success(f"✅ '{nom_fichier}' a été supprimé.")
                    st.rerun()

            # --- Zone résumé et exercices (Claude) ---
            contenu_resume_existant = ""
            if os.path.exists(chemin_resume):
                with open(chemin_resume, "r", encoding="utf-8") as f:
                    contenu_resume_existant = f.read()

            with st.expander("📝 Résumé et exercices (Claude)"):
                contenu_resume = st.text_area(
                    "Colle ici le résumé de Claude :",
                    value=contenu_resume_existant,
                    key=f"resume_{matiere}_{nom_fichier}",
                    height=200
                )

                if st.button("💾 Enregistrer le résumé", key=f"save_resume_{matiere}_{nom_fichier}"):
                    with open(chemin_resume, "w", encoding="utf-8") as f:
                        f.write(contenu_resume)
                    st.success("✅ Résumé enregistré !")
                    st.rerun()

                # Aperçu formaté (comme dans le chat Claude)
                if contenu_resume_existant:
                    st.markdown("---")
                    st.markdown("**👀 Aperçu formaté :**")
                    st.markdown(contenu_resume_existant)

            st.divider()
    else:
        st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")
else:
    st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")