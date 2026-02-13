# Quick Start Guide - 5 Minutes to Running

Follow these steps to get your Bilingual News AI running:

## Step 1: Navigate to Project (30 seconds)

```bash
cd /Users/sarthakgupta/crewai-agent-azure/bilingual-news-ai
```

## Step 2: Create Virtual Environment (30 seconds)

```bash
# Create new environment
python -m venv venv

# Activate it
source venv/bin/activate  # Mac/Linux
# OR
# venv\Scripts\activate   # Windows
```

## Step 3: Install Dependencies (1 minute)

```bash
pip install -r requirements.txt
```

## Step 4: Get API Keys (10-15 minutes)

You need these API keys. Get them in this order:

### 4.1 Anthropic Claude (REQUIRED)
1. Go to https://console.anthropic.com
2. Sign up / Login
3. Go to Settings → API Keys
4. Create new key
5. Copy the key

### 4.2 NewsAPI (REQUIRED)
1. Go to https://newsapi.org
2. Click "Get API Key"
3. Sign up (free)
4. Copy your key

### 4.3 Deepgram (Optional - for voice)
1. Go to https://console.deepgram.com
2. Sign up (free $200 credit!)
3. Create API key

### 4.4 ElevenLabs (Optional - for voice)
1. Go to https://elevenlabs.io
2. Sign up
3. Get API key from profile

## Step 5: Configure Environment (1 minute)

```bash
# Copy the example file
cp .env.example .env

# Edit with your keys
nano .env  # or use VS Code: code .env
```

Minimum required in `.env`:
```
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
NEWS_API_KEY=your-newsapi-key-here
```

## Step 6: Verify Setup (30 seconds)

```bash
python verify_setup.py
```

You should see:
```
✅ Anthropic Claude: Connected successfully
✅ NewsAPI: Connected successfully
```

## Step 7: Run the App! (instant)

```bash
streamlit run app.py
```

Your browser will open at http://localhost:8501

## Try These Commands

**English:**
- "What's happening in the stock market today?"
- "Tell me about Tesla stock"
- "Explain what P/E ratio means"

**Hindi:**
- "Aaj market mein kya ho raha hai?"
- "Tesla ke baare mein batao"
- "P/E ratio kya hota hai?"

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "API key invalid" error
- Double-check your keys in `.env`
- Make sure no extra spaces
- Try regenerating the key

### App won't start
```bash
# Check Python version (need 3.10+)
python --version

# Make sure venv is activated
source venv/bin/activate
```

## What's Next?

1. Try both English and Hindi
2. Add stocks to your watchlist
3. Get a daily briefing
4. Explore the settings sidebar

Happy exploring! 🚀
