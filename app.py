import os
import io
import numpy as np
import tensorflow as tf
from flask import Flask, request, jsonify
from flask_cors import CORS  # Indispensable pour le lien Front -> Backend
from PIL import Image

app = Flask(__name__)
# Autorise votre Frontend à interroger cette API même s'ils sont sur des serveurs différents
CORS(app)

# 1. Chargement du modèle
# Assurez-vous que le fichier est dans le même dossier que app.py
MODEL_PATH = "model_catdog.keras"
model = tf.keras.models.load_model(MODEL_PATH)

def prepare_image(image):
    """
    Prétraitement identique à l'entraînement :
    - Mise en RGB
    - Redimensionnement 160x160
    - Normalisation entre -1 et 1 (Spécifique MobileNetV2)
    """
    if image.mode != "RGB":
        image = image.convert("RGB")
    
    image = image.resize((160, 160))
    img_array = tf.keras.preprocessing.image.img_to_array(image)
    
    # Normalisation : (pixel / 127.5) - 1.0
    img_array = (img_array / 127.5) - 1.0
    
    # Ajout de la dimension batch (1, 160, 160, 3)
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({"status": "API en ligne", "model": "MobileNetV2_CatDog"}), 200

@app.route('/predict', methods=['POST'])
def predict():
    # Vérification de la présence d'un fichier dans la requête
    if 'file' not in request.files:
        return jsonify({'error': 'Aucun fichier trouvé dans la requête'}), 400
    
    file = request.files['file']
    
    try:
        # Lecture et ouverture de l'image
        img_bytes = file.read()
        img = Image.open(io.BytesIO(img_bytes))
        
        # Prétraitement
        processed_img = prepare_image(img)
        
        # Inférence (Prédiction)
        prediction = model.predict(processed_img)[0][0]
        
        # Interprétation du score Sigmoid
        # 0 = Chat, 1 = Chien (selon l'ordre alphabétique des dossiers de départ)
        label = "Chien" if prediction > 0.5 else "Chat"
        
        # Calcul de l'indice de confiance
        confidence = float(prediction if prediction > 0.5 else 1 - prediction)

        # Réponse structurée en JSON
        return jsonify({
            'prediction': label,
            'confidence': f"{confidence:.2%}",
            'raw_score': round(float(prediction), 4)
        }), 200

    except Exception as e:
        return jsonify({'error': f"Erreur lors du traitement : {str(e)}"}), 500

if __name__ == '__main__':
    # Utilisation du port d'Heroku ou 5000 par défaut pour la VM Ubuntu
    port = int(os.environ.get("PORT", 5000))
    # host='0.0.0.0' est crucial pour Docker et l'accès externe
    app.run(host='0.0.0.0', port=port)