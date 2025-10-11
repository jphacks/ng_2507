# backend/routers/converter.py

from fastapi import APIRouter, HTTPException, Depends, status
# Import the new AggressionCheckResponse model
from models import MessageRequest, MessageResponse, AggressionCheckResponse 
# REMOVED: from routers.auth_utils import get_current_user 
from services import converter_service # The Service layer handles AI logic


# --- ROUTER DEFINITION ---
converter = APIRouter(
    prefix="/converter", 
    tags=["Message Conversion"],
)

# --- 1. Aggression Check Endpoint (NO AUTH) ---
@converter.post("/check_aggression", response_model=AggressionCheckResponse)
async def check_converter(request: MessageRequest):
    """
    Receives a message and determines if its tone is aggressive or negative using AI.
    *** NO AUTHENTICATION REQUIRED ***
    """
    user_converter = request.message
    
    try:
        # Delegate AI logic (prompting, API call) to the service layer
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

@converter.post("/convert", response_model=MessageResponse)
async def convert_converter(request: MessageRequest):
    """
    Receives a user message and converts it into a soft, partner-friendly message body.
    *** NO AUTHENTICATION REQUIRED ***
    """
    user_converter = request.message
    
    try:
        # Delegate all AI logic (prompting, API call) to the service layer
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


