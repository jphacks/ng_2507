# backend/routers/converter.py

from fastapi import APIRouter, HTTPException, Depends, status
# Import the new AggressionCheckResponse model
from models import MessageRequest, MessageResponse, AggressionCheckResponse 
from .auth_utils import get_current_user 
from services import converter_service # The Service layer handles AI logic


# --- ROUTER DEFINITION ---
converter = APIRouter(
    prefix="/converter", 
    tags=["Message Conversion"],
    # Apply authentication dependency to all routes in this router
    dependencies=[Depends(get_current_user)] 
)

# --- 1. Aggression Check Endpoint ---
@converter.post("/check_aggression", response_model=AggressionCheckResponse)
async def check_converter(request: MessageRequest, user_id: int = Depends(get_current_user)):
    """
    Receives a message and determines if its tone is aggressive or negative using AI.
    Requires JWT authentication.
    """
    user_converter = request.message
    
    try:
        # Delegate AI logic (prompting, API call) to the service layer
        # FIX 1: Updated function name to check_converter_aggression
        result = await converter_service.check_converter_aggression(user_converter) 
        
        # Router returns the structured boolean response
        return AggressionCheckResponse(
            is_aggressive=bool(result["is_aggressive"]),
            reason=str(result["reason"])
        )

    except ValueError as e:
        error_detail = str(e)
        
        # Translate specific service errors into public HTTP responses
        if "GEMINI_CLIENT_UNAVAILABLE" in error_detail:
              raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
                detail="Message check service is unavailable. Please check the API key."
              )
        elif "GEMINI_API_ERROR" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="The message check service is busy or reached its API limit. Please try again later."
            )
        else:
            # Catch SERVICE_UNEXPECTED_ERROR or other issues
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="An unexpected system error occurred during aggression check."
            )

# --- 2. Message Conversion Endpoint (Existing) ---
@converter.post("/convert", response_model=MessageResponse)
async def convert_converter(request: MessageRequest, user_id: int = Depends(get_current_user)):
    """
    Receives a user message and converts it into a soft, partner-friendly message body.
    Requires JWT authentication.
    """
    user_converter = request.message
    
    try:
        # Delegate all AI logic (prompting, API call) to the service layer
        # FIX 2: Updated function name to convert_converter_for_partner
        converted_text = await converter_service.convert_converter_for_partner(user_converter) 
        
        # Router returns the final success response
        return MessageResponse(converted_message=converted_text)

    except ValueError as e:
        error_detail = str(e)
        
        # Router translates specific service errors into public HTTP responses
        if "GEMINI_CLIENT_UNAVAILABLE" in error_detail:
              raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
                detail="Message conversion service is unavailable. Please check the API key."
              )
        elif "CONVERSION_FAILED_EMPTY_RESPONSE" in error_detail:
              raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="AI failed to convert the message. Please try with different wording."
              )
        elif "GEMINI_API_ERROR" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="The message conversion service is busy or reached its API limit. Please try again later."
            )
        else:
            # Catch SERVICE_UNEXPECTED_ERROR or other unexpected issues
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="An unexpected system error occurred during message conversion."
            )