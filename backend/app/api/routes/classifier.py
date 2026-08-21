from fastapi import APIRouter, Depends

from app.core import database
from app.core.security import get_current_user
from app.schemas.schemas import ErrorPredictRequest, ErrorPredictResponse
from app.services.classifier_service import classify_error

router = APIRouter(prefix="/api/classifier", tags=["classifier"])


@router.post("/predict", response_model=ErrorPredictResponse)
async def predict_error_category(request: ErrorPredictRequest, current_user: dict = Depends(get_current_user)):
    result = classify_error(request.message)
    database.record_prediction(
        current_user["id"],
        request.message,
        result.get("predicted_category"),
        result.get("confidence"),
    )
    return ErrorPredictResponse(**result)
