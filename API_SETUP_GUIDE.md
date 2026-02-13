# API Setup Guide - Complete Instructions

This guide walks you through getting all the API keys needed for the Bilingual News AI.

**Estimated Time**: 15-20 minutes
**Total Free Credits**: ~$205 worth of API credits

---

## 1. Anthropic Claude API (REQUIRED)

**Purpose**: AI brain for summarization, translation, and explanations
**Free Credits**: $5 signup credit
**Cost After**: ~$3/million tokens (very affordable)

### Steps:

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Click "Sign Up" (use Google/GitHub for faster signup)
3. Verify your email
4. Go to **Settings → API Keys**
5. Click **"Create Key"**
6. Name it: `bilingual-news-ai`
7. Copy the key (starts with `sk-ant-...`)

```bash
# Add to .env file
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxx
```

**Test it works**:
```python
import anthropic
client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=100,
    messages=[{"role": "user", "content": "Say hello in Hindi"}]
)
print(response.content[0].text)  # Should print Hindi greeting
```

---

## 2. Deepgram API (REQUIRED for Voice)

**Purpose**: Speech-to-Text (supports Hindi!)
**Free Credits**: $200 signup credit (HUGE!)
**Why Deepgram**: Best Hindi transcription accuracy

### Steps:

1. Go to [console.deepgram.com](https://console.deepgram.com)
2. Click "Sign Up" (Google/GitHub available)
3. Complete signup
4. You'll land on the Dashboard
5. Go to **Settings → API Keys** (left sidebar)
6. Click **"Create a New API Key"**
7. Name: `bilingual-news-ai`
8. Permissions: Select all (or at least "Usage")
9. Copy the key

```bash
# Add to .env file
DEEPGRAM_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Test it works**:
```python
from deepgram import DeepgramClient

dg = DeepgramClient("YOUR_API_KEY")
# Test with a sample audio file
```

---

## 3. ElevenLabs API (REQUIRED for Voice Output)

**Purpose**: Text-to-Speech (natural Hindi voices)
**Free Tier**: 10,000 characters/month
**Paid**: $5/month for 30k characters

### Steps:

1. Go to [elevenlabs.io](https://elevenlabs.io)
2. Click "Sign Up"
3. Verify email
4. Go to your **Profile** (click avatar top-right)
5. Click **"Profile + API key"**
6. Copy your API key

```bash
# Add to .env file
ELEVENLABS_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Getting Hindi Voice ID:

1. Go to [elevenlabs.io/voice-library](https://elevenlabs.io/voice-library)
2. Search for "Hindi"
3. Find a voice you like
4. Click "Add to VoiceLab"
5. Go to your VoiceLab, click the voice
6. Copy the Voice ID

```bash
# Add to .env file
ELEVENLABS_HINDI_VOICE_ID=xxxxxxxxxxxxxxxxxxxxxxxx
ELEVENLABS_ENGLISH_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # Default Rachel voice
```

**Alternative: Google Cloud TTS (Free Option)**

If you want free TTS:
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create new project
3. Enable "Cloud Text-to-Speech API"
4. Create credentials (API key or Service Account)
5. 1 million characters FREE per month!

```bash
GOOGLE_TTS_ENABLED=true
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account.json
```

---

## 4. NewsAPI (REQUIRED for News)

**Purpose**: Fetch news articles from multiple sources
**Free Tier**: 100 requests/day (enough for development)
**Paid**: $449/month (for production)

### Steps:

1. Go to [newsapi.org](https://newsapi.org)
2. Click "Get API Key"
3. Fill in the form (use "Individual" plan)
4. Verify email
5. Copy your API key from the dashboard

```bash
# Add to .env file
NEWS_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Test it works**:
```python
import requests

url = f"https://newsapi.org/v2/top-headlines?country=us&category=business&apiKey=YOUR_KEY"
response = requests.get(url)
print(response.json()['articles'][0]['title'])
```

---

## 5. Alpha Vantage (OPTIONAL - Financial Data)

**Purpose**: Real-time stock quotes and financial data
**Free Tier**: 25 requests/day
**Alternative**: We already have yfinance which is completely free!

### Steps (if you want it):

1. Go to [alphavantage.co](https://www.alphavantage.co/support/#api-key)
2. Click "Get Your Free API Key"
3. Fill form
4. Copy key

```bash
# Add to .env file (optional)
ALPHA_VANTAGE_API_KEY=xxxxxxxxxxxxxxxx
```

---

## Complete .env File

After getting all keys, your `.env` file should look like:

```bash
# ===========================================
# BILINGUAL NEWS AI - ENVIRONMENT VARIABLES
# ===========================================

# AI/LLM (REQUIRED)
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx

# Voice - Speech to Text (REQUIRED)
DEEPGRAM_API_KEY=xxxxx

# Voice - Text to Speech (choose one)
ELEVENLABS_API_KEY=xxxxx
ELEVENLABS_HINDI_VOICE_ID=xxxxx
ELEVENLABS_ENGLISH_VOICE_ID=21m00Tcm4TlvDq8ikWAM

# OR use Google TTS (free alternative)
# GOOGLE_TTS_ENABLED=true
# GOOGLE_APPLICATION_CREDENTIALS=./google-credentials.json

# News (REQUIRED)
NEWS_API_KEY=xxxxx

# Financial Data (optional - yfinance is free alternative)
# ALPHA_VANTAGE_API_KEY=xxxxx

# App Settings
DEFAULT_LANGUAGE=en
DEBUG=false
```

---

## Verification Checklist

Run this Python script to verify all APIs work:

```python
# verify_apis.py
import os
from dotenv import load_dotenv

load_dotenv()

print("🔍 Checking API Keys...\n")

# Check Anthropic
anthropic_key = os.getenv("ANTHROPIC_API_KEY")
if anthropic_key and anthropic_key.startswith("sk-ant"):
    print("✅ Anthropic API Key: Found")
else:
    print("❌ Anthropic API Key: Missing or invalid")

# Check Deepgram
deepgram_key = os.getenv("DEEPGRAM_API_KEY")
if deepgram_key and len(deepgram_key) > 20:
    print("✅ Deepgram API Key: Found")
else:
    print("❌ Deepgram API Key: Missing")

# Check ElevenLabs
eleven_key = os.getenv("ELEVENLABS_API_KEY")
if eleven_key and len(eleven_key) > 20:
    print("✅ ElevenLabs API Key: Found")
else:
    print("⚠️  ElevenLabs API Key: Missing (will use Google TTS fallback)")

# Check NewsAPI
news_key = os.getenv("NEWS_API_KEY")
if news_key and len(news_key) > 20:
    print("✅ NewsAPI Key: Found")
else:
    print("❌ NewsAPI Key: Missing")

print("\n📊 API Status Complete!")
```

---

## Cost Estimation (Monthly)

| Usage Level | Claude | Deepgram | ElevenLabs | NewsAPI | Total |
|-------------|--------|----------|------------|---------|-------|
| Light (dev) | Free $5 | Free $200 | Free 10k chars | Free 100/day | **$0** |
| Medium (100 users) | ~$10 | ~$5 | ~$5 | Free | **~$20** |
| Heavy (1000 users) | ~$50 | ~$25 | ~$22 | $449 | **~$550** |

**Good news**: You can run for 1-2 months completely FREE on signup credits!

---

## Troubleshooting

### "API Key Invalid" Error
- Make sure no extra spaces in .env file
- Regenerate the key if needed
- Check if key has correct permissions

### "Rate Limit Exceeded"
- NewsAPI: Wait 24 hours or upgrade
- Deepgram: Your $200 credit might be exhausted
- ElevenLabs: Wait until next month or upgrade

### Hindi Not Working in Deepgram
- Make sure to specify `language="hi"` in the request
- Deepgram's Hindi model: `"hi"` or `"hi-IN"`

### Voice Sounds Robotic
- ElevenLabs voices are more natural
- Try different voice IDs
- Increase the "stability" parameter

---

## Next Steps

Once all APIs are set up:

1. Run `python verify_apis.py` to check everything works
2. Run `streamlit run app.py` to start the app
3. Test with simple English commands first
4. Then try Hindi!

Happy building! 🚀
