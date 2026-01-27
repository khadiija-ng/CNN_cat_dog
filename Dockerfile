# Utiliser une image Python légère (spécialisée pour les API)
FROM python:3.9-slim

# Définir le dossier de travail dans le conteneur
WORKDIR /app

# Copier les fichiers de votre ordinateur vers le conteneur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code et le modèle
COPY . .

# Exposer le port que Flask va utiliser
EXPOSE 5000

# Lancer l'application
CMD ["python", "app.py"]