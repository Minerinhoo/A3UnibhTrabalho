from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from modelo import gerar_resposta
from db import get_connection

app = Flask(__name__)
CORS(app)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/chat")
def chat():
    try:
        data = request.json
        msg = data.get("message", "").strip()

        if not msg:
            return jsonify({
                "response": "Digite algo para que eu possa te ouvir 💛",
                "risk": None
            }), 400

        resposta, risco = gerar_resposta(msg)

        # salvar no banco
        try:
            conn = get_connection()
            c = conn.cursor()
            c.execute(
                "INSERT INTO logs (user_message, bot_message, risco) VALUES (%s, %s, %s)",
                (msg, resposta, risco)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            print("Erro ao salvar no banco:", e)

        return jsonify({"response": resposta, "risk": risco})

    except Exception as e:
        print("ERRO NO BACKEND:", e)
        return jsonify({
            "response": "Desculpe… ocorreu um erro interno, mas estou aqui com você 💛",
            "risk": None
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
