import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- GLOBAL CLIENT INITIALIZATION ---
# 'client' 変数は初期化の結果を保持します
client = None 

try:
    if not GEMINI_API_KEY:
        # APIキーがない場合はValueErrorを発生させ、クライアントをNoneにする
        raise ValueError("GEMINI_API_KEY is not set in .env or environment variables.")
    
    # APIキーが存在する場合のみ、クライアントを初期化
    client = genai.Client(api_key=GEMINI_API_KEY)

except ValueError as e:
    # 実際のエラーメッセージをコンソールに出力
    print(f"ERROR: Gemini client initialization failed. {e}")
    # client は None のまま
except Exception as e:
    print(f"ERROR: An unexpected error occurred during client initialization: {e}")
    # client は None のまま

# --- GLOBAL ACCESSOR FUNCTION ---
def get_gemini_client():
    """
    Globally initializedなGemini Clientインスタンスを返します。
    この関数は引数を取らず、message_service.pyからの呼び出しに適合します。
    """
    return client

