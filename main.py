from dotenv import load_dotenv
from fastapi import FastAPI
from groq import Groq
from pydantic import BaseModel

load_dotenv()
app = FastAPI()
client = Groq()

class Messsage(BaseModel):
    text:str

@app.post("/summarize")
def summarize(message: Messsage):
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": f"Summarize this message in two lines only:\n{message.text}"
            }
            
        ]
    )
    return response.choices[0].message.content