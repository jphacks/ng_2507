# backend/services/converter_service.py
import os
import json
from typing import Optional, Dict, Union
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from models import MessageRequest
from routers.gemini_client import get_gemini_client
from google import genai
from google.genai.errors import APIError
from google.genai import types



# --- Gemini Model Selection ---
GEMINI_MODEL = "gemini-2.5-flash"
load_dotenv()  # Load .env file if present for local development

# --- CORE LOGIC ---

async def check_converter_aggression(converter: str) -> Dict[str, Union[bool, str]]:
    """
    Gemini APIを使用して、メッセージが攻撃的かどうかを判定します。
    結果をJSON形式で解析します。
    """
    gemini_client = get_gemini_client()
    
    if not gemini_client:
        raise ValueError("GEMINI_CLIENT_UNAVAILABLE: Geminiクライアントが初期化されていません。")

    # 判定のためのシステムプロンプト
    system_prompt = (
        "あなたはプロの感情分析AIです。提供されたメッセージが、"
        "個人的な攻撃、侮辱、怒り、過度な批判など、受信者を不快にさせる可能性のある"
        "攻撃的またはネガティブなトーンを含んでいるかどうかを厳密に判定してください。"
        "返答は必ずJSON形式で、'is_aggressive' (true/false) と 'reason' (なぜそう判断したかの簡潔な説明) のみを含めてください。"
    )

    # 期待するJSONスキーマ
    response_schema = {
        "type": "OBJECT",
        "properties": {
            "is_aggressive": {"type": "BOOLEAN", "description": "メッセージが攻撃的かどうか"},
            "reason": {"type": "STRING", "description": "その判断の簡単な根拠"}
        }
    }
    
    # NEW: 構造化レスポンスの設定
    generation_config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=response_schema
    )

    try:
        # Gemini API呼び出し: generate_content を使用し、configで構造化を指示
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                types.Content(
                    role="system", 
                    parts=[types.Part(text=system_prompt)]
                ),
                types.Content(
                    role="user", 
                    parts=[types.Part(text=f"converter: {converter}")] # Changed 'message'
                )
            ],
            config=generation_config
        )
        
        response_text = response.text
        
        if not response_text:
            raise ValueError("CONVERSION_FAILED_EMPTY_RESPONSE")
            
        # JSONレスポンスの解析
        response_data = json.loads(response_text)
        
        return {
            "is_aggressive": response_data.get("is_aggressive", False),
            "reason": response_data.get("reason", "判定根拠不明")
        }

    except APIError as e:
        # API側のエラー（レート制限など）
        raise ValueError(f"GEMINI_API_ERROR: {e}")
    except json.JSONDecodeError:
        raise ValueError("CONVERSION_FAILED_JSON_PARSE: AIからのレスポンス解析に失敗しました。")
    except Exception as e:
        # その他の予期せぬエラーを捕捉
        raise ValueError(f"SERVICE_UNEXPECTED_ERROR: {e}")



async def convert_converter_for_partner(user_converter: str) -> str:
    """
    Calls the Gemini API to convert the user's honest message into a soft, partner-friendly message.
    Raises ValueError on client failure or API issues, which the router will translate.
    """
    
    # Check if the client is initialized (Moved from Router)
    if get_gemini_client is None:
        # Raise Python error for the Router to catch and convert to 503
        raise ValueError("GEMINI_CLIENT_UNAVAILABLE")

    # --- PROMPT DEFINITION (Moved from Router) ---
    system_instruction = (
        "あなたは、妊婦さんの気持ちに寄り添い、パートナーに対する不満や不安を、優しく、誤解を生まない表現に変換するプロのメッセージライターです。"
        "**あなたの唯一のタスクは、変換後のメッセージの本文のみを返すことです。**"
        "**変換の意図、前置き（例: かしこまりました）、感謝の言葉、解説、見出し、記号（例: ---）などは一切含めないでください。**"
        "出力は、パートナーにそのまま送れる一通のメッセージ本文にしてください。"
    )

    prompt = (
        f"以下の妊婦さんからの本音のメッセージを、上記のルールに従い、パートナーに送るための優しく角の立たない一通のメッセージ本文に変換してください。\n\n"
        f"元のメッセージ (妊婦さんの本音):\n「{user_converter}」\n\n" # Changed 'user_message'
        f"変換後のメッセージ本文:" 
    )
    # ---------------------------------------------

    try:
        # Call the Gemini API (Core logic)
        response = get_gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        
        converted_text = response.text.strip()
        
        if not converted_text:
            # AI returned empty text
            raise ValueError("CONVERSION_FAILED_EMPTY_RESPONSE")
            
        return converted_text

    except APIError as e:
        print(f"ERROR: Gemini API Error occurred: {e}")
        # Raise Python error for the Router to catch and convert to 500
        raise ValueError("GEMINI_API_ERROR")
        
    except Exception as e:
        print(f"ERROR: An unexpected error occurred in service: {e}")
        raise ValueError("SERVICE_UNEXPECTED_ERROR")