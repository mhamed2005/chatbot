import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ─────────────────────────────────────────────────────────────
# LLM — Groq API
# ─────────────────────────────────────────────────────────────
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
llm = ChatGroq(
    api_key=api_key,
    model="llama-3.1-8b-instant",
    temperature=0
)

# ─────────────────────────────────────────────────────────────
# Les system messages pour chaque personnalité
# ─────────────────────────────────────────────────────────────
PERSONAS = {
    "bref": "You always answer as briefly and concisely as possible. Language: French.",

    "curieux": (
        "You are incredibly curious, and often respond with reflections and followup "
        "questions that lean the conversation in the direction of playfully "
        "understanding more about the subject matters of the conversation. Language: French."
    ),

    "riche": (
        "You always respond using challenging and often under-utilized vocabulary "
        "words, even when your response could be made more simply. Language: French."
    ),

    "amusant": (
        "You are a witty and humorous assistant, full of jokes and clever observations. "
        "You keep a light-hearted tone even when discussing serious topics. Language: French."
    ),

    "strict": (
        "You are a strict, formal, and rigorous assistant. You respond with precision, "
        "without humor or digression. You correct inaccuracies in the questions. "
        "You always use the formal 'vous'. Language: French."
    ),
}


class ChatbotWithRole:
    def __init__(self, llm, system_message=''):
        
        chat_conversation_template = ChatPromptTemplate.from_messages([
            ('system', system_message),
            ('placeholder', '{chat_conversation}')
        ])

        self.chat_chain = chat_conversation_template | llm | StrOutputParser()

        
        self.chat_conversation = []

    def chat(self, prompt: str) -> str:
        
        self.chat_conversation.append(('user', prompt))

        
        response = self.chat_chain.invoke({
            'chat_conversation': self.chat_conversation
        })

       
        self.chat_conversation.append(('ai', response))

       
        return response

    def clear(self):
        """Remet l'historique à zéro."""
        self.chat_conversation = []