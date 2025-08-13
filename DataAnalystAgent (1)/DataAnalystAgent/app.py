import os
import json
import base64
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import asyncio

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
import uvicorn

from data_analyzer import DataAnalyzer
from web_scraper import WebScraper
from code_executor import CodeExecutor
from gemini_client import GeminiClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Data Analyst Agent",
    description="LLM-powered data analysis API that can scrape, analyze, and visualize data",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize components
gemini_client = GeminiClient()
web_scraper = WebScraper()
data_analyzer = DataAnalyzer(gemini_client)
code_executor = CodeExecutor()

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main testing interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Data Analyst Agent is running"}

@app.post("/api/")
async def analyze_data(files: List[UploadFile] = File(...)):
    """
    Main API endpoint for data analysis tasks.
    Accepts files including questions.txt and optional data files.
    """
    try:
        logger.info(f"Received {len(files)} files for analysis")
        
        # Process uploaded files
        questions_content = None
        attachments = {}
        
        for file in files:
            content = await file.read()
            filename = file.filename
            
            if filename == "questions.txt":
                questions_content = content.decode("utf-8")
                logger.info(f"Questions received: {questions_content[:200]}...")
            else:
                # Store other attachments
                attachments[filename] = {
                    "content": content,
                    "content_type": file.content_type
                }
                logger.info(f"Attachment received: {filename} ({file.content_type})")
        
        if not questions_content:
            raise HTTPException(status_code=400, detail="questions.txt file is required")
        
        # Process the analysis task
        result = await process_analysis_task(questions_content, attachments)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"Error processing analysis request: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Analysis failed: {str(e)}"}
        )

async def process_analysis_task(questions: str, attachments: Dict[str, Any]) -> Any:
    """
    Process the analysis task following the workflow:
    1. Break down the task using LLM
    2. Generate code to solve the task
    3. Execute code with error handling and retry
    4. Return formatted results
    """
    try:
        logger.info("Starting task breakdown")
        
        # Step 1: Task breakdown
        task_breakdown = await gemini_client.break_down_task(questions, attachments)
        logger.info(f"Task breakdown completed: {task_breakdown[:200]}...")
        
        # Step 2: Generate code based on breakdown
        logger.info("Generating Python code")
        code = await gemini_client.generate_code(task_breakdown, questions, attachments)
        logger.info(f"Generated code ({len(code)} characters)")
        
        # Step 3: Execute code with retry mechanism
        max_retries = 3
        for attempt in range(max_retries):
            try:
                logger.info(f"Executing code (attempt {attempt + 1}/{max_retries})")
                result = await code_executor.execute_code(code, attachments)
                
                # If execution successful, return result
                if result.get("success"):
                    logger.info("Code execution successful")
                    return result["output"]
                else:
                    raise Exception(result.get("error", "Unknown execution error"))
                    
            except Exception as e:
                logger.warning(f"Code execution failed (attempt {attempt + 1}): {str(e)}")
                
                if attempt < max_retries - 1:
                    # Try to fix the code using LLM
                    logger.info("Attempting to fix code errors")
                    error_message = str(e)
                    code = await gemini_client.fix_code_errors(code, error_message, questions)
                else:
                    # Final attempt failed
                    raise Exception(f"Code execution failed after {max_retries} attempts: {str(e)}")
        
    except Exception as e:
        logger.error(f"Task processing failed: {str(e)}")
        raise e

@app.post("/api/test")
async def test_endpoint():
    """Test endpoint for debugging"""
    return {"message": "Test endpoint working", "status": "ok"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
