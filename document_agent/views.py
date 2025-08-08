from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
import os
import tempfile
import requests
from urllib.parse import urlparse
import re

# Optional imports for document processing
try:
    import PyPDF2
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

@login_required
def document_home(request):
    return render(request, 'document_agent/home.html')

@login_required
@csrf_exempt
def summarize_content(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            source_type = data.get('source_type')
            content_input = data.get('content')
            
            if not source_type or not content_input:
                return JsonResponse({'error': 'Missing source_type or content'}, status=400)
            
            # Extract text based on source type
            if source_type == 'URL':
                extracted_text = extract_text_from_url(content_input)
            elif source_type == 'PDF':
                # Handle base64 PDF data
                extracted_text = extract_text_from_pdf_data(content_input)
            elif source_type == 'DOCX':
                # Handle base64 DOCX data
                extracted_text = extract_text_from_docx_data(content_input)
            else:
                return JsonResponse({'error': 'Unsupported source type'}, status=400)
            
            if not extracted_text:
                return JsonResponse({'error': 'Could not extract text from source'}, status=400)
            
            # Generate summary
            summary = generate_summary(extracted_text)
            
            response_data = {
                "source_type": source_type,
                "summary": summary,
                "extracted_text_length": len(extracted_text)
            }
            
            return JsonResponse(response_data)
            
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Processing failed: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

@login_required
@csrf_exempt
def upload_document(request):
    if request.method == 'POST':
        try:
            # Get uploaded document file
            document_file = request.FILES.get('document_file')
            if not document_file:
                return JsonResponse({'error': 'No document file provided'}, status=400)
            
            # Determine file type
            file_extension = os.path.splitext(document_file.name)[1].lower()
            
            if file_extension == '.pdf':
                source_type = 'PDF'
                extracted_text = extract_text_from_pdf_file(document_file)
            elif file_extension == '.docx':
                source_type = 'DOCX'
                extracted_text = extract_text_from_docx_file(document_file)
            else:
                return JsonResponse({'error': 'Unsupported file format. Please use PDF or DOCX.'}, status=400)
            
            if not extracted_text:
                return JsonResponse({'error': 'Could not extract text from document'}, status=400)
            
            # Generate summary
            summary = generate_summary(extracted_text)
            
            response_data = {
                "source_type": source_type,
                "summary": summary,
                "filename": document_file.name,
                "extracted_text_length": len(extracted_text)
            }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({'error': f'Processing failed: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def extract_text_from_url(url):
    """Extract text content from a URL"""
    try:
        # Validate URL
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            raise ValueError("Invalid URL format")
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Fetch content
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        if BS4_AVAILABLE:
            # Parse HTML and extract text
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
        else:
            # Fallback: basic text extraction
            return response.text
        
    except Exception as e:
        raise Exception(f"Failed to extract text from URL: {str(e)}")

def extract_text_from_pdf_file(pdf_file):
    """Extract text from uploaded PDF file"""
    try:
        if PDF_AVAILABLE:
            # Try PyMuPDF first (better text extraction)
            try:
                # Save to temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
                    for chunk in pdf_file.chunks():
                        temp_file.write(chunk)
                    temp_file_path = temp_file.name
                
                try:
                    doc = fitz.open(temp_file_path)
                    text = ""
                    for page in doc:
                        text += page.get_text()
                    doc.close()
                    return text
                finally:
                    os.unlink(temp_file_path)
                    
            except:
                # Fallback to PyPDF2
                pdf_file.seek(0)  # Reset file pointer
                reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
                return text
        else:
            raise Exception("PDF processing libraries not available. Install PyMuPDF or PyPDF2.")
            
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")

def extract_text_from_docx_file(docx_file):
    """Extract text from uploaded DOCX file"""
    try:
        if DOCX_AVAILABLE:
            doc = Document(docx_file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        else:
            raise Exception("DOCX processing library not available. Install python-docx.")
            
    except Exception as e:
        raise Exception(f"Failed to extract text from DOCX: {str(e)}")

def extract_text_from_pdf_data(pdf_data):
    """Extract text from base64 PDF data"""
    try:
        import base64
        pdf_bytes = base64.b64decode(pdf_data)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_file.write(pdf_bytes)
            temp_file_path = temp_file.name
        
        try:
            if PDF_AVAILABLE:
                doc = fitz.open(temp_file_path)
                text = ""
                for page in doc:
                    text += page.get_text()
                doc.close()
                return text
            else:
                raise Exception("PDF processing libraries not available.")
        finally:
            os.unlink(temp_file_path)
            
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF data: {str(e)}")

def extract_text_from_docx_data(docx_data):
    """Extract text from base64 DOCX data"""
    try:
        import base64
        import io
        
        docx_bytes = base64.b64decode(docx_data)
        
        if DOCX_AVAILABLE:
            doc = Document(io.BytesIO(docx_bytes))
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        else:
            raise Exception("DOCX processing library not available.")
            
    except Exception as e:
        raise Exception(f"Failed to extract text from DOCX data: {str(e)}")

def generate_summary(text):
    """Generate a concise summary of the extracted text"""
    try:
        if GEMINI_AVAILABLE and hasattr(settings, 'GEMINI_API_KEY') and settings.GEMINI_API_KEY:
            # Use GEMINI for intelligent summarization
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # Truncate text if too long (GEMINI has token limits)
            max_chars = 12000  # Roughly 3000 tokens
            if len(text) > max_chars:
                text = text[:max_chars] + "..."
            
            prompt = f"Please provide a comprehensive summary of the following content, highlighting the main points and key topics:\n\n{text}"
            
            response = model.generate_content(prompt)
            
            # Check if response has text
            if hasattr(response, 'text') and response.text:
                return response.text
            elif hasattr(response, 'candidates') and response.candidates:
                # Try to get text from candidates
                for candidate in response.candidates:
                    if hasattr(candidate, 'content') and candidate.content:
                        if hasattr(candidate.content, 'parts') and candidate.content.parts:
                            for part in candidate.content.parts:
                                if hasattr(part, 'text') and part.text:
                                    return part.text
            
            # If we get here, Gemini didn't return usable text
            return create_basic_summary(text)
        else:
            # Fallback: Basic extractive summarization
            return create_basic_summary(text)
        
    except Exception as e:
        # Log the error and return basic summary as fallback
        print(f"Gemini API error: {str(e)}")
        return create_basic_summary(text)

def create_basic_summary(text):
    """Create a basic summary using simple text processing"""
    try:
        # Clean and split text into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
        
        if not sentences:
            return "No meaningful content found to summarize."
        
        # Take first few sentences and last few sentences for basic summary
        if len(sentences) <= 5:
            summary_sentences = sentences
        else:
            # Take first 3 and last 2 sentences
            summary_sentences = sentences[:3] + sentences[-2:]
        
        summary = '. '.join(summary_sentences)
        
        # Ensure it ends with proper punctuation
        if not summary.endswith(('.', '!', '?')):
            summary += '.'
        
        return summary
        
    except Exception as e:
        return f"Basic summarization failed: {str(e)}"
