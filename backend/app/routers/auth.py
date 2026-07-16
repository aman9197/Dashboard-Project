from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
import urllib.parse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.get("/login")
def get_login_url(state: str = Query(None, description="Client state token")):
    """
    Generates the Microsoft Entra ID authorization redirection URL.
    """
    try:
        url = auth_service.get_authorization_url(state=state)
        return {"auth_url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/callback")
def oauth_callback(
    code: str = Query(..., description="Authorization code from Entra ID"),
    state: str = Query(None, description="Returned client state token")
):
    """
    Handles the redirect callback, exchanges authorization code for tokens,
    and redirects the browser to the frontend root with the tokens.
    """
    try:
        token_response = auth_service.acquire_token_by_auth_code(code)
        
        # Extract basic user identity information if present in the ID token claims
        id_token_claims = token_response.get("id_token_claims", {})
        name = id_token_claims.get("name", "")
        email = id_token_claims.get("preferred_username", "")
        token = token_response.get("access_token", "")
        
        # Redirect to the frontend root page carrying query params
        params = {
            "access_token": token,
            "name": name,
            "email": email
        }
        query_string = urllib.parse.urlencode(params)
        return RedirectResponse(url=f"/?{query_string}")
        
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/me")
def get_current_user():
    """
    Placeholder endpoint to fetch current authenticated user profile.
    """
    return {
        "authenticated": False,
        "message": "Auth session token verification is required for full details."
    }

