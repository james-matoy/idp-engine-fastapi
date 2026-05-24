import logging
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Configure logging for backend monitoring
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- 1. Modular Extraction Logic ---

def extract_text_from_image(image_path: str, lang: str = "eng") -> str:
    """Extracts text from a single image file."""
    try:
        return pytesseract.image_to_string(Image.open(image_path), lang=lang).strip()
    except Exception as e:
        logger.error(f"Failed to process image {image_path}: {e}")
        raise RuntimeError(f"OCR Image processing failed: {str(e)}")

def extract_text_from_pdf(pdf_path: str, lang: str = "eng") -> str:
    """Converts PDF to images and extracts text page by page."""
    try:
        # 300 DPI is standard for high-accuracy OCR
        images = convert_from_path(pdf_path, 300)
        return "\n".join([pytesseract.image_to_string(img, lang=lang) for img in images])
    except Exception as e:
        logger.error(f"Failed to process PDF {pdf_path}: {e}")
        # Note: If this fails in Docker, ensure poppler-utils is installed
        raise RuntimeError(f"PDF OCR processing failed: {str(e)}")

# --- 2. Pipeline Orchestrator ---

def process_file_for_rag(file_path: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Orchestrates the pipeline: 
    1. Detects file type
    2. Performs OCR
    3. Splits text into manageable chunks for Gemini embeddings
    """
    logger.info(f"Starting OCR pipeline for: {file_path}")
    
    # Determine extraction strategy
    if file_path.lower().endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
    else:
        text = extract_text_from_image(file_path)
    
    # Apply chunking
    # 1000 chars ~ 250-300 tokens, which fits well within most embedding models
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
    chunks = splitter.split_text(text)
    
    logger.info(f"Pipeline complete. Generated {len(chunks)} chunks.")
    return chunks