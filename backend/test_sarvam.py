
import os
from dotenv import load_dotenv
from langchain_sarvam import ChatSarvam

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")

if not api_key:
    raise ValueError("Sarvam API key not found in .env")

llm = ChatSarvam(
    model="sarvam-105b",
    api_key=api_key,
    temperature=0
)

response = llm.invoke(
    "Reply with: Sarvam AI connection successful!"
)

print(response.content)
