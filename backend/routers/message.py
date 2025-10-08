# backend/routers/message.py

import os
from dotenv import load_dotenv
from fastapi import APIRouter
from pydantic import BaseModel
from google import genai
from google.genai.errors import APIError

# --- 環境設定 ---
# .envファイルを読み込み、環境変数からAPIキーを取得
# NOTE: このファイルは backend/main.py から参照されるため、load_dotenv()は main.py側で呼ぶのが理想ですが、
# 各ルーターファイルでも実行することで、単体テスト時の安定性を高めます。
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

# --- スキーマ定義 ---
class MessageRequest(BaseModel):
    """
    リクエストボディのスキーマ: ユーザーから受け取る元のメッセージ
    Schema for the request body: the original message from the user.
    """
    message: str

class MessageResponse(BaseModel):
    """
    レスポンスボディのスキーマ: 変換後のメッセージ
    Schema for the response body: the converted message.
    """
    converted_message: str

# --- ルーター定義 ---
router = APIRouter()

@router.post("/convert", response_model=MessageResponse)
async def convert_message(request: MessageRequest):
    """
    ユーザーからのメッセージ（不安・不満）を受け取り、
    パートナーに送る優しく柔らかいメッセージ本文のみに変換して返します。
    Accepts a user message (anxiety/complaint) and returns only the softly converted message text.
    """
    user_message = request.message
    
    # クライアントが初期化されていない場合はエラーを返す
    if client is None:
        return MessageResponse(converted_message="メッセージ変換サービスが利用できません。APIキーを確認してください。")

    # --- プロンプト定義（出力形式を厳格に指定） ---
    system_instruction = (
        "あなたは、妊婦さんの気持ちに寄り添い、パートナーに対する不満や不安を、優しく、誤解を生まない表現に変換するプロのメッセージライターです。"
        "**あなたの唯一のタスクは、変換後のメッセージの本文のみを返すことです。**"
        "**変換の意図、前置き（例: かしこまりました）、感謝の言葉、解説、見出し、記号（例: ---）などは一切含めないでください。**"
        "出力は、パートナーにそのまま送れる一通のメッセージ本文にしてください。"
    )

    prompt = (
        f"以下の妊婦さんからの本音のメッセージを、上記のルールに従い、パートナーに送るための優しく角の立たない一通のメッセージ本文に変換してください。\n\n"
        f"元のメッセージ (妊婦さんの本音):\n「{user_message}」\n\n"
        f"変換後のメッセージ本文:" 
    )
    # ---------------------------------------------

    try:
        # Gemini APIを呼び出し (gemini-2.5-flashを推奨)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        
        converted_text = response.text.strip()
        if not converted_text:
            converted_text = "AIによるメッセージ変換ができませんでした。別の言葉でお試しください。"
            
        return MessageResponse(converted_message=converted_text)

    except APIError as e:
        # API呼び出しエラー時の処理（レート制限、認証エラーなど）
        print(f"ERROR: Gemini API Error occurred: {e}")
        return MessageResponse(converted_message="メッセージ変換サービスが混雑しているか、API制限に達しました。時間をおいて再度お試しください。")
        
    except Exception as e:
        # その他の予期せぬエラー
        print(f"ERROR: An unexpected error occurred: {e}")
        return MessageResponse(converted_message="予期せぬシステムエラーが発生しました。")
