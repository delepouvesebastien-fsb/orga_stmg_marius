# On importe la bibliothèque Streamlit et on lui donne un surnom "st"
import streamlit as st

# On affiche un titre tout en haut de la page
st.title("📚 Organisation Scolaire de Marius")

# On affiche un texte normal en dessous
st.write("Bienvenue dans ton outil d'organisation ! 🎉")

# On affiche un message de succès (en vert)
st.success("L'application fonctionne correctement !")

# Ligne de séparation visuelle
st.divider()

# Titre de la nouvelle section
st.header("📁 Ajouter un cours")

# Liste déroulante pour choisir la matière
matiere = st.selectbox(
    "Choisis la matière :",
    ["Management", "Droit", "Économie", "Sciences de Gestion", "Français", "Maths", "Espagnol"]
)

# Zone d'upload de fichier
fichier = st.file_uploader(
    "Dépose ton cours ici (PDF ou photo) :",
    type=["pdf", "jpg", "jpeg", "png"]
)

# Affichage de confirmation si un fichier a été uploadé
if fichier is not None:
    st.success(f"✅ Fichier '{fichier.name}' reçu pour la matière : {matiere}")