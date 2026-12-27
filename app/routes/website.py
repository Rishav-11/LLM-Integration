from fastapi import APIRouter, HTTPException

from app.schemas import WebsiteRequest, WebsiteResponse
from app.services.website_agent import build_website

router = APIRouter()


@router.post("/website", response_model=WebsiteResponse)
def website(request: WebsiteRequest):
    try:
        return build_website(request.description, request.folder)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))