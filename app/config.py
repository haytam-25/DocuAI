import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

APP_NAME = os.getenv("APP_NAME", "DocuAI")
DOCUMENTS_DIR = BASE_DIR / "documents"
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 10 * 1024 * 1024))
EXTENSIONES_PERMITIDAS = (".txt", ".pdf")

GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
GEMINI_MODEL=os.getenv("GEMINI_MODEL")
GEMINI_EMBEDDING_MODEL= os.getenv("GEMINI_EMBEDDING_MODEL")

if not GEMINI_API_KEY or not GEMINI_MODEL:
    raise ValueError("Falta la configuración de Gemini")