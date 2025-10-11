# backend/routers/message.py

from fastapi import APIRouter, HTTPException, Depends, status
from models import MessageRequest, MessageResponse 
from auth_utils import get_current_user 
from services import message_service # <<< サービス層をインポート

# --- ルーター定義 ---
message = APIRouter(
    prefix="/message", 
    tags=["Message Conversion"],
    dependencies=[Depends(get_current_user)] 
)

@message.post("/convert", response_model=MessageResponse)
async def convert_message(request: MessageRequest, user_id: int = Depends(get_current_user)):
    """
    ユーザーからのメッセージを受け取り、
    パートナーに送る優しく柔らかいメッセージ本文のみに変換して返します。
    JWT認証が必須です。
    """
    user_message = request.message
    
    try:
        # すべてのAIロジック（プロンプト、API呼び出し）はサービス層に委譲
        converted_text = await message_service.convert_message_for_partner(user_message)
        
        # ルーターは最終的な成功レスポンスを返します
        return MessageResponse(converted_message=converted_text)

    except ValueError as e:
        error_detail = str(e)
        
        # ルーターは、サービス層からの特定のエラーコードをパブリックなHTTPレスポンスに翻訳します
        if "GEMINI_CLIENT_UNAVAILABLE" in error_detail:
             raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
                detail="メッセージ変換サービスが利用できません。APIキーを確認してください。"
            )
        elif "CONVERSION_FAILED_EMPTY_RESPONSE" in error_detail:
             raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="AIによるメッセージ変換ができませんでした。別の言葉でお試しください。"
            )
        elif "GEMINI_API_ERROR" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="メッセージ変換サービスが混雑しているか、API制限に達しました。時間をおいて再度お試しください。"
            )
        else:
            # SERVICE_UNEXPECTED_ERRORやその他の予期せぬ問題
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="予期せぬシステムエラーが発生しました。"
            )