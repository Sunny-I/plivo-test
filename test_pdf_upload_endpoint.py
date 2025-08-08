#!/usr/bin/env python
import os
import django
import requests
from django.conf import settings
from django.test import Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
import tempfile

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_agents_platform.settings')
django.setup()

def create_test_pdf():
    """Create a simple PDF using PyMuPDF"""
    try:
        import fitz  # PyMuPDF
        
        # Create a new PDF document
        doc = fitz.open()
        page = doc.new_page()
        
        # Add text to the page
        text = """Test Document for PDF Upload

This is a comprehensive test document to verify PDF upload and summarization functionality.
The document contains multiple paragraphs with meaningful content for AI analysis.

Artificial Intelligence (AI) has revolutionized many industries through machine learning,
natural language processing, and computer vision technologies. These advancements enable
computers to perform tasks that traditionally required human intelligence.

Machine learning algorithms can analyze vast amounts of data to identify patterns and
make predictions. Deep learning, using neural networks, has particularly excelled in
image recognition, speech processing, and language understanding tasks.

The applications of AI span across healthcare for medical diagnosis, finance for fraud
detection, transportation for autonomous vehicles, and entertainment for recommendation
systems. As AI continues to evolve, it promises to transform how we work and live."""
        
        # Insert text
        page.insert_text((72, 72), text, fontsize=12)
        
        # Save the PDF
        filename = "comprehensive_test.pdf"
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

def test_pdf_upload_endpoint():
    """Test the PDF upload endpoint directly"""
    
    print("🧪 Testing PDF upload endpoint...")
    print("=" * 60)
    
    # Create test PDF
    pdf_filename = create_test_pdf()
    if not pdf_filename:
        print("❌ Could not create test PDF")
        return False
    
    try:
        # Create Django test client
        client = Client()
        
        # Create or get test user
        try:
            user = User.objects.get(username='admin')
        except User.DoesNotExist:
            user = User.objects.create_user(username='admin', password='admin123')
        
        # Login
        login_success = client.login(username='admin', password='admin123')
        if not login_success:
            print("❌ Failed to login")
            return False
        
        print("✅ Successfully logged in")
        
        # Prepare file upload
        with open(pdf_filename, 'rb') as pdf_file:
            uploaded_file = SimpleUploadedFile(
                name=pdf_filename,
                content=pdf_file.read(),
                content_type='application/pdf'
            )
            
            # Make POST request to upload endpoint
            print("📤 Uploading PDF to /document/upload/...")
            response = client.post('/document/upload/', {
                'document_file': uploaded_file
            })
            
            print(f"Response status: {response.status_code}")
            print(f"Response headers: {dict(response.items())}")
            
            if response.status_code == 200:
                try:
                    response_data = response.json()
                    print("✅ Upload successful!")
                    print(f"Source Type: {response_data.get('source_type', 'N/A')}")
                    print(f"Filename: {response_data.get('filename', 'N/A')}")
                    print(f"Text Length: {response_data.get('extracted_text_length', 'N/A')}")
                    print(f"Summary: {response_data.get('summary', 'N/A')[:200]}...")
                    
                    if response_data.get('summary'):
                        print("✅ PDF upload and summarization working correctly!")
                        return True
                    else:
                        print("❌ No summary returned")
                        return False
                        
                except Exception as e:
                    print(f"❌ Error parsing response: {str(e)}")
                    print(f"Raw response: {response.content}")
                    return False
            else:
                print(f"❌ Upload failed with status {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error: {error_data}")
                except:
                    print(f"Raw response: {response.content}")
                return False
                
    except Exception as e:
        print(f"❌ Error during PDF upload test: {str(e)}")
        return False
    finally:
        # Clean up
        if os.path.exists(pdf_filename):
            os.unlink(pdf_filename)

if __name__ == "__main__":
    test_pdf_upload_endpoint()
