#!/usr/bin/env python
import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_agents_platform.settings')
django.setup()

from image_agent.views import generate_image_description, get_image_info

def test_image_analysis():
    """Test the image analysis functionality"""
    image_path = 'test_image.png'
    
    if not os.path.exists(image_path):
        print("❌ Test image not found. Please create test_image.png first.")
        return False
    
    print("🧪 Testing image analysis functionality...")
    print("=" * 50)
    
    try:
        # Test image description generation
        print("📝 Generating image description...")
        description = generate_image_description(image_path)
        print(f"Description: {description}")
        print()
        
        # Test image info extraction
        print("📊 Extracting image information...")
        image_info = get_image_info(image_path)
        print(f"Image Info: {image_info}")
        print()
        
        # Check if we got meaningful results
        if description and "failed" not in description.lower():
            print("✅ Image analysis is working correctly!")
            return True
        else:
            print("❌ Image analysis returned an error or empty result")
            return False
            
    except Exception as e:
        print(f"❌ Error during image analysis: {str(e)}")
        return False

if __name__ == "__main__":
    test_image_analysis()
