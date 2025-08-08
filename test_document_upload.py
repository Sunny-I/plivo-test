#!/usr/bin/env python
import os
import django
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
import tempfile

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_agents_platform.settings')
django.setup()

from document_agent.views import extract_text_from_pdf_file, generate_summary

def create_simple_pdf():
    """Create a simple PDF using PyMuPDF"""
    try:
        import fitz  # PyMuPDF
        
        # Create a new PDF document
        doc = fitz.open()
        page = doc.new_page()
        
        # Add text to the page
        text = """Test Document for AI Summarization

This is a test document created to verify the document summarization functionality.
The document contains information about artificial intelligence and machine learning.

Artificial Intelligence (AI) represents one of the most significant technological
advancements of our time. It encompasses various subfields including machine learning,
natural language processing, computer vision, and robotics.

Machine learning algorithms enable computers to learn patterns from data without
explicit programming. Deep learning, using neural networks, has revolutionized
applications in image recognition, speech processing, and autonomous systems.

The applications of AI span across healthcare, finance, transportation, and
entertainment industries, transforming how we work and live."""
        
        # Insert text
        page.insert_text((72, 72), text, fontsize=12)
        
        # Save the PDF
        filename = "test_document.pdf"
        doc.save(filename)
        doc.close()
        
        print(f"✅ Test PDF created: {filename}")
        return filename
        
    except ImportError:
        print("❌ PyMuPDF not available")
        return None
    except Exception as e:
        print(f"❌ Error creating PDF: {str(e)}")
        return None

def test_pdf_processing():
    """Test PDF text extraction and summarization"""
    
    print("🧪 Testing PDF document processing...")
    print("=" * 50)
    
    # Create test PDF
    pdf_filename = create_simple_pdf()
    if not pdf_filename:
        print("❌ Could not create test PDF")
        return False
    
    try:
        # Test PDF text extraction
        print("📄 Testing PDF text extraction...")
        with open(pdf_filename, 'rb') as pdf_file:
            # Create a Django uploaded file object
            uploaded_file = SimpleUploadedFile(
                name=pdf_filename,
                content=pdf_file.read(),
                content_type='application/pdf'
            )
            
            # Extract text
            extracted_text = extract_text_from_pdf_file(uploaded_file)
            print(f"Extracted text length: {len(extracted_text)} characters")
            print(f"First 200 characters: {extracted_text[:200]}...")
            print()
            
            if not extracted_text:
                print("❌ No text extracted from PDF")
                return False
            
            # Test summarization
            print("📝 Testing summarization...")
            summary = generate_summary(extracted_text)
            print(f"Summary: {summary}")
            print()
            
            if summary and "failed" not in summary.lower():
                print("✅ PDF processing and summarization working correctly!")
                return True
            else:
                print("❌ Summarization failed")
                return False
                
    except Exception as e:
        print(f"❌ Error during PDF processing: {str(e)}")
        return False
    finally:
        # Clean up
        if os.path.exists(pdf_filename):
            os.unlink(pdf_filename)

if __name__ == "__main__":
    test_pdf_processing()
