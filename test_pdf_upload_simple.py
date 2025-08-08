#!/usr/bin/env python
"""
Simple test to check PDF upload functionality using requests
"""
import requests
import os
import tempfile

def create_simple_test_pdf():
    """Create a simple test PDF with text content"""
    try:
        import fitz  # PyMuPDF
        
        # Create a new PDF document
        doc = fitz.open()
        page = doc.new_page()
        
        # Add text to the page
        text = """Test Document for PDF Upload

This is a test document to verify PDF upload and summarization functionality.

Artificial Intelligence (AI) has revolutionized many industries through machine learning,
natural language processing, and computer vision technologies. These advancements enable
computers to perform tasks that traditionally required human intelligence.

Machine learning algorithms can analyze vast amounts of data to identify patterns and
make predictions. Deep learning, using neural networks, has particularly excelled in
image recognition, speech processing, and language understanding tasks.

The applications of AI span across healthcare, finance, transportation, and entertainment.
As AI continues to evolve, it promises to transform how we work and live."""
        
        # Insert text
        page.insert_text((72, 72), text, fontsize=12)
        
        # Save the PDF
        filename = "test_upload.pdf"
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

def test_pdf_upload_with_requests():
    """Test PDF upload using requests library"""
    
    print("🧪 Testing PDF upload with requests...")
    print("=" * 60)
    
    # Create test PDF
    pdf_filename = create_simple_test_pdf()
    if not pdf_filename:
        print("❌ Could not create test PDF")
        return False
    
    try:
        # Start a session to handle cookies
        session = requests.Session()
        
        # First, login to get session
        login_url = "http://127.0.0.1:8001/auth/login/"
        
        # Get login page to get CSRF token
        login_page = session.get(login_url)
        if login_page.status_code != 200:
            print(f"❌ Could not access login page: {login_page.status_code}")
            return False
        
        # Extract CSRF token
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(login_page.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        if not csrf_token:
            print("❌ Could not find CSRF token")
            return False
        
        csrf_value = csrf_token.get('value')
        print(f"✅ Got CSRF token: {csrf_value[:20]}...")
        
        # Login
        login_data = {
            'username': 'admin',
            'password': 'admin123',
            'csrfmiddlewaretoken': csrf_value
        }
        
        login_response = session.post(login_url, data=login_data)
        if login_response.status_code not in [200, 302]:
            print(f"❌ Login failed: {login_response.status_code}")
            return False
        
        print("✅ Successfully logged in")
        
        # Now test PDF upload
        upload_url = "http://127.0.0.1:8001/document/upload/"
        
        # Get upload page to get CSRF token for upload
        upload_page = session.get("http://127.0.0.1:8001/document/")
        if upload_page.status_code != 200:
            print(f"❌ Could not access document page: {upload_page.status_code}")
            return False
        
        # Extract new CSRF token
        soup = BeautifulSoup(upload_page.content, 'html.parser')
        csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        if csrf_token:
            csrf_value = csrf_token.get('value')
        
        # Upload PDF
        with open(pdf_filename, 'rb') as pdf_file:
            files = {
                'document_file': (pdf_filename, pdf_file, 'application/pdf')
            }
            data = {
                'csrfmiddlewaretoken': csrf_value
            }
            
            print("📤 Uploading PDF...")
            upload_response = session.post(upload_url, files=files, data=data)
            
            print(f"Response status: {upload_response.status_code}")
            print(f"Response headers: {dict(upload_response.headers)}")
            
            if upload_response.status_code == 200:
                try:
                    response_data = upload_response.json()
                    print("✅ Upload successful!")
                    print(f"Source Type: {response_data.get('source_type', 'N/A')}")
                    print(f"Filename: {response_data.get('filename', 'N/A')}")
                    print(f"Text Length: {response_data.get('extracted_text_length', 'N/A')}")
                    
                    summary = response_data.get('summary', '')
                    if summary:
                        print(f"Summary (first 300 chars): {summary[:300]}...")
                        print("✅ PDF upload and summarization working correctly!")
                        return True
                    else:
                        print("❌ No summary returned")
                        print(f"Full response: {response_data}")
                        return False
                        
                except Exception as e:
                    print(f"❌ Error parsing JSON response: {str(e)}")
                    print(f"Raw response: {upload_response.text[:500]}...")
                    return False
            else:
                print(f"❌ Upload failed with status {upload_response.status_code}")
                print(f"Response: {upload_response.text[:500]}...")
                return False
                
    except Exception as e:
        print(f"❌ Error during PDF upload test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Clean up
        if os.path.exists(pdf_filename):
            os.unlink(pdf_filename)
            print(f"🧹 Cleaned up {pdf_filename}")

if __name__ == "__main__":
    test_pdf_upload_with_requests()
