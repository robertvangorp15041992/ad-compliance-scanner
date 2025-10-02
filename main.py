"""
Main FastAPI application for Ad-Compliance Scanner
Handles file uploads, processing pipeline, and report generation
"""

import os
import uuid
import json
import logging
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
from translations import get_translation, get_available_languages

# Import our modules
from db import db_manager
from modules.ocr import ocr_processor
from modules.stt import stt_processor
from modules.llm_mapper import llm_mapper
from modules.compliance import compliance_checker

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Ad-Compliance Scanner",
    description="AI-powered health claim compliance scanner for advertising content",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Create necessary directories
os.makedirs("static/uploads", exist_ok=True)
os.makedirs("static/reports", exist_ok=True)

# Pydantic models
class ScanRequest(BaseModel):
    headlines: str = ""
    ad_copy: str = ""
    cta: str = ""
    target_countries: List[str] = []

class ScanResult(BaseModel):
    scan_id: str
    status: str
    created_at: datetime
    results: Optional[dict] = None

# In-memory storage for scan results (in production, use Redis or database)
scan_results = {}

@app.on_event("startup")
async def startup_event():
    """Initialize database and create tables on startup"""
    try:
        db_manager.create_tables()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, lang: str = "en"):
    """Render the main upload form"""
    try:
        countries = db_manager.get_all_countries()
        available_languages = get_available_languages()
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "countries": countries,
            "lang": lang,
            "available_languages": available_languages,
            "t": lambda key: get_translation(lang, key)
        })
    except Exception as e:
        logger.error(f"Error loading home page: {e}")
        raise HTTPException(status_code=500, detail="Failed to load page")

@app.post("/scan")
async def scan_content(
    request: Request,
    headlines: str = Form(""),
    ad_copy: str = Form(""),
    cta: str = Form(""),
    target_countries: List[str] = Form([]),
    images: List[UploadFile] = File([]),
    videos: List[UploadFile] = File([]),
    zip_file: Optional[UploadFile] = File(None)
):
    """Process uploaded content and generate compliance report"""
    
    scan_id = str(uuid.uuid4())
    logger.info(f"Starting scan {scan_id}")
    
    try:
        # Initialize scan result
        scan_results[scan_id] = {
            'scan_id': scan_id,
            'status': 'processing',
            'created_at': datetime.now(),
            'results': None,
            'error': None
        }
        
        # Process the scan asynchronously (in production, use Celery or similar)
        result = await process_scan(
            scan_id, headlines, ad_copy, cta, target_countries, 
            images, videos, zip_file
        )
        
        scan_results[scan_id]['status'] = 'completed'
        scan_results[scan_id]['results'] = result
        
        # Redirect to report page
        return JSONResponse({
            'scan_id': scan_id,
            'status': 'completed',
            'redirect_url': f'/report/{scan_id}'
        })
        
    except Exception as e:
        logger.error(f"Error processing scan {scan_id}: {e}")
        scan_results[scan_id]['status'] = 'error'
        scan_results[scan_id]['error'] = str(e)
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")

async def process_scan(
    scan_id: str,
    headlines: str,
    ad_copy: str,
    cta: str,
    target_countries: List[str],
    images: List[UploadFile],
    videos: List[UploadFile],
    zip_file: Optional[UploadFile]
) -> dict:
    """Process the scan pipeline"""
    
    logger.info(f"Processing scan {scan_id}")
    
    # Step 1: Save uploaded files
    uploaded_files = await save_uploaded_files(scan_id, images, videos, zip_file)
    
    # Step 2: Extract text from images (OCR)
    ocr_results = []
    for file_info in uploaded_files['images']:
        ocr_result = ocr_processor.extract_text_from_image(file_info['path'])
        ocr_result['filename'] = file_info['filename']
        ocr_results.append(ocr_result)
    
    # Step 3: Extract text from videos (OCR + STT)
    video_results = []
    for file_info in uploaded_files['videos']:
        # Extract text from video frames
        frame_results = ocr_processor.extract_text_from_video_frames(file_info['path'])
        
        # Extract audio and transcribe
        stt_result = stt_processor.transcribe_video(file_info['path'])
        
        video_results.append({
            'filename': file_info['filename'],
            'frame_results': frame_results,
            'stt_result': stt_result
        })
    
    # Step 4: Extract text from ZIP file
    zip_results = []
    if uploaded_files['zip_file']:
        zip_results = ocr_processor.extract_from_zip(uploaded_files['zip_file']['path'])
    
    # Step 5: Combine all text
    combined_text = combine_all_text(ocr_results, video_results, zip_results)
    
    # Step 6: Get claims database for target countries
    claims_database = db_manager.get_claims_by_country(target_countries)
    
    # Step 7: LLM analysis and mapping
    input_data = {
        'ocr_text': combined_text['ocr_text'],
        'stt_text': combined_text['stt_text'],
        'headlines': headlines,
        'ad_copy': ad_copy,
        'cta': cta,
        'target_countries': target_countries
    }
    
    llm_analysis = llm_mapper.analyze_and_map_claims(input_data, claims_database)
    
    # Step 8: Compliance checking
    compliance_results = compliance_checker.check_compliance(
        llm_analysis['detected_phrases'],
        claims_database,
        target_countries
    )
    
    # Step 9: Generate summary
    summary = compliance_checker.generate_summary(compliance_results)
    
    # Step 10: Compile final result
    result = {
        'scan_id': scan_id,
        'created_at': datetime.now().isoformat(),
        'input_data': {
            'headlines': headlines,
            'ad_copy': ad_copy,
            'cta': cta,
            'target_countries': target_countries,
            'uploaded_files': uploaded_files
        },
        'extracted_content': {
            'ocr_results': ocr_results,
            'video_results': video_results,
            'zip_results': zip_results,
            'combined_text': combined_text
        },
        'llm_analysis': llm_analysis,
        'compliance_results': compliance_results,
        'summary': summary,
        'processing_metadata': {
            'total_files_processed': len(uploaded_files['images']) + len(uploaded_files['videos']) + (1 if uploaded_files['zip_file'] else 0),
            'claims_database_size': len(claims_database),
            'processing_time': datetime.now().isoformat()
        }
    }
    
    # Save result to file
    result_file = f"static/reports/{scan_id}.json"
    with open(result_file, 'w') as f:
        json.dump(result, f, indent=2, default=str)
    
    logger.info(f"Scan {scan_id} completed successfully")
    return result

async def save_uploaded_files(scan_id: str, images: List[UploadFile], videos: List[UploadFile], zip_file: Optional[UploadFile]) -> dict:
    """Save uploaded files to disk"""
    
    uploaded_files = {
        'images': [],
        'videos': [],
        'zip_file': None
    }
    
    # Create scan directory
    scan_dir = f"static/uploads/{scan_id}"
    os.makedirs(scan_dir, exist_ok=True)
    
    # Save images
    for image in images:
        if image.filename:
            file_path = f"{scan_dir}/{image.filename}"
            with open(file_path, "wb") as buffer:
                content = await image.read()
                buffer.write(content)
            uploaded_files['images'].append({
                'filename': image.filename,
                'path': file_path,
                'size': len(content)
            })
    
    # Save videos
    for video in videos:
        if video.filename:
            file_path = f"{scan_dir}/{video.filename}"
            with open(file_path, "wb") as buffer:
                content = await video.read()
                buffer.write(content)
            uploaded_files['videos'].append({
                'filename': video.filename,
                'path': file_path,
                'size': len(content)
            })
    
    # Save ZIP file
    if zip_file and zip_file.filename:
        file_path = f"{scan_dir}/{zip_file.filename}"
        with open(file_path, "wb") as buffer:
            content = await zip_file.read()
            buffer.write(content)
        uploaded_files['zip_file'] = {
            'filename': zip_file.filename,
            'path': file_path,
            'size': len(content)
        }
    
    return uploaded_files

def combine_all_text(ocr_results: List[dict], video_results: List[dict], zip_results: List[dict]) -> dict:
    """Combine all extracted text from different sources"""
    
    ocr_texts = []
    stt_texts = []
    
    # OCR from images
    for result in ocr_results:
        if result.get('text'):
            ocr_texts.append(result['text'])
    
    # OCR and STT from videos
    for video_result in video_results:
        # OCR from video frames
        for frame_result in video_result.get('frame_results', []):
            if frame_result.get('ocr_result', {}).get('text'):
                ocr_texts.append(frame_result['ocr_result']['text'])
        
        # STT from video audio
        if video_result.get('stt_result', {}).get('text'):
            stt_texts.append(video_result['stt_result']['text'])
    
    # OCR from ZIP file
    for result in zip_results:
        if result.get('text'):
            ocr_texts.append(result['text'])
    
    return {
        'ocr_text': '\n'.join(ocr_texts),
        'stt_text': '\n'.join(stt_texts)
    }

@app.get("/report/{scan_id}", response_class=HTMLResponse)
async def view_report(request: Request, scan_id: str):
    """View the compliance report"""
    
    try:
        # Check if scan exists in memory
        if scan_id not in scan_results:
            # Try to load from file
            result_file = f"static/reports/{scan_id}.json"
            if os.path.exists(result_file):
                with open(result_file, 'r') as f:
                    scan_results[scan_id] = {
                        'scan_id': scan_id,
                        'status': 'completed',
                        'results': json.load(f)
                    }
            else:
                raise HTTPException(status_code=404, detail="Report not found")
        
        scan_data = scan_results[scan_id]
        
        if scan_data['status'] == 'error':
            raise HTTPException(status_code=500, detail=scan_data['error'])
        
        if scan_data['status'] != 'completed':
            raise HTTPException(status_code=202, detail="Report still processing")
        
        return templates.TemplateResponse("report.html", {
            "request": request,
            "scan_data": scan_data,
            "results": scan_data['results']
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading report {scan_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to load report")

@app.get("/api/report/{scan_id}")
async def get_report_json(scan_id: str):
    """Get report data as JSON"""
    
    try:
        result_file = f"static/reports/{scan_id}.json"
        if not os.path.exists(result_file):
            raise HTTPException(status_code=404, detail="Report not found")
        
        with open(result_file, 'r') as f:
            return json.load(f)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading report JSON {scan_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to load report")

@app.post("/import-csv")
async def import_csv(csv_file: UploadFile = File(...)):
    """Import claims data from CSV file"""
    
    try:
        # Save uploaded CSV
        csv_path = f"static/uploads/{csv_file.filename}"
        with open(csv_path, "wb") as buffer:
            content = await csv_file.read()
            buffer.write(content)
        
        # Import to database
        rows_imported = db_manager.import_csv_data(csv_path)
        
        # Clean up file
        os.remove(csv_path)
        
        return {
            "message": f"Successfully imported {rows_imported} claims",
            "rows_imported": rows_imported
        }
        
    except Exception as e:
        logger.error(f"Error importing CSV: {e}")
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")

@app.get("/api/countries")
async def get_countries():
    """Get list of all countries in the database"""
    
    try:
        countries = db_manager.get_all_countries()
        return {"countries": countries}
    except Exception as e:
        logger.error(f"Error fetching countries: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch countries")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
