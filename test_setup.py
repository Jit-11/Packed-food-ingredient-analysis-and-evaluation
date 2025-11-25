"""
Test script to verify the setup of the Packaged Food Quality Checker application.
Run this script to check if all dependencies and configurations are working.
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing package imports...")
    
    try:
        import streamlit
        print(f"✅ Streamlit: {streamlit.__version__}")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import pytesseract
        print("✅ pytesseract imported successfully")
    except ImportError as e:
        print(f"❌ pytesseract import failed: {e}")
        return False
    
    try:
        from PIL import Image
        print("✅ Pillow (PIL) imported successfully")
    except ImportError as e:
        print(f"❌ Pillow import failed: {e}")
        return False
    
    try:
        import openai
        print("✅ OpenAI imported successfully")
    except ImportError as e:
        print(f"❌ OpenAI import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv imported successfully")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    return True

def test_tesseract():
    """Test if Tesseract OCR is accessible"""
    print("\n🔍 Testing Tesseract OCR...")
    
    try:
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract version: {version}")
        return True
    except Exception as e:
        print(f"❌ Tesseract not accessible: {e}")
        print("💡 Make sure Tesseract is installed and in your PATH")
        print("💡 Or update the path in config.py")
        return False

def test_openai_config():
    """Test OpenAI configuration"""
    print("\n🔍 Testing OpenAI configuration...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            print("✅ OpenAI API key found")
            # Check if it's not the placeholder
            if api_key != "your_openai_api_key_here":
                print("✅ API key appears to be configured")
                return True
            else:
                print("⚠️ API key is still the placeholder value")
                print("💡 Please update your .env file with your actual API key")
                return False
        else:
            print("❌ OpenAI API key not found")
            print("💡 Please create a .env file with your OPENAI_API_KEY")
            return False
    except Exception as e:
        print(f"❌ Error checking OpenAI config: {e}")
        return False

def test_project_files():
    """Test if all project files exist"""
    print("\n🔍 Testing project files...")
    
    required_files = [
        "app.py",
        "config.py", 
        "utils.py",
        "requirements.txt",
        "README.md"
    ]
    
    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} missing")
            all_exist = False
    
    return all_exist

def test_config_import():
    """Test if configuration can be imported"""
    print("\n🔍 Testing configuration import...")
    
    try:
        from config import (
            OPENAI_API_KEY, OPENAI_MODEL, MAX_TOKENS,
            PAGE_TITLE, SUPPORTED_FORMATS
        )
        print("✅ Configuration imported successfully")
        print(f"   - Page title: {PAGE_TITLE}")
        print(f"   - OpenAI model: {OPENAI_MODEL}")
        print(f"   - Max tokens: {MAX_TOKENS}")
        print(f"   - Supported formats: {SUPPORTED_FORMATS}")
        return True
    except Exception as e:
        print(f"❌ Configuration import failed: {e}")
        return False

def test_utils_import():
    """Test if utility functions can be imported"""
    print("\n🔍 Testing utility functions import...")
    
    try:
        from utils import (
            extract_text_from_image, analyze_ingredients_with_llm,
            get_health_score_color, get_consumption_level_color
        )
        print("✅ Utility functions imported successfully")
        return True
    except Exception as e:
        print(f"❌ Utility functions import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Packaged Food Quality Checker - Setup Test")
    print("=" * 50)
    
    tests = [
        ("Package Imports", test_imports),
        ("Project Files", test_project_files),
        ("Configuration", test_config_import),
        ("Utility Functions", test_utils_import),
        ("Tesseract OCR", test_tesseract),
        ("OpenAI Config", test_openai_config)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your setup is ready.")
        print("💡 Run 'streamlit run app.py' to start the application.")
    else:
        print(f"\n⚠️ {total - passed} test(s) failed. Please fix the issues above.")
        print("💡 Check the README.md for troubleshooting tips.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
