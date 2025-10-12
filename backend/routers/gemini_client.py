import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- GLOBAL CLIENT INITIALIZATION ---
client = None 

try:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in .env or environment variables.")
    
    client = genai.Client(api_key=GEMINI_API_KEY)

except ValueError as e:
    print(f"ERROR: Gemini client initialization failed. {e}")

except Exception as e:
    print(f"ERROR: An unexpected error occurred during client initialization: {e}")
    

# --- GLOBAL ACCESSOR FUNCTION ---
def get_gemini_client():
    """
    Globally initializedなGemini Clientインスタンスを返します。
    この関数は引数を取らず、message_service.pyからの呼び出しに適合します。
    """
    return client

