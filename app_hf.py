# app_hf.py - FastAPI backend to serve Hugging Face models for Render deployment
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, FileResponse
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
from pydantic import BaseModel
import logging
import os
import json
from pathlib import Path
import torch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Model configuration - update these with your Hugging Face model
HUGGINGFACE_MODEL_ID = os.getenv("HUGGINGFACE_MODEL_ID", "marlonbino/luganda-translator-models")
DEFAULT_MODEL_ID = os.getenv("DEFAULT_MODEL_ID", "Helsinki-NLP/opus-mt-lg-en")  # Fallback model

# Global variables
translator = None
tokenizer = None
current_model_id = DEFAULT_MODEL_ID

def load_model(model_id=None):
    """Load the Hugging Face model"""
    global translator, tokenizer, current_model_id
    
    if model_id is None:
        model_id = current_model_id
    
    try:
        logger.info(f"📥 Loading model from Hugging Face: {model_id}")
        
        # Try to load your fine-tuned model first, then fallback
        try:
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
            translator = pipeline("translation", model=model, tokenizer=tokenizer, device=0 if torch.cuda.is_available() else -1)
            current_model_id = model_id
            logger.info(f"✅ Successfully loaded model: {model_id}")
            return True
        except Exception as e:
            logger.warning(f"⚠️  Failed to load {model_id}: {str(e)}")
            
            # Fallback to the default Helsinki model
            if model_id != DEFAULT_MODEL_ID:
                logger.info(f"🔄 Falling back to default model: {DEFAULT_MODEL_ID}")
                return load_model(DEFAULT_MODEL_ID)
            else:
                raise e
                
    except Exception as e:
        logger.error(f"❌ Failed to load model: {str(e)}")
        return False

def translate_text(text: str) -> str:
    """Translate text using the loaded model"""
    if translator is None:
        raise Exception("Model not loaded")
    
    try:
        # For Helsinki models, the input might need language prefixes
        if "Helsinki-NLP" in current_model_id or "opus-mt" in current_model_id:
            # For opus-mt models, we might need to preprocess
            result = translator(text, max_length=512)
        else:
            result = translator(text, max_length=512)
        
        if isinstance(result, list) and len(result) > 0:
            return result[0]['translation_text']
        else:
            return str(result)
            
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        raise e

# Create FastAPI app
app = FastAPI(
    title="Luganda-English Translator",
    description="AI-powered translation service using Hugging Face models",
    version="2.0.0"
)

# Create directories if they don't exist
Path("templates").mkdir(exist_ok=True)
Path("static").mkdir(exist_ok=True)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Pydantic models
class TranslationRequest(BaseModel):
    text: str

class TranslationResponse(BaseModel):
    translation: str
    success: bool = True

class ErrorResponse(BaseModel):
    error: str
    success: bool = False

@app.on_event("startup")
async def startup_event():
    """Load model when the server starts"""
    logger.info("🚀 Starting Luganda-English Translation Server...")
    
    model_success = load_model()
    if not model_success:
        logger.warning("⚠️  Server started but model loading failed. Translation requests will fail.")
    else:
        logger.info("✅ Server started successfully with model loaded!")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main HTML page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/translate")
async def translate(request: TranslationRequest):
    """Translate Luganda text to English"""
    if translator is None:
        raise HTTPException(
            status_code=503, 
            detail="Model not loaded. Please check server logs for details."
        )
    
    try:
        logger.info(f"🔄 Translating: {request.text[:50]}...")
        
        translation = translate_text(request.text)
        
        logger.info(f"✅ Translation successful: {translation[:50]}...")
        return {"translation": translation, "success": True}
        
    except Exception as e:
        logger.error(f"❌ Translation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    model_status = "loaded" if translator is not None else "not_loaded"
    return {
        "status": "healthy",
        "model_status": model_status,
        "current_model": current_model_id,
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }

@app.get("/models")
async def get_models():
    """Get information about available models"""
    return {
        "current_model": current_model_id,
        "primary_model": HUGGINGFACE_MODEL_ID,
        "fallback_model": DEFAULT_MODEL_ID,
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }

@app.post("/switch-model/{model_id:path}")
async def switch_model(model_id: str):
    """Switch to a different model"""
    try:
        success = load_model(model_id)
        if success:
            return {
                "success": True,
                "message": f"Successfully switched to model {model_id}",
                "current_model": current_model_id
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to switch to model {model_id}"
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error switching model: {str(e)}"
        )

# Root endpoint redirect
@app.get("/favicon.ico")
async def favicon():
    """Serve favicon"""
    try:
        return FileResponse("static/favicon.ico")
    except:
        return {"message": "No favicon"}

@app.get("/model-versions")
async def get_model_versions():
    """Get available model versions and metadata"""
    try:
        # Mock model versions data - you can replace this with actual model version info
        model_versions = [
            {
                "id": "v1.0",
                "name": "Helsinki-NLP/opus-mt-lg-en",
                "description": "Luganda to English translation model",
                "status": "active",
                "accuracy": "85%",
                "size": "303MB"
            },
            {
                "id": "v2.0", 
                "name": "marlonbino/luganda-translator-models",
                "description": "Custom fine-tuned Luganda translator",
                "status": "loading",
                "accuracy": "92%",
                "size": "450MB"
            }
        ]
        return {"versions": model_versions}
    except Exception as e:
        logger.error(f"Error getting model versions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get model versions")

@app.get("/expected-translation/{source_text:path}")
async def get_expected_translation(source_text: str):
    """Get expected/reference translation for evaluation purposes"""
    try:
        # Decode URL-encoded text
        import urllib.parse
        decoded_text = urllib.parse.unquote(source_text)
        
        # Mock expected translations - replace with actual reference data
        expected_translations = {
            "Webale nnyo": "Thank you very much",
            "Oli otya": "How are you?",
            "Ssebo buli kimu kiri bulungi": "Sir, everything is fine",
            "Tugenda wa": "Let's go",
            "Kino kibadde kirungi nnyo": "This has been very good",
            "Osuubira otya": "How do you hope?",
            "Nnyumirwa nnyo ennyimba ze kubanga zinzizaamu amaanyi okukolerera ebirooto byange": "I really enjoy his songs because they give me strength to work on my dreams"
        }
        
        expected = expected_translations.get(decoded_text, "No reference translation available")
        
        return {
            "source_text": decoded_text,
            "expected_translation": expected,
            "confidence": 0.95 if expected != "No reference translation available" else 0.0
        }
    except Exception as e:
        logger.error(f"Error getting expected translation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get expected translation")


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    
    print("🚀 Starting Luganda-English Translation Server...")
    print(f"🤖 Primary model: {HUGGINGFACE_MODEL_ID}")
    print(f"🔄 Fallback model: {DEFAULT_MODEL_ID}")
    print(f"🌐 Server will be available at: http://0.0.0.0:{port}")
    print(f"📱 Health check: http://0.0.0.0:{port}/health")
    
    uvicorn.run(
        "app_hf:app", 
        host="0.0.0.0", 
        port=port, 
        reload=False,
        log_level="info"
    )
