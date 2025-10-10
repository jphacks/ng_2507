# routers/gemini_client.py

import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# Geminiクライアントの初期化
try:
    if not GEMINI_API_KEY:
        # APIキーがない場合はValueErrorを発生させ、クライアントをNoneにする
        raise ValueError("GEMINI_API_KEY is not set in .env or environment variables.")
    client = genai.Client(api_key=GEMINI_API_KEY)
except ValueError as e:
    # 実際のエラーメッセージをコンソールに出力
    print(f"ERROR: Gemini client initialization failed. {e}")
    client = None
except Exception as e:
    print(f"ERROR: An unexpected error occurred during client initialization: {e}")
    client = None
    