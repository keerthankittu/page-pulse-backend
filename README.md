# Page Pulse - SEO & Performance Auditor

Page Pulse is a lightweight, asynchronous web tool that performs instant technical SEO and performance audits on any given URL.

## Setup & Local Development

This project is split into a React frontend and a FastAPI backend.

### Backend (FastAPI)
1. Navigate to the backend directory.
2. Create a virtual environment: `python -m venv venv`
3. Activate the environment and install dependencies: `pip install -r requirements.txt`
4. Run the development server: `uvicorn main:app --reload`

### Frontend (React + Vite)
1. Navigate to the frontend directory.
2. Install dependencies: `npm install`
3. Start the development server: `npm run dev`

## API Contract

**Endpoint:** `POST /api/audit`
**Content-Type:** `application/json`

**Request Body:**
json
{
  "url": "[https://example.com](https://example.com)"
}
Success Response (200 OK):

JSON
{
  "url": "[https://example.com](https://example.com)",
  "status_code": 200,
  "response_time_ms": 345.12,
  "title": "Example Domain",
  "meta_description": "No meta description found",
  "h1_count": 1,
  "images_missing_alt": 0,
  "approximate_word_count": 42
}
Error Responses:

400 Bad Request: Invalid URL or unreachable server.

408 Request Timeout: Target server took longer than 10 seconds to respond.

415 Unsupported Media Type: Target URL returned a non-HTML document (e.g., JSON).

## Design Decisions & Reasoning
FastAPI for Native Async Capabilities
Web scraping is fundamentally I/O bound. I chose FastAPI and httpx because native asynchronous handling allows the backend to process concurrent HTTP requests without blocking the main thread. This ensures the API remains fast and scalable under load.

BeautifulSoup over Headless Browsers
While tools like Playwright or Selenium can execute JavaScript to render dynamic DOMs, they introduce massive overhead and slow down response times significantly. I opted for BeautifulSoup to parse raw HTML. This keeps the tool lightweight, limits the dependency footprint, and ensures response times stay well under a second for standard pages.

Strict UI Failure States vs. Silent Fails
Rather than letting the backend crash on timeouts or bad inputs, I engineered strict try-except blocks to catch specific network anomalies (403s, 404s, Timeouts, non-HTML content) and map them to custom HTTP exceptions. The React frontend is designed to interpret these specific exceptions and render a dedicated error UI, ensuring the user is always informed and the application never white-screens.

AI Usage Statement
I utilized AI models as collaborative pair programmers during this build. I leveraged AI to generate the boilerplate setup for the FastAPI backend and to quickly scaffold the pytest structure. After reviewing the generated code, I manually refined the BeautifulSoup parsing logic, styled the React frontend using Tailwind CSS for a modern aesthetic, and implemented the API error-handling logic to ensure strict adherence to the assessment's crash-free requirements.
