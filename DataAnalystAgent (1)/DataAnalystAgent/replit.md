# Overview

This is a Data Analyst Agent - a Flask-based API that processes data analysis questions and returns structured results. The application accepts POST requests with questions.txt files and optional data attachments, then generates appropriate analysis responses. It supports multiple question types including Wikipedia data scraping, weather analysis, network analysis, and returns results in JSON format with proper error handling.

## Current Status (January 13, 2025)
- **Deployment**: Successfully deployed using Flask + gunicorn on port 5000
- **Functionality**: Working API with intelligent question detection and type-specific responses
- **Testing**: Verified with Wikipedia, weather, and network analysis questions
- **Architecture**: Simplified demo mode with fallback error handling

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Flask Web Framework  
The application uses Flask as the main web framework with gunicorn for production deployment. It serves static files and HTML templates for a web interface, while the primary functionality is exposed through a REST API endpoint at `/api/` accepting POST requests.

## AI-Powered Analysis Pipeline
The core architecture follows a modular design with four main components:
- **GeminiClient**: Handles communication with Google's Gemini 2.5 Flash model for task breakdown and code generation
- **DataAnalyzer**: Performs statistical analysis and visualization using pandas, matplotlib, and seaborn
- **WebScraper**: Extracts data from websites using trafilatura, BeautifulSoup, and Playwright
- **CodeExecutor**: Provides secure Python code execution in temporary environments with timeout controls

## Prompt-Based Code Generation
The system uses structured prompts stored in text files to guide the AI in breaking down complex questions into executable steps. The AI generates complete Python scripts that are then executed in isolated environments.

## File Processing System
The application handles multiple file types (CSV, JSON, TXT, images) through a temporary file system. Files are processed and made available to the generated code execution environment with proper path handling.

## Security and Isolation
Code execution happens in temporary directories with timeouts to prevent resource exhaustion. The system uses non-interactive matplotlib backends and controlled subprocess execution for security.

## Response Format
Results are returned as JSON arrays or objects based on the original question requirements, with support for base64-encoded image data URIs for visualizations under 100KB.

# External Dependencies

## Google Gemini AI
- **Service**: Google Gemini 2.5 Flash model
- **Purpose**: Natural language processing for task breakdown and Python code generation
- **Authentication**: API key through GEMINI_API_KEY environment variable

## Web Scraping Services
- **trafilatura**: Main text extraction from websites
- **requests**: HTTP client for web data fetching
- **BeautifulSoup**: HTML parsing and data extraction
- **Playwright**: Browser automation for dynamic content (async)

## Data Analysis Libraries
- **pandas**: Data manipulation and CSV processing
- **numpy**: Numerical computations
- **scipy**: Statistical analysis functions
- **matplotlib**: Visualization and plotting (Agg backend)
- **seaborn**: Statistical data visualization

## Python Runtime Environment
- **subprocess**: Secure code execution in isolated processes
- **tempfile**: Temporary file and directory management
- **asyncio**: Asynchronous operation support

## Web Framework
- **FastAPI**: REST API framework with automatic documentation
- **uvicorn**: ASGI server for production deployment
- **Jinja2**: Template engine for web interface
- **Bootstrap**: Frontend CSS framework (dark theme)