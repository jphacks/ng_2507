# services/message_service.py

import os
from models import MessageRequest
from routers.gemini_client import client
from google import genai
from google.genai.errors import APIError

# --- CORE LOGIC ---

async def convert_message_for_partner(user_message: str) -> str:
    """
    Calls the Gemini API to convert the user's honest message into a soft, partner-friendly message.
    Raises ValueError on client failure or API issues, which the router will translate.
    """
    
    # Check if the client is initialized (Moved from Router)
    if client is None:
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
        f"元のメッセージ (妊婦さんの本音):\n「{user_message}」\n\n"
        f"変換後のメッセージ本文:" 
    )
    # ---------------------------------------------

    try:
        # Call the Gemini API (Core logic)
        response = client.models.generate_content(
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