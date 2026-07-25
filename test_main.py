import pytest
from fastapi.testclient import TestClient
from main import app  # Imports the FastAPI app from your main.py

# Create a synchronous test client for our FastAPI app
client = TestClient(app)

def test_audit_happy_path():
    """
    Test 1: Happy Path
    Verifies that a valid, standard HTML webpage (example.com) is parsed correctly
    and returns the expected JSON schema and 200 status code.
    """
    response = client.post("/api/audit", json={"url": "https://example.com"})
    
    # Assert successful HTTP status
    assert response.status_code == 200
    
    data = response.json()
    
    # Assert all required keys are present in the response
    expected_keys = [
        "url", "status_code", "response_time_ms", "title", 
        "meta_description", "h1_count", "images_missing_alt", "approximate_word_count"
    ]
    for key in expected_keys:
        assert key in data
        
    # Assert specific parsed values for example.com
    assert data["status_code"] == 200
    assert data["title"] == "Example Domain"
    assert data["h1_count"] == 1
    assert type(data["response_time_ms"]) in (int, float)

def test_audit_failure_invalid_url():
    """
    Test 2: Failure Case - Unreachable URL
    Verifies that passing a non-existent domain safely catches the httpx.RequestError
    and returns our custom 400 Bad Request error instead of crashing.
    """
    response = client.post("/api/audit", json={"url": "http://this-is-not-a-real-website-12345.com"})
    
    # Assert our custom error status code for unreachable servers
    assert response.status_code == 400
    assert "Invalid URL or unable to reach the server" in response.json()["detail"]

def test_audit_failure_non_html_response():
    """
    Test 3: Failure Case - Non-HTML Content
    Verifies that passing a URL that returns JSON (like an API endpoint) 
    fails gracefully with a 415 Unsupported Media Type error.
    """
    # api.github.com returns 'application/json', not 'text/html'
    response = client.post("/api/audit", json={"url": "https://api.github.com"})
    
    # Assert our custom error status code for invalid content types
    assert response.status_code == 415
    assert "The URL did not return an HTML document" in response.json()["detail"]