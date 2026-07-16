import io
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    # Can be HTML content or fallback JSON
    assert b"AuraBI" in response.content or b"status" in response.content

@patch("app.services.auth_service.AuthService.get_authorization_url")
def test_get_login_url(mock_get_url):
    mock_get_url.return_value = "https://login.microsoftonline.com/common/oauth2/v2.0/authorize?mock=true"
    response = client.get("/api/auth/login")
    assert response.status_code == 200
    assert "auth_url" in response.json()
    assert "login.microsoftonline.com" in response.json()["auth_url"]

@patch("app.services.auth_service.AuthService.acquire_token_by_auth_code")
def test_oauth_callback_redirect(mock_acquire_token):
    mock_acquire_token.return_value = {
        "access_token": "mock-token-12345",
        "id_token_claims": {
            "name": "Alice Developer",
            "preferred_username": "alice@aurabi.io"
        }
    }
    response = client.get("/api/auth/callback?code=abc123state", follow_redirects=False)
    assert response.status_code == 307 or response.status_code == 302
    assert "access_token=mock-token-12345" in response.headers["location"]
    assert "name=Alice+Developer" in response.headers["location"]


def test_chat_endpoint_empty_schema():
    response = client.post("/api/chat", json={"prompt": "build report"})
    assert response.status_code == 200
    assert "connect a database" in response.json()["reply"].lower()
    assert response.json()["report_url"] is None

@patch("app.services.groq_service.GroqService.generate_chat_completion")
@patch("app.services.rag_service.RAGService.retrieve_context")
def test_chat_endpoint_lrm_json_parse(mock_retrieve, mock_groq):
    mock_retrieve.return_value = {
        "retrieved_kpis": []
    }
    # Return structured JSON mock
    mock_groq.return_value = '{"explanation": "Successfully generated layout", "visuals": [], "dax_measures": [{"name": "Sales growth", "formula": "DIVIDE(1, 2)"}]}'
    
    payload = {
        "prompt": "build report",
        "schema_metadata": {
            "table_name": "Sales",
            "columns": [{"name": "Revenue", "dataType": "Double"}]
        }
    }
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    assert "Successfully generated layout" in response.json()["reply"]
    assert "Sales growth" in response.json()["reply"]
    assert response.json()["report_url"] is not None

@patch("app.services.groq_service.GroqService.generate_chat_completion")
@patch("app.services.rag_service.RAGService.retrieve_context")
def test_chat_endpoint_lrm_fallback(mock_retrieve, mock_groq):
    mock_retrieve.return_value = {
        "retrieved_kpis": [
            {
                "kpi_name": "Total Sales",
                "dax_formula": "Total Sales = SUM(Sales[Revenue])"
            }
        ]
    }
    # Trigger Exception to force RAG fallback path
    mock_groq.side_effect = Exception("API rate limit exceeded")
    
    payload = {
        "prompt": "YoY growth",
        "schema_metadata": {
            "table_name": "Sales",
            "columns": [{"name": "Revenue", "dataType": "Double"}]
        }
    }
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200
    assert "Fallback Mode" in response.json()["reply"]
    assert "Total Sales" in response.json()["reply"]
    assert response.json()["report_url"] is not None


def test_upload_file():
    csv_data = "OrderID,Revenue\n1,100.5\n2,200.2\n"
    file_payload = {"file": ("sales.csv", io.BytesIO(csv_data.encode("utf-8")), "text/csv")}
    response = client.post("/api/upload", files=file_payload)
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["schema"]["table_name"] == "sales"
    assert response.json()["schema"]["row_count"] == 2

@patch("app.services.groq_service.GroqService.test_connection")
def test_health_check_healthy(mock_test_conn):
    mock_test_conn.return_value = True
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["integrations"]["groq_api"] == "connected"

@patch("app.services.groq_service.GroqService.test_connection")
def test_health_check_degraded(mock_test_conn):
    mock_test_conn.return_value = False
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "degraded"
    assert response.json()["integrations"]["groq_api"] == "disconnected"

def test_save_schedule():
    payload = {
        "connection_link": "postgresql://test",
        "cron": "0 0 * * *",
        "emails": "test@test.com",
        "report_name": "Test report"
    }
    response = client.post("/api/schedule", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "pipeline established" in response.json()["message"]


