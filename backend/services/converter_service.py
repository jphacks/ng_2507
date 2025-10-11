# services/converter_service.py 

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

    # 判定のためのシステムプロンプト (システムインストラクションとして使用)
    system_instruction = (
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
        # 修正点1: system_instruction を config に移動
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_schema=response_schema
    )
    
    # ユーザープロンプト (判定対象のメッセージ)
    user_prompt_text = f"判定対象のメッセージ: {converter}"


    try:
        # 修正点2: Gemini API呼び出し: system/user roleの指定を止め、contentsにユーザープロンプトを直接渡し、configで構造化とsystem_instructionを指示
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            # 修正点3: contentsはユーザープロンプトのリストのみとする
            contents=[user_prompt_text], 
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
        raise ValueError(f"GEMINI_COMMUNICATION_ERROR: API communication failed: {e}")

    except json.JSONDecodeError:
        raise ValueError("CONVERSION_FAILED_JSON_PARSE: AIからのレスポンス解析に失敗しました。")
        
    except Exception as e:
        raise ValueError(f"SERVICE_UNEXPECTED_ERROR: An unexpected error occurred: {e}")



async def convert_converter_for_partner(user_converter: str) -> str:
    """
    Calls the Gemini API to convert the user's honest message into a soft, partner-friendly message.
    Raises ValueError on client failure or API issues, which the router will translate.
    """
    
    # Check if the client is initialized (Moved from Router)
    gemini_client = get_gemini_client()
    
    if not gemini_client:
        # Raise Python error for the Router to catch and convert to 503
        raise ValueError("GEMINI_CLIENT_UNAVAILABLE: Geminiクライアントが初期化されていません。")

    # --- PROMPT DEFINITION (Moved from Router) ---
    system_instruction = (
        "あなたは、妊婦さんの気持ちに寄り添い、パートナーに対する不満や不安を、優しく、誤解を生まない表現に変換するプロのメッセージライターです。"
        "**あなたの唯一のタスクは、変換後のメッセージの本文のみを返すことです。**"
        "**変換の意図、前置き（例: かしこまりました）、感謝の言葉、解説、見出し、記号（例: ---）などは一切含めないでください。**"
        "出力は、パートナーにそのまま送れる一通のメッセージ本文にしてください。"
    )

    # ユーザーに送るプロンプトの内容
    user_prompt_text = (
        f"以下の妊婦さんからの本音のメッセージを、上記のルールに従い、パートナーに送るための優しく角の立たない一通のメッセージ本文に変換してください。\n\n"
        f"元のメッセージ (妊婦さんの本音):\n「{user_converter}」\n\n"
        f"変換後のメッセージ本文:" 
    )
    # ---------------------------------------------

    try:
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL, 
            contents=[user_prompt_text],
            config=types.GenerateContentConfig( 
                system_instruction=system_instruction
            )
        )
        
        converted_text = response.text
        
        if not converted_text:
            raise ValueError("CONVERSION_FAILED_EMPTY_RESPONSE")
            
        return converted_text

    except APIError as e:
        raise ValueError(f"GEMINI_COMMUNICATION_ERROR: API communication failed: {e}")

    except json.JSONDecodeError:
        raise ValueError("CONVERSION_FAILED_JSON_PARSE: AIからのレスポンス解析に失敗しました。")
        
    except Exception as e:
        raise ValueError(f"SERVICE_UNEXPECTED_ERROR: An unexpected error occurred: {e}")




