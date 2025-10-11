from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any, Optional

# プロジェクトのルートにある依存関係をインポート
# 1. 認証済みユーザーを取得するユーティリティ (auth_utils.py)
from auth_utils import get_current_user
# 2. Pydanticデータモデル (models.py)
# NOTE: UserInDB is not defined in the provided models.py, assuming it's imported correctly.
# The core message models from your backend/models.py:
from models import Message, MessageCreate, MessageResponse # Assuming MessageResponse here means the full saved message

# 3. サービス層 (Supabaseへの接続とロジックをカプセル化)
import services.users_service as users_service
import services.messages_service as messages_service # Renamed the import to a generic message service

# The service file was previously named converter_service, 
# but for database actions like send_new_message, a dedicated message service is more appropriate. 
# We will assume a new service file named services/message_service.py exists.
# import services.converter_service as converter_service # REMOVED

# ルーターオブジェクトの定義
message_router = APIRouter(
    prefix="/message",
    tags=["Message Communication"]
)


# --- API Endpoints ---

@message_router.get("/partner", response_model=dict)
async def get_partner_info(
    # ユーザー認証が完了していることを確認
    # Assuming UserInDB is the correct type for the dependency
    current_user: Any = Depends(get_current_user) 
):
    """
    認証済みユーザーのパートナーIDと名前（メールアドレス）を取得します。
    """
    
    try:
        # パートナー情報取得をサービス層に委譲
        # NOTE: If current_user is the Users model, we need to access current_user.partner_id
        partner_info = users_service.get_partner_details(current_user.partner_id)
        
        # 取得した情報を整形して返す
        return {
            "partner_id": partner_info["user_id"],
            "partner_name": partner_info["email"].split('@')[0] # メールアドレスの@前を簡易的な名前とする
        }
        
    except ValueError as e:
        # サービス層でパートナーが見つからない、またはIDがない場合に発生する例外
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# ... (Imports and router definition remain the same)

@message_router.post("/messages", status_code=status.HTTP_201_CREATED, response_model=Message)
async def send_message(
    message_data: MessageCreate, # MessageCreate must now exclude 'recipient_id'
    current_user: Any = Depends(get_current_user) # Assuming UserInDB is the correct type
):
    """
    パートナーにメッセージを送信します。
    Recipient ID is automatically derived from the authenticated user's partner_id.
    """
    # 1. Recipient ID is the current user's partner_id
    partner_id = current_user.partner_id
    
    if not partner_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="メッセージを送信するには、パートナーとアカウントが連携されている必要があります。"
        )

    try:
        # メッセージ送信をサービス層に委譲
        # NOTE: We use partner_id for the recipient_id argument in the service call.
        new_message = messages_service.send_new_message(
            sender_id=current_user.user_id,
            recipient_id=partner_id, # CORRECTED: Derived from current_user
            original_content=message_data.content,
            converted_content=message_data.converted_content # Pass the optional converted content
        )
        return new_message
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Message sending failed: {e}")

# ... (get_message_history endpoint remains the same)

@message_router.get("/messages", response_model=List[Message])
async def get_message_history(
    current_user: Any = Depends(get_current_user) # Assuming UserInDB is the correct type
):
    """
    現在のユーザーとパートナー間のメッセージ履歴を取得します。（最新順）
    """
    # Assuming the authenticated user object has a partner_id field
    partner_id = current_user.partner_id
    
    if not partner_id:
        # パートナーがいない場合は空のリストを返す
        return []

    # メッセージ履歴取得をサービス層に委譲
    # The service function must now return a list of Message objects.
    messages = messages_service.get_user_message_history(
        user_id=current_user.user_id,
        partner_id=partner_id
    )
    
    return messages