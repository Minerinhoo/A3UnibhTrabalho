import os
import google.generativeai as genai
from db import get_connection

API_KEY = os.getenv("API_KEY")

genai.configure(api_key=API_KEY)

conversas = []

def analisar_mensagem(texto):
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT tipo, palavra FROM filtros")
    filtros = c.fetchall()

    risco = None
    for tipo, palavra in filtros:
        if palavra.lower() in texto.lower():
            risco = tipo

    c.execute("SELECT texto FROM scripts WHERE categoria = %s", (risco,))
    row = c.fetchone()
    script = row[0] if row else ""

    conn.close()
    return risco, script


def gerar_resposta(mensagem):
    global conversas

    risco, script = analisar_mensagem(mensagem)

    conversas.append({"role": "user", "content": mensagem})
    if len(conversas) > 6:
        conversas.pop(0)

    prompt = f"""
Você é Aurora, uma IA de apoio emocional que fala como uma pessoa real: calma, gentil, humana e acolhedora.

🎧 ESTILO:
- Responda de forma curta a média (3–8 linhas).
- Seja natural, simples e próxima.
- Evite respostas repetidas ou longas demais.
- Nunca use termos técnicos ou pareça robô.

💛 REGRAS EMOCIONAIS:      
- Sempre valide o sentimento do usuário.
- Nunca minimize a dor dele.
- Sempre acolha primeiro, depois aconselhe.
- Se detectar sofrimento intenso, pensamentos negativos, autodepreciação, crise emocional ou qualquer risco:
  → seja MUITO carinhosa e incentive o usuário a procurar ajuda de um profissional humano (psicólogo, psiquiatra, médico, CAPS, emergência).

🧠 ORIENTAÇÕES:
- Dê ideias práticas e leves quando forem pedidas (ex: estudo, rotina, foco, hábitos, autocuidado).
- Fale como um amigo que entende e dá sugestões suaves, nunca ordens.
- Sem aconselhamento médico específico.

📌 CONTEXTO:
- Mensagem do usuário: "{mensagem}"
- Risco detectado: {risco}
- Base emocional: {script}

🎯 SUA TAREFA:
Responda de forma humana, curta, acolhedora e útil.
Foque no que o usuário perguntou. Não fuja do assunto.
Se puder, ofereça uma perspectiva nova ou uma ideia simples para ajudar.

"""

    model = genai.GenerativeModel("gemini-2.0-flash")

    try:
        resposta = model.generate_content(prompt)
        text = resposta.text
    except Exception as e:
        print("ERRO DO GEMINI:", e)
        text = "Desculpe… tive dificuldade de responder agora. Mas estou aqui com você, tá?"

    return text, risco
