from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, AnyHttpUrl
import httpx
from bs4 import BeautifulSoup
import time

app = FastAPI(title="Page Pulse API")

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this to your frontend URL before deploying
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AuditRequest(BaseModel):
    url: str

@app.post("/api/audit")
async def audit_url(request: AuditRequest):
    target_url = request.url
    
    # Basic URL validation (ensure it has http/https)
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    start_time = time.time()
    
    try:
        # Disguise the scraper as a standard Chrome browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        # Use httpx for async HTTP requests with headers and a strict timeout
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, headers=headers) as client:
            response = await client.get(target_url)
            
        # Raise an exception for bad status codes (4xx, 5xx)
        response.raise_for_status()
        
    except httpx.TimeoutException:
        raise HTTPException(status_code=408, detail="Request timed out. The site took too long to respond.")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"HTTP Error: {e.response.status_code}")
    except httpx.RequestError:
        raise HTTPException(status_code=400, detail="Invalid URL or unable to reach the server.")

    # Ensure the response is HTML
    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type:
        raise HTTPException(status_code=415, detail="The URL did not return an HTML document.")

    # Calculate response time
    response_time = round((time.time() - start_time) * 1000, 2)  # in milliseconds

    # Parse with BeautifulSoup
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Extract required data
    title = soup.title.string.strip() if soup.title and soup.title.string else "No title found"
    
    meta_desc_tag = soup.find("meta", attrs={"name": "description"})
    meta_desc = meta_desc_tag["content"].strip() if meta_desc_tag and meta_desc_tag.get("content") else "No meta description found"
    
    h1_count = len(soup.find_all("h1"))
    
    images = soup.find_all("img")
    missing_alt_count = sum(1 for img in images if not img.get("alt") or not img.get("alt").strip())
    
    # Approximate word count (get readable text, split by whitespace)
    text = soup.get_text(separator=' ', strip=True)
    word_count = len(text.split())

    return {
        "url": target_url,
        "status_code": response.status_code,
        "response_time_ms": response_time,
        "title": title,
        "meta_description": meta_desc,
        "h1_count": h1_count,
        "images_missing_alt": missing_alt_count,
        "approximate_word_count": word_count
    }
