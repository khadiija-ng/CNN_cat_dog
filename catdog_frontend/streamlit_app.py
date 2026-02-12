"""
Interface Minimaliste - Classification Chiens vs Chats
Projet ADM 2025
"""

import streamlit as st
from PIL import Image
import time
import random

# CONFIG
USE_REAL_API = False  # ← Vous activerez en mettant true quand l'API sera dispo 
API_URL = "https://cnn-catdog-9708b5135654.herokuapp.com"  # ← Mettre la vraie URL quand disponible

# FONCTIONS
def predict(image):
    """Prédiction (simulée ou réelle)"""
    if USE_REAL_API:
        import requests, io
        try:
            buf = io.BytesIO()
            image.save(buf, format='PNG')
            buf.seek(0)
            r = requests.post(f"{API_URL}/predict", files={'file': buf}, timeout=30)
            return r.json() if r.status_code == 200 else {"success": False, "error": str(r.status_code)}
        except Exception as e:
            return {"success": False, "error": str(e)}
        
        #on a fais le teste sans api ici
    else:
        time.sleep(1)
        is_dog = random.random() > 0.5
        conf = round(random.uniform(85, 98), 2)
        return {
            "success": True,
            "prediction": {
                "class": "Chien" if is_dog else "Chat",
                "confidence": conf,
                "probabilities": {
                    "Chat": round(100-conf if is_dog else conf, 2),
                    "Chien": round(conf if is_dog else 100-conf, 2)
                }
            }
        }

# INTERFACE
st.title("🐾 Chiens vs Chats")
st.write("Téléchargez une image pour la classifier")

file = st.file_uploader("", type=['jpg', 'jpeg', 'png'])

if file:
    img = Image.open(file)
    st.image(img)
    
    if st.button("Analyser"):
        with st.spinner("..."):
            res = predict(img)
        
        if res['success']:
            p = res['prediction']
            emoji = "🐱" if p['class'] == "Chat" else "🐶"
            
            st.success(f"{emoji} **{p['class']}** ({p['confidence']}%)")
            
            col1, col2 = st.columns(2)
            col1.metric("Chat", f"{p['probabilities']['Chat']}%")
            col2.metric("Chien", f"{p['probabilities']['Chien']}%")
        else:
            st.error(res.get('error'))

st.caption("Projet ADM 2025")