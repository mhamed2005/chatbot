"""
app.py — Le pont entre le HTML et chatbot.py
Lancer avec : python app.py
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# On importe notre chatbot et la liste des personas
from chatbot import ChatbotWithRole, PERSONAS, llm

app = Flask(__name__)
CORS(app)  # Permet au HTML d'appeler ce serveur

# ─────────────────────────────────────────────────────────────
# Stockage des sessions
# Clé = persona (ex: "curieux"), Valeur = instance ChatbotWithRole
# ─────────────────────────────────────────────────────────────
# Exemple après 2 clics utilisateur :
# sessions = {
#   "curieux": <ChatbotWithRole avec son historique>,
#   "strict":  <ChatbotWithRole avec son historique>,
# }
sessions = {}


def get_or_create_bot(persona: str) -> ChatbotWithRole:
    """
    Retourne le chatbot existant pour ce persona,
    ou en crée un nouveau si c'est la première fois.
    """
    if persona not in sessions:
        system_message = PERSONAS.get(persona, PERSONAS["bref"])
        sessions[persona] = ChatbotWithRole(llm, system_message=system_message)
    return sessions[persona]


# ─────────────────────────────────────────────────────────────
# Route principale : sert le fichier HTML
# ─────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "chatbot.html")


# ─────────────────────────────────────────────────────────────
# Route /chat  — appelée par le HTML quand l'utilisateur envoie un message
#
# Le HTML envoie :  { "persona": "curieux", "message": "Bonjour !" }
# Flask répond :    { "response": "Bonjour ! Comment vas-tu ?..." }
# ─────────────────────────────────────────────────────────────
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    persona = data.get("persona", "bref")   # personnalité choisie dans le HTML
    message = data.get("message", "")        # message tapé par l'utilisateur

    if not message:
        return jsonify({"error": "Message vide"}), 400

    # Récupérer (ou créer) le bot pour cette personnalité
    bot = get_or_create_bot(persona)

    # Envoyer le message → LangChain → Groq → réponse
    response = bot.chat(message)

    return jsonify({"response": response})


# ─────────────────────────────────────────────────────────────
# Route /clear — remet l'historique à zéro pour un persona
# ─────────────────────────────────────────────────────────────
@app.route("/clear", methods=["POST"])
def clear():
    data = request.get_json()
    persona = data.get("persona", "bref")

    if persona in sessions:
        sessions[persona].clear()

    return jsonify({"status": "ok"})


# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Serveur démarré sur http://localhost:5000")
    app.run(debug=True, port=5000)