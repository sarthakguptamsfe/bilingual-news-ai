#!/usr/bin/env python3
"""
Verification script for Bilingual News AI setup.
Run this to check if all APIs are configured correctly.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def print_header(text):
    print("\n" + "=" * 50)
    print(text)
    print("=" * 50)

def print_status(name, status, message=""):
    symbol = "✅" if status else "❌"
    print(f"{symbol} {name}: {message}")

def check_anthropic():
    """Check Anthropic Claude API."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")

    if not api_key:
        return False, "API key not found"

    if not api_key.startswith("sk-ant"):
        return False, "Invalid key format (should start with sk-ant)"

    # Try to make a request
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=50,
            messages=[{"role": "user", "content": "Say 'API working' in exactly 2 words"}]
        )
        return True, "Connected successfully"
    except anthropic.AuthenticationError:
        return False, "Invalid API key"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def check_deepgram():
    """Check Deepgram API."""
    api_key = os.getenv("DEEPGRAM_API_KEY", "")

    if not api_key:
        return False, "API key not found"

    if len(api_key) < 20:
        return False, "Key seems too short"

    try:
        from deepgram import DeepgramClient
        client = DeepgramClient(api_key)
        # Just check if client initializes (actual test needs audio)
        return True, "Key format valid"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def check_elevenlabs():
    """Check ElevenLabs API."""
    api_key = os.getenv("ELEVENLABS_API_KEY", "")

    if not api_key:
        # Check if Google TTS is enabled instead
        if os.getenv("GOOGLE_TTS_ENABLED", "").lower() == "true":
            return True, "Using Google TTS instead"
        return False, "API key not found"

    try:
        from elevenlabs import ElevenLabs
        client = ElevenLabs(api_key=api_key)
        # Try to get voices list
        voices = client.voices.get_all()
        return True, f"Connected ({len(voices.voices)} voices available)"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def check_newsapi():
    """Check NewsAPI."""
    api_key = os.getenv("NEWS_API_KEY", "")

    if not api_key:
        return False, "API key not found"

    try:
        import requests
        url = f"https://newsapi.org/v2/top-headlines?country=us&pageSize=1&apiKey={api_key}"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok":
                return True, "Connected successfully"
        elif response.status_code == 401:
            return False, "Invalid API key"
        elif response.status_code == 429:
            return True, "Valid (rate limited)"

        return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def check_yfinance():
    """Check yfinance (no API key needed)."""
    try:
        import yfinance as yf
        ticker = yf.Ticker("AAPL")
        hist = ticker.history(period="1d")
        if not hist.empty:
            return True, "Working (free, no key needed)"
        return False, "No data returned"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def main():
    print_header("🔍 Bilingual News AI - Setup Verification")

    print("\nChecking required dependencies...")

    # Check Python version
    py_version = sys.version_info
    if py_version >= (3, 8):
        print_status("Python", True, f"{py_version.major}.{py_version.minor}.{py_version.micro}")
    else:
        print_status("Python", False, f"{py_version.major}.{py_version.minor} (need 3.8+)")

    # Check required packages
    packages = ["anthropic", "deepgram", "elevenlabs", "requests", "yfinance", "streamlit"]
    for pkg in packages:
        try:
            __import__(pkg.replace("-", "_"))
            print_status(f"Package: {pkg}", True, "Installed")
        except ImportError:
            print_status(f"Package: {pkg}", False, "Not installed")

    print_header("🔑 Checking API Keys")

    # Anthropic
    status, msg = check_anthropic()
    print_status("Anthropic Claude", status, msg)

    # Deepgram
    status, msg = check_deepgram()
    print_status("Deepgram (STT)", status, msg)

    # ElevenLabs
    status, msg = check_elevenlabs()
    print_status("ElevenLabs (TTS)", status, msg)

    # NewsAPI
    status, msg = check_newsapi()
    print_status("NewsAPI", status, msg)

    # yfinance
    status, msg = check_yfinance()
    print_status("yfinance", status, msg)

    print_header("📊 Summary")

    # Determine if ready to run
    required_checks = [
        ("ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY", "")),
        ("NEWS_API_KEY", os.getenv("NEWS_API_KEY", "")),
    ]

    all_required = all(bool(key) for _, key in required_checks)

    if all_required:
        print("\n✅ Core APIs configured! You can run the app.")
        print("\n   To start: streamlit run app.py")
    else:
        print("\n❌ Some required APIs are missing.")
        print("\n   See API_SETUP_GUIDE.md for setup instructions.")

    # Voice status
    voice_ready = bool(os.getenv("DEEPGRAM_API_KEY")) and (
        bool(os.getenv("ELEVENLABS_API_KEY")) or
        os.getenv("GOOGLE_TTS_ENABLED", "").lower() == "true"
    )

    if voice_ready:
        print("\n🎤 Voice features: Ready")
    else:
        print("\n🎤 Voice features: Not configured (app will work without voice)")

    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()
