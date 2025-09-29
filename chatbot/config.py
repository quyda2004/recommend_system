from dotenv import load_dotenv
import os
import google.generativeai as genai
from transformers import AutoTokenizer, AutoModel

load_dotenv()  # Đọc biến môi trường từ file .env

GENAI_API_KEY = os.getenv("GENAI_API_KEY")
GENAI_MODEL_NAME = "models/gemini-2.5-flash-preview-09-2025"
PHOBERT_MODEL_NAME = "vinai/phobert-base"

genai.configure(api_key=GENAI_API_KEY)
gemini_model = genai.GenerativeModel(GENAI_MODEL_NAME)

tokenizer = AutoTokenizer.from_pretrained(PHOBERT_MODEL_NAME)
model = AutoModel.from_pretrained(PHOBERT_MODEL_NAME)