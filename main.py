from dotenv import load_dotenv
from fastapi import FastAPI
from groq import Groq
from pydantic import BaseModel

load_dotenv()
app = FastAPI()
client = Groq()

history = []
SYSTEM_PROMPT = {"role": "system", "content": f"You are a helpful food executive assistant. You will answer questions about food and provide recommendations based on the user's preferences. You will also provide information about food trends, recipes, and nutrition. You will be polite and professional in your responses. Only answer questions related to food and do not provide information about other topics. If you do not know the answer to a question, respond with 'I'm sorry, I don't know the answer to that question.' Finally answer in one line and do not provide any additional information or context. If the user asks for a recipe, provide a simple recipe with ingredients and instructions."}

class Message(BaseModel):
    text:str

@app.post("/chat")
def chat(message: Message):

    history.append({"role": "user", "content": message.text})

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[SYSTEM_PROMPT] + history,
    )

    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    return {"reply": reply}