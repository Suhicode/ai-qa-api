# AI Q&A API - FastAPI + Groq

A production-ready FastAPI backend for AI-powered question answering using Groq's free API. Designed for Oracle APEX integration.

## Features

- FastAPI framework with async support
- Groq API integration (free, fast Llama models)
- CORS enabled for all origins (APEX compatible)
- Comprehensive error handling and logging
- Environment variable configuration
- Health check endpoint
- Production-ready for Render deployment

## Tech Stack

- **Framework**: FastAPI 0.115.0
- **Server**: Uvicorn
- **AI Provider**: Groq (llama3-8b-8192)
- **Python**: 3.11+

## Project Structure

```
.
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
├── render.yaml          # Render deployment config
├── .env.example         # Environment variable template
└── README.md           # This file
```

## API Endpoints

### GET /
Root endpoint to check API status.

**Response:**
```json
{
  "status": "online",
  "service": "AI Q&A API",
  "version": "1.0.0",
  "endpoints": {
    "ask": "/ask"
  }
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "groq_configured": true
}
```

### POST /ask
Ask a question and get an AI-powered answer.

**Request:**
```json
{
  "question": "What is artificial intelligence?"
}
```

**Response:**
```json
{
  "answer": "Artificial Intelligence (AI) is a branch of computer science..."
}
```

## Local Development

### Prerequisites

- Python 3.11+
- Groq API key (get free at https://console.groq.com/)

### Setup

1. Clone or download this project

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=gsk_your_actual_api_key_here
```

6. Run the server:
```bash
uvicorn main:app --reload
```

The API will be available at: http://127.0.0.1:8000

## Testing the API

### Using curl

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?"}'
```

### Using Postman

- Method: POST
- URL: http://127.0.0.1:8000/ask
- Headers: Content-Type: application/json
- Body (raw JSON):
```json
{
  "question": "What is AI?"
}
```

### Using Python

```python
import requests

response = requests.post(
    "http://127.0.0.1:8000/ask",
    json={"question": "What is AI?"}
)
print(response.json())
```

## Deploy to Render

### Step 1: Prepare Your Code

Ensure all files are in your project directory:
- `main.py`
- `requirements.txt`
- `render.yaml`

### Step 2: Push to GitHub

1. Create a new GitHub repository
2. Push your code to GitHub:
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/your-repo.git
git push -u origin main
```

### Step 3: Deploy to Render

1. Go to https://render.com/
2. Sign up or log in
3. Click **"New +"** → **"Web Service"**
4. Connect your GitHub repository
5. Render will automatically detect the `render.yaml` file
6. Configure the service:
   - **Name**: ai-qa-api (or any name you prefer)
   - **Branch**: main
   - **Region**: Choose nearest region
7. **Important**: Add Environment Variable:
   - Click **"Advanced"** → **"Add Environment Variable"**
   - Key: `GROQ_API_KEY`
   - Value: Your actual Groq API key (get from https://console.groq.com/keys)
8. Click **"Create Web Service"**

### Step 4: Wait for Deployment

- Render will build and deploy your application
- This takes 2-5 minutes
- You can monitor the build logs in the Render dashboard
- Once deployed, you'll get a URL like: `https://ai-qa-api.onrender.com`

### Step 5: Test Your Deployed API

```bash
curl -X POST https://ai-qa-api.onrender.com/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is AI?"}'
```

## Oracle APEX Integration

### PL/SQL Code

```sql
DECLARE
    l_input VARCHAR2(4000) := 'What is artificial intelligence?';
    l_response CLOB;
    l_answer VARCHAR2(4000);
BEGIN
    -- Call the API
    l_response := apex_web_service.make_rest_request(
        p_url => 'https://ai-qa-api.onrender.com/ask',
        p_http_method => 'POST',
        p_body => '{"question": "' || l_input || '"}'
    );
    
    -- Parse JSON response
    apex_json.parse(l_response);
    l_answer := apex_json.get_varchar2(p_path => 'answer');
    
    -- Display result
    :P3_RESPONSE := l_answer;
END;
```

### APEX Process Setup

1. Create an APEX page with:
   - Text item: `P3_QUESTION`
   - Text area: `P3_RESPONSE`
   - Button: `P3_ASK`

2. Create a PL/SQL process on the button:
```sql
DECLARE
    l_response CLOB;
    l_answer VARCHAR2(4000);
BEGIN
    l_response := apex_web_service.make_rest_request(
        p_url => 'https://ai-qa-api.onrender.com/ask',
        p_http_method => 'POST',
        p_body => '{"question": "' || :P3_QUESTION || '"}'
    );
    
    apex_json.parse(l_response);
    l_answer := apex_json.get_varchar2(p_path => 'answer');
    :P3_RESPONSE := l_answer;
END;
```

3. Set the process to run "When Button Pressed" → `P3_ASK`

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Your Groq API key | Yes |
| `PORT` | Server port (default: 10000) | Optional |

## Getting a Groq API Key

1. Go to https://console.groq.com/
2. Sign up (free, no credit card required)
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and use it in your environment variables

## Error Handling

The API returns proper error responses:

- **400 Bad Request**: Invalid input
- **500 Internal Server Error**: API or processing failure

Example error response:
```json
{
  "error": "Internal server error",
  "detail": "Failed to process request: ..."
}
```

## Logging

The application uses Python's logging module with INFO level. Logs include:
- Request processing
- API calls
- Errors and exceptions

## Troubleshooting

### Deployment Issues

- **Build fails**: Check Render logs for dependency installation errors
- **Runtime error**: Ensure `GROQ_API_KEY` is set correctly in Render environment variables
- **API timeout**: Groq may be rate-limited on free tier

### Local Development Issues

- **Import errors**: Ensure all dependencies are installed via `pip install -r requirements.txt`
- **API key errors**: Verify `.env` file exists and contains valid `GROQ_API_KEY`
- **Port conflicts**: Change port using `uvicorn main:app --port 8001`

## License

MIT License - Free to use for personal and commercial projects

## Support

For issues or questions:
- Check Render deployment logs
- Verify Groq API key is valid
- Ensure all dependencies are installed
- Review this README for common solutions
