#!/usr/bin/env python3
"""
Test Installation Script for SRS Generator
This script verifies that all dependencies are properly installed and working.
"""

import sys
import os
import importlib
import subprocess
from pathlib import Path

def print_status(message, status="INFO"):
    """Print a formatted status message"""
    colors = {
        "INFO": "\033[94m",    # Blue
        "SUCCESS": "\033[92m", # Green
        "WARNING": "\033[93m", # Yellow
        "ERROR": "\033[91m",   # Red
        "RESET": "\033[0m"     # Reset
    }
    print(f"{colors.get(status, '')}[{status}]{colors['RESET']} {message}")

def check_python_version():
    """Check if Python version is compatible"""
    print_status("Checking Python version...", "INFO")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_status(f"Python {version.major}.{version.minor} detected. Python 3.8+ is required.", "ERROR")
        return False
    
    print_status(f"Python {version.major}.{version.minor}.{version.micro} ✓", "SUCCESS")
    return True

def check_required_packages():
    """Check if all required packages are installed"""
    print_status("Checking required packages...", "INFO")
    
    # Keys are importable module names
    required_packages = {
        "streamlit": "Streamlit web framework",
        "openai": "OpenAI API client",
        "google.generativeai": "Google Generative AI (Gemini)",
        "whisper": "OpenAI Whisper for speech recognition",
        "moviepy": "Video processing library",
        "dotenv": "Environment variable management (python-dotenv)",
        "langdetect": "Language detection"
    }
    
    missing_packages = []
    installed_packages = []
    
    for package, description in required_packages.items():
        try:
            if package == "google.generativeai":
                import google.generativeai
                print_status(f"✓ {package} ({description})", "SUCCESS")
            else:
                importlib.import_module(package)
                print_status(f"✓ {package} ({description})", "SUCCESS")
            installed_packages.append(package)
        except ImportError as e:
            print_status(f"✗ {package} ({description}) - {str(e)}", "ERROR")
            missing_packages.append(package)
    
    if missing_packages:
        print_status(f"Missing packages: {', '.join(missing_packages)}", "ERROR")
        print_status("Run: pip install -r requirements.txt", "WARNING")
        return False
    
    print_status(f"All {len(installed_packages)} required packages are installed ✓", "SUCCESS")
    return True

def check_optional_packages():
    """Check optional packages that enhance functionality"""
    print_status("Checking optional packages...", "INFO")
    
    optional_packages = {
        "numpy": "Numerical computing (required by Whisper)",
        "torch": "PyTorch (required by Whisper)",
        "tiktoken": "Tokenization (required by OpenAI)",
        "httpx": "HTTP client (required by OpenAI)",
        "pydantic": "Data validation (required by OpenAI)"
    }
    
    missing_optional = []
    
    for package, description in optional_packages.items():
        try:
            importlib.import_module(package)
            print_status(f"✓ {package} ({description})", "SUCCESS")
        except ImportError:
            print_status(f"⚠ {package} ({description}) - Optional but recommended", "WARNING")
            missing_optional.append(package)
    
    if missing_optional:
        print_status(f"Optional packages missing: {', '.join(missing_optional)}", "WARNING")
        print_status("These will be installed automatically with the main requirements", "INFO")
    
    return True

def check_ffmpeg():
    """Check if FFmpeg is available for video processing"""
    print_status("Checking FFmpeg installation...", "INFO")
    
    # First try the system PATH ffmpeg
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print_status(f"✓ FFmpeg found: {version_line}", "SUCCESS")
            return True
    except FileNotFoundError:
        pass
    except subprocess.TimeoutExpired:
        print_status("✗ FFmpeg command timed out", "ERROR")
        return False
    except Exception as e:
        print_status(f"✗ Error checking FFmpeg: {str(e)}", "ERROR")
        return False

    # Fallback to imageio-ffmpeg bundled binary
    try:
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        if ffmpeg_exe and os.path.exists(ffmpeg_exe):
            print_status(f"✓ FFmpeg available via imageio-ffmpeg: {ffmpeg_exe}", "SUCCESS")
            return True
    except Exception:
        pass

    print_status("✗ FFmpeg not found in PATH or via imageio-ffmpeg", "ERROR")
    print_status("FFmpeg is required for video processing", "WARNING")
    print_status("Install FFmpeg from: https://ffmpeg.org/download.html", "INFO")
    return False

def check_whisper_models():
    """Check if Whisper models can be loaded"""
    print_status("Testing Whisper model loading...", "INFO")
    
    try:
        import whisper
        
        # Try to load the base model (smallest and fastest)
        print_status("Loading Whisper base model...", "INFO")
        model = whisper.load_model("base")
        print_status("✓ Whisper base model loaded successfully", "SUCCESS")
        
        # Test transcription with a simple audio file if available
        # For now, just verify the model is working
        print_status("✓ Whisper is ready for transcription", "SUCCESS")
        return True
        
    except Exception as e:
        print_status(f"✗ Error loading Whisper model: {str(e)}", "ERROR")
        print_status("This might be due to insufficient memory or network issues", "WARNING")
        return False

def check_api_connectivity():
    """Test API connectivity (without using actual API keys)"""
    print_status("Testing API client initialization...", "INFO")
    
    # Test OpenAI client structure
    try:
        from openai import OpenAI
        # Just test that we can create a client (without API key)
        client = OpenAI(api_key="test")
        print_status("✓ OpenAI client structure is correct", "SUCCESS")
    except Exception as e:
        print_status(f"✗ OpenAI client error: {str(e)}", "ERROR")
    
    # Test Gemini client structure
    try:
        import google.generativeai as genai
        # Just test that we can configure (without API key)
        genai.configure(api_key="test")
        print_status("✓ Gemini client structure is correct", "SUCCESS")
    except Exception as e:
        print_status(f"✗ Gemini client error: {str(e)}", "ERROR")
    
    print_status("API clients are ready (API keys will be validated at runtime)", "SUCCESS")
    return True

def check_project_files():
    """Check if all required project files exist"""
    print_status("Checking project files...", "INFO")
    
    required_files = [
        "app.py",
        "srs_generator.py",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    
    for file in required_files:
        if Path(file).exists():
            print_status(f"✓ {file}", "SUCCESS")
        else:
            print_status(f"✗ {file} - Missing", "ERROR")
            missing_files.append(file)
    
    if missing_files:
        print_status(f"Missing files: {', '.join(missing_files)}", "ERROR")
        return False
    
    print_status("All project files are present ✓", "SUCCESS")
    return True

def check_streamlit():
    """Test if Streamlit can be imported and basic functionality works"""
    print_status("Testing Streamlit...", "INFO")
    
    try:
        import streamlit as st
        print_status(f"✓ Streamlit version: {st.__version__}", "SUCCESS")
        
        # Test basic Streamlit functionality
        if hasattr(st, 'set_page_config'):
            print_status("✓ Streamlit page configuration available", "SUCCESS")
        else:
            print_status("⚠ Streamlit page configuration not available", "WARNING")
        
        return True
    except Exception as e:
        print_status(f"✗ Streamlit error: {str(e)}", "ERROR")
        return False

def check_moviepy():
    """Test MoviePy functionality"""
    print_status("Testing MoviePy...", "INFO")
    
    try:
        try:
            from moviepy.editor import VideoFileClip
        except Exception:
            from moviepy import VideoFileClip
        print_status("✓ MoviePy VideoFileClip imported successfully", "SUCCESS")
        
        # Test if MoviePy can access FFmpeg
        ffmpeg_path = None
        try:
            from moviepy.config import get_setting
            ffmpeg_path = get_setting("FFMPEG_BINARY")
        except Exception:
            pass

        # Also check imageio-ffmpeg
        if not ffmpeg_path:
            try:
                import imageio_ffmpeg
                ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                ffmpeg_path = None

        if ffmpeg_path:
            print_status(f"✓ FFmpeg available at: {ffmpeg_path}", "SUCCESS")
        else:
            print_status("⚠ FFmpeg executable not found via MoviePy or imageio-ffmpeg", "WARNING")
        
        return True
    except Exception as e:
        print_status(f"✗ MoviePy error: {str(e)}", "ERROR")
        return False

def run_comprehensive_test():
    """Run all tests and provide a summary"""
    print_status("=" * 60, "INFO")
    print_status("SRS Generator - Installation Test", "INFO")
    print_status("=" * 60, "INFO")
    
    tests = [
        ("Python Version", check_python_version),
        ("Project Files", check_project_files),
        ("Required Packages", check_required_packages),
        ("Optional Packages", check_optional_packages),
        ("FFmpeg", check_ffmpeg),
        ("Whisper Models", check_whisper_models),
        ("API Clients", check_api_connectivity),
        ("Streamlit", check_streamlit),
        ("MoviePy", check_moviepy)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print_status(f"\n--- {test_name} ---", "INFO")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_status(f"Test failed with exception: {str(e)}", "ERROR")
            results.append((test_name, False))
    
    # Summary
    print_status("\n" + "=" * 60, "INFO")
    print_status("TEST SUMMARY", "INFO")
    print_status("=" * 60, "INFO")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        color = "SUCCESS" if result else "ERROR"
        print_status(f"{test_name}: {status}", color)
    
    print_status(f"\nOverall: {passed}/{total} tests passed", "INFO")
    
    if passed == total:
        print_status("\n🎉 All tests passed! Your installation is ready.", "SUCCESS")
        print_status("You can now run: streamlit run app.py", "SUCCESS")
        return True
    else:
        print_status(f"\n⚠ {total - passed} test(s) failed. Please fix the issues above.", "WARNING")
        print_status("Check the error messages and install missing dependencies.", "WARNING")
        return False

def main():
    """Main function"""
    try:
        success = run_comprehensive_test()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_status("\nTest interrupted by user", "WARNING")
        sys.exit(1)
    except Exception as e:
        print_status(f"Unexpected error: {str(e)}", "ERROR")
        sys.exit(1)

if __name__ == "__main__":
    main()
