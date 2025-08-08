#!/usr/bin/env python
import os
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_agents_platform.settings')
django.setup()

from document_agent.views import generate_summary

def test_document_summarization():
    """Test the document summarization functionality"""
    
    # Create a test text
    test_text = """
    Artificial Intelligence (AI) is a rapidly evolving field that encompasses machine learning, 
    natural language processing, computer vision, and robotics. AI systems are designed to 
    perform tasks that typically require human intelligence, such as visual perception, 
    speech recognition, decision-making, and language translation.
    
    Machine learning, a subset of AI, enables computers to learn and improve from experience 
    without being explicitly programmed. Deep learning, which uses neural networks with 
    multiple layers, has revolutionized many AI applications including image recognition, 
    natural language understanding, and autonomous driving.
    
    The applications of AI are vast and growing, spanning healthcare, finance, transportation, 
    entertainment, and many other industries. However, the development of AI also raises 
    important ethical considerations regarding privacy, bias, job displacement, and the 
    need for responsible AI development practices.
    """
    
    print("🧪 Testing document summarization functionality...")
    print("=" * 60)
    print(f"Original text length: {len(test_text)} characters")
    print()
    
    try:
        # Test summary generation
        print("📝 Generating summary...")
        summary = generate_summary(test_text)
        print(f"Summary: {summary}")
        print()
        print(f"Summary length: {len(summary)} characters")
        
        # Check if we got meaningful results
        if summary and "failed" not in summary.lower():
            print("✅ Document summarization is working correctly!")
            return True
        else:
            print("❌ Document summarization returned an error or empty result")
            return False
            
    except Exception as e:
        print(f"❌ Error during document summarization: {str(e)}")
        return False

if __name__ == "__main__":
    test_document_summarization()
