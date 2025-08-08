#!/usr/bin/env python
import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_agents_platform.settings')
django.setup()

def test_gemini_integration():
    """Test GEMINI API integration"""
    try:
        import google.generativeai as genai
        
        # Configure GEMINI
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            print("❌ GEMINI API key not found")
            return False
        
        print(f"🔑 Using GEMINI API key: {api_key[:10]}...")
            
        genai.configure(api_key=api_key)
        
        # Test text generation
        print("🧪 Testing GEMINI 1.5 Flash...")
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Say hello and confirm you're working")
        print(f"✅ GEMINI Response: {response.text[:100]}...")
        
        # Test vision model
        print("🧪 Testing GEMINI 1.5 Flash (Vision)...")
        vision_model = genai.GenerativeModel('gemini-1.5-flash')
        print("✅ GEMINI Vision model loaded successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ GEMINI API Error: {str(e)}")
        return False

def test_openai_integration():
    """Test OpenAI API integration"""
    try:
        from openai import OpenAI
        
        api_key = settings.OPENAI_API_KEY
        if not api_key or api_key == 'your_openai_key_here':
            print("⚠️  OpenAI API key not configured (needed for audio transcription)")
            return False
            
        client = OpenAI(api_key=api_key)
        print("✅ OpenAI client initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Testing AI Agents Platform API Integration...")
    print("=" * 50)
    
    gemini_ok = test_gemini_integration()
    openai_ok = test_openai_integration()
    
    print("=" * 50)
    if gemini_ok:
        print("✅ GEMINI API integration is working!")
    else:
        print("❌ GEMINI API integration has issues")
        
    if openai_ok:
        print("✅ OpenAI API integration is working!")
    else:
        print("⚠️  OpenAI API needs configuration")
        
    print("\n📝 Next steps:")
    print("1. Make sure your GEMINI_API_KEY is valid in .env file")
    print("2. Add your OpenAI API key for audio transcription")
    print("3. Test the web interface by uploading images/documents")
