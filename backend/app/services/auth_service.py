import logging
from typing import Any, Dict, List, Optional
import msal
from app.config import settings

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self) -> None:
        self.client_id = settings.entra_client_id
        self.client_secret = settings.entra_client_secret
        self.tenant_id = settings.entra_tenant_id
        self.redirect_uri = settings.redirect_uri
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        
        # Scopes for Power BI REST API + MS Graph Mail API + basic user profile
        self.default_scopes: List[str] = [
            "https://analysis.windows.net/powerbi/api/Report.ReadWrite.All",
            "https://analysis.windows.net/powerbi/api/Dataset.ReadWrite.All",
            "https://graph.microsoft.com/Mail.Send",
            "User.Read"
        ]

    def _get_msal_app(self) -> msal.ConfidentialClientApplication:
        if not self.client_id or not self.client_secret:
            logger.warning("Microsoft Entra ID Client ID or Client Secret is missing.")
            raise ValueError("Microsoft Entra ID credentials are not configured.")
        return msal.ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_secret=self.client_secret
        )

    def get_authorization_url(self, state: Optional[str] = None) -> str:
        """
        Generates the Entra ID authorization redirect URL.
        """
        try:
            app = self._get_msal_app()
            auth_url = app.get_authorization_request_url(
                self.default_scopes,
                redirect_uri=self.redirect_uri,
                state=state
            )
            return auth_url
        except Exception as e:
            logger.error(f"Error generating authorization URL: {e}")
            raise

    def acquire_token_by_auth_code(self, code: str) -> Dict[str, Any]:
        """
        Exchanges the authorization code for access, ID, and refresh tokens.
        """
        try:
            app = self._get_msal_app()
            result = app.acquire_token_by_authorization_code(
                code,
                scopes=self.default_scopes,
                redirect_uri=self.redirect_uri
            )
            
            if "error" in result:
                logger.error(f"Failed to exchange auth code: {result.get('error_description')}")
                raise ValueError(result.get("error_description", "Token exchange failed."))
                
            return result
        except Exception as e:
            logger.error(f"Error acquiring token by auth code: {e}")
            raise

    def acquire_token_silent(self, account: dict) -> Optional[Dict[str, Any]]:
        """
        Acquires a token silently from MSAL cache or refreshes it using the refresh token.
        """
        try:
            app = self._get_msal_app()
            result = app.acquire_token_silent(
                self.default_scopes,
                account=account
            )
            return result
        except Exception as e:
            logger.error(f"Error acquiring token silently: {e}")
            return None

auth_service = AuthService()
