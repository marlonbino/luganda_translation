# app.py - FastAPI backend to serve your MLflow model
from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, FileResponse
import mlflow
import mlflow.transformers
from pydantic import BaseModel
import logging
import os
import json
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- MLflow Tracking URI Setup ---
import os
import mlflow
# Set the MLflow tracking URI. Default is remote-accessible server, can override with env var.
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://192.168.10.6:5000"))
# --- End MLflow Tracking URI Setup ---

# Model configuration - update these based on your MLflow experiment
MODEL_NAME = "opus-mt-lg-en-finetuned"  # Your model name
DEFAULT_MODEL_VERSION = "4"  # Your best model version
# Alternative: Use run_id directly if you prefer
# RUN_ID = "73ac707ddd13440e918b5e25246d57c4"
# MODEL_URI = f"runs:/{RUN_ID}/model"

# Global variable to store current model version
current_model_version = DEFAULT_MODEL_VERSION
MODEL_URI = f"models:/{MODEL_NAME}/{current_model_version}"

# Global variable to store the loaded model
translator = None

# Global variable to store test data
test_data = {}

def load_test_data():
    """Load test data from the JSONL file"""
    global test_data
    try:
        test_file_path = "/home/marlon/chl_scratch/dev/traslation/dataset/custom/luganda/test.jsonl"
        logger.info(f"📖 Loading test data from: {test_file_path}")
        
        # Check if file exists
        if not os.path.exists(test_file_path):
            logger.error(f"❌ Test file not found: {test_file_path}")
            return False
        
        test_data = {}
        with open(test_file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    data = json.loads(line.strip())
                    source = data.get('source', '').strip()
                    target = data.get('target', '').strip()
                    if source and target:
                        test_data[source] = target
                except json.JSONDecodeError as e:
                    logger.warning(f"⚠️  Skipping invalid JSON at line {line_num}: {e}")
        
        logger.info(f"✅ Loaded {len(test_data)} test examples")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to load test data: {str(e)}")
        return False

def get_available_model_versions():
    """Get available model versions from MLflow"""
    try:
        client = mlflow.tracking.MlflowClient()
        versions = client.search_model_versions(f"name='{MODEL_NAME}'")
        logger.info(f"[DEBUG] Raw model versions from MLflow: {list(versions)}")  # Debug log
        available_versions = []
        
        for version in versions:
            available_versions.append({
                "version": version.version,
                "status": version.status,
                "run_id": version.run_id,
                "current_stage": version.current_stage
            })
        
        # Sort by version number
        available_versions.sort(key=lambda x: int(x["version"]))
        logger.info(f"[DEBUG] Parsed available_versions: {available_versions}")  # Debug log
        return available_versions
    except Exception as e:
        logger.error(f"❌ Failed to get model versions: {str(e)}")
        return []

def switch_model_version(version: str):
    """Switch to a different model version"""
    global translator, current_model_version, MODEL_URI
    
    try:
        logger.info(f"🔄 Switching to model version {version}")
        current_model_version = version
        MODEL_URI = f"models:/{MODEL_NAME}/{version}"
        
        # Load the new model
        success = load_model()
        if success:
            logger.info(f"✅ Successfully switched to model version {version}")
            return True
        else:
            logger.error(f"❌ Failed to load model version {version}")
            return False
    except Exception as e:
        logger.error(f"❌ Error switching model version: {str(e)}")
        return False

def load_model():
    """Load the MLflow model at startup"""
    global translator
    try:
        logger.info(f"📥 Loading model from MLflow: {MODEL_URI}")
        translator = mlflow.transformers.load_model(MODEL_URI)
        logger.info("✅ Model loaded successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to load model: {str(e)}")
        logger.info("💡 Trying alternative approaches...")
        
        # Alternative 1: Try with run ID
        try:
            run_id = "73ac707ddd13440e918b5e25246d57c4"
            alt_uri = f"runs:/{run_id}/model"
            logger.info(f"📥 Trying with run ID: {alt_uri}")
            translator = mlflow.transformers.load_model(alt_uri)
            logger.info("✅ Model loaded with run ID!")
            return True
        except Exception as e2:
            logger.error(f"❌ Run ID approach failed: {str(e2)}")
        
        # Alternative 2: Try different model versions
        for version in ["1", "2", "3", "4", "5", "6"]:
            try:
                version_uri = f"models:/{MODEL_NAME}/{version}"
                logger.info(f"📥 Trying version {version}: {version_uri}")
                translator = mlflow.transformers.load_model(version_uri)
                logger.info(f"✅ Model loaded with version {version}!")
                return True
            except:
                continue
        
        logger.error("❌ All model loading attempts failed")
        return False

# Create FastAPI app
app = FastAPI(
    title="Luganda-English Translator",
    description="AI-powered translation service using MLflow models",
    version="1.0.0"
)

# Create directories if they don't exist
Path("templates").mkdir(exist_ok=True)
Path("static").mkdir(exist_ok=True)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Serve favicon.ico to prevent 404 errors in browsers ---
@app.get("/favicon.ico")
async def favicon():
    return FileResponse("static/favicon.ico")
# --- End favicon.ico route ---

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
    """Load model and test data when the server starts"""
    # Load model
    model_success = load_model()
    if not model_success:
        logger.warning("⚠️  Server started but model loading failed. Translation requests will fail.")
    
    # Load test data
    data_success = load_test_data()
    if not data_success:
        logger.warning("⚠️  Server started but test data loading failed. Expected translation lookups will fail.")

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
        
        # The exact method depends on your model type
        # Try different approaches based on common MLflow model formats
        
        # Approach 1: Direct call (for pipeline models)
        try:
            result = translator(request.text)
            if isinstance(result, list) and len(result) > 0:
                if isinstance(result[0], dict) and 'translation_text' in result[0]:
                    translation = result[0]['translation_text']
                else:
                    translation = str(result[0])
            else:
                translation = str(result)
        except Exception as e1:
            logger.warning(f"Approach 1 failed: {e1}")
            
            # Approach 2: Predict method
            try:
                result = translator.predict([request.text])
                translation = result[0] if isinstance(result, list) else str(result)
            except Exception as e2:
                logger.warning(f"Approach 2 failed: {e2}")
                
                # Approach 3: Transform method (for transformers)
                try:
                    result = translator.transform([request.text])
                    translation = result[0] if isinstance(result, list) else str(result)
                except Exception as e3:
                    logger.error(f"All translation approaches failed: {e1}, {e2}, {e3}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Translation failed. Model type might not be supported. Error: {str(e1)}"
                    )
        
        logger.info(f"✅ Translation successful: {translation[:50]}...")
        return {"translation": translation, "success": True}
        
    except HTTPException:
        raise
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
        "mlflow_uri": mlflow.get_tracking_uri(),
        "model_uri": MODEL_URI
    }

@app.get("/expected-translation/{source_text:path}")
async def get_expected_translation(source_text: str):
    """Get expected translation for a given source text"""
    if not test_data:
        raise HTTPException(
            status_code=503,
            detail="Test data not loaded. Please check server logs."
        )
    
    # Try exact match first
    if source_text in test_data:
        return {
            "source": source_text,
            "expected": test_data[source_text],
            "found": True
        }
    
    # Try case-insensitive match
    for key, value in test_data.items():
        if key.lower().strip() == source_text.lower().strip():
            return {
                "source": key,
                "expected": value,
                "found": True
            }
    
    # If no exact match, return the first few examples
    examples = list(test_data.items())[:5]
    return {
        "source": source_text,
        "expected": None,
        "found": False,
        "examples": examples
    }

@app.get("/test-examples")
async def get_test_examples():
    """Get all test examples for navigation"""
    if not test_data:
        raise HTTPException(
            status_code=503,
            detail="Test data not loaded. Please check server logs."
        )
    
    examples = []
    for source, target in test_data.items():
        examples.append({
            "source": source,
            "target": target
        })
    
    return {
        "total_examples": len(examples),
        "examples": examples
    }

@app.get("/model-versions")
async def get_model_versions():
    """Get available model versions"""
    try:
        versions = get_available_model_versions()
        return {
            "current_version": current_model_version,
            "available_versions": versions,
            "model_name": MODEL_NAME
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model versions: {str(e)}")

@app.post("/switch-model/{version}")
async def switch_model(version: str):
    """Switch to a different model version"""
    try:
        success = switch_model_version(version)
        if success:
            return {
                "success": True,
                "message": f"Successfully switched to model version {version}",
                "current_version": current_model_version
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to switch to model version {version}"
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error switching model version: {str(e)}"
        )

@app.get("/model-info")
async def model_info():
    """Get information about the loaded model"""
    if translator is None:
        return {"error": "Model not loaded"}
    
    try:
        # Try to get model metadata
        model_info = {
            "model_uri": MODEL_URI,
            "mlflow_uri": mlflow.get_tracking_uri(),
            "model_type": str(type(translator)),
            "loaded": True
        }
        
        # Try to get additional info if available
        if hasattr(translator, 'model'):
            model_info["model_class"] = str(type(translator.model))
        if hasattr(translator, 'tokenizer'):
            model_info["tokenizer_class"] = str(type(translator.tokenizer))
            
        return model_info
    except Exception as e:
        return {"error": f"Could not get model info: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Luganda-English Translation Server...")
    print(f"📡 MLflow URI: {mlflow.get_tracking_uri()}")
    print(f"🤖 Model URI: {MODEL_URI}")
    print("🌐 Server will be available at: http://localhost:8000")
    print("📱 Health check: http://localhost:8000/health")
    print("ℹ️  Model info: http://localhost:8000/model-info")
    
    uvicorn.run(
        "app:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )