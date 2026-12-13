import streamlit as st
import os

# ============================================
# TITRE ET MESSAGE DE BIENVENUE
# ============================================

st.title("📚 Organisation Scolaire de Marius")

st.write("Bienvenue dans ton outil d'organisation ! Ici tu vas pouvoir ranger tes cours, suivre tes examens et préparer tes révisions.")

st.success("L'application fonctionne correctement !")

st.divider()

# ============================================
# SECTION : AJOUTER UN COURS
# ============================================

st.header("📁 Ajouter un cours")

matiere = st.selectbox(
    "Choisis la matière :",
    ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]
)

# On regroupe tout dans un formulaire : rien ne se passe tant qu'on n'a pas cliqué sur le bouton
with st.form("formulaire_ajout_cours"):
    fichier = st.file_uploader("Dépose ton cours ici (PDF ou photo) :", type=["pdf", "jpg", "jpeg", "png"])
    date_cours = st.date_input("📅 Date du cours :")
    commentaire = st.text_area(
        "💬 Commentaire (optionnel) :",
        placeholder="Ex : chapitre sur les marchés, à revoir avant le contrôle"
    )
    
    bouton_enregistrer = st.form_submit_button("💾 Enregistrer le cours")

# Ce qui se passe quand on clique sur le bouton
if bouton_enregistrer:
    if fichier is not None:
        # On crée (si besoin) le dossier de la matière
        dossier_matiere = os.path.join("cours", matiere)
        os.makedirs(dossier_matiere, exist_ok=True)
        
        # On enregistre le fichier du cours
        chemin_fichier = os.path.join(dossier_matiere, fichier.name)
        with open(chemin_fichier, "wb") as f:
            f.write(fichier.getbuffer())
        
        # On enregistre la date et le commentaire dans un fichier "jumeau"
        chemin_infos = chemin_fichier + ".infos.txt"
        with open(chemin_infos, "w", encoding="utf-8") as f:
            f.write(f"Date du cours : {date_cours}\n")
            f.write(f"Commentaire : {commentaire}\n")
        
        st.success(f"✅ Fichier '{fichier.name}' enregistré pour {matiere} !")
    else:
        st.warning("⚠️ Merci de déposer un fichier avant d'enregistrer.")

st.divider()

# ============================================
# SECTION : COURS DÉJÀ ENREGISTRÉS
# ============================================

st.header("📚 Cours déjà enregistrés")

dossier_matiere_actuelle = os.path.join("cours", matiere)

if os.path.exists(dossier_matiere_actuelle):
    tous_les_fichiers = os.listdir(dossier_matiere_actuelle)
    # On garde seulement les vrais cours (on ignore les fichiers .infos.txt)
    fichiers_existants = [f for f in tous_les_fichiers if not f.endswith(".infos.txt")]
    
    if len(fichiers_existants) > 0:
        st.write(f"Voici les cours de **{matiere}** :")
        
        for nom_fichier in fichiers_existants:
            colonne_nom, colonne_bouton = st.columns([4, 1])
            
            with colonne_nom:
                st.write(f"📄 {nom_fichier}")
                
                # On affiche la date et le commentaire s'ils existent
                chemin_infos = os.path.join(dossier_matiere_actuelle, nom_fichier + ".infos.txt")
                if os.path.exists(chemin_infos):
                    with open(chemin_infos, "r", encoding="utf-8") as f:
                        contenu_infos = f.read()
                    st.caption(contenu_infos.replace("\n", " — "))
            
            with colonne_bouton:
                if st.button("🗑️ Supprimer", key=f"suppr_{matiere}_{nom_fichier}"):
                    # Suppression du cours
                    chemin_a_supprimer = os.path.join(dossier_matiere_actuelle, nom_fichier)
                    os.remove(chemin_a_supprimer)
                    
                    # Suppression du fichier d'infos associé (s'il existe)
                    chemin_infos_a_supprimer = chemin_a_supprimer + ".infos.txt"
                    if os.path.exists(chemin_infos_a_supprimer):
                        os.remove(chemin_infos_a_supprimer)
                    
                    st.success(f"Fichier '{nom_fichier}' supprimé !")
                    st.rerun()
    else:
        st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")
else:
    st.info(f"Aucun cours enregistré pour {matiere} pour l'instant.")

