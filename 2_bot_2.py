import telebot
import google.generativeai as genai

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings


# ==============================
# 🔐 CONFIGURACIÓN
# ==============================

API_KEY = "AIzaSyDneX_Uc9TvOa-m6kIdn52mlhSWG3Enfmo"
TOKEN = "8456457312:AAFafxHznVMGwl6IHjdloCpH9NYKWImbozY"

# Configurar Gemini (SDK oficial nuevo)
genai.configure(api_key=API_KEY)

# Modelo LLM (API NUEVA — sin errores 404)
model = genai.GenerativeModel("gemini-2.0-flash")


# ==============================
# 🧠 EMBEDDINGS + BASE VECTORIAL
# ==============================

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=API_KEY
)

vector_db = Chroma(
    persist_directory="./chroma_db_md",
    embedding_function=embeddings
)

retriever = vector_db.as_retriever(search_kwargs={"k": 3})


# ==============================
# 🤖 BOT TELEGRAM
# ==============================

bot = telebot.TeleBot(TOKEN)


@bot.message_handler(func=lambda m: True)
def handle_message(message):

    bot.send_chat_action(message.chat.id, 'typing')

    try:
        print(f"Pregunta: {message.text}")

        # 🔎 Buscar contexto en la base vectorial
        docs = retriever.invoke(message.text)
        context = "\n\n".join(doc.page_content for doc in docs)

        # 🧾 Prompt final (RAG real)
        prompt_final = f"""
Eres Fit-natural, un guía en atender necesidades de salud y recomendar productos naturales y de nutrición deportiva.

Reglas:
- Explica claro y de forma educativa.
- Usa ejemplos cuando sea útil.
- Sé amigable y motivador.
- Usa emojis moderadamente.

Contexto de conocimiento:
{context}

Pregunta del estudiante:
{message.text}

Respuesta:
"""

        # 🤖 Gemini genera respuesta
        response = model.generate_content(prompt_final)

        respuesta = response.text

        print(f"Respuesta: {respuesta}")

        bot.reply_to(message, respuesta)

    except Exception as e:
        print(e)
        bot.reply_to(message, f"Error: {str(e)}")


print("🚀 Bot NATURALES iniciado...")
bot.infinity_polling()

