# Bilingual News AI - Phase 1

A voice-powered AI assistant that delivers news in your language (English/Hindi), explains complex topics simply, and adapts to your knowledge level.

## Features (Phase 1)

- **Bilingual Support**: English ↔ Hindi
- **Voice Interface**: Speak naturally, get spoken responses
- **Finance & Tech News**: Real-time news with AI explanations
- **Knowledge Adaptation**: Explains terms based on your level
- **Source Transparency**: Always shows where info comes from

## Tech Stack

- **Speech-to-Text**: Deepgram (excellent Hindi support)
- **Text-to-Speech**: ElevenLabs or Google TTS
- **AI/LLM**: Claude (Anthropic) - excellent multilingual
- **News**: NewsAPI + Financial APIs
- **Frontend**: Streamlit (for quick MVP)
- **Backend**: FastAPI

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# 4. Run the app
streamlit run app.py
```

## API Keys Required

See [API_SETUP_GUIDE.md](./API_SETUP_GUIDE.md) for detailed instructions.

| API | Purpose | Free Tier | Link |
|-----|---------|-----------|------|
| Anthropic Claude | AI/Translation | $5 credit | [console.anthropic.com](https://console.anthropic.com) |
| Deepgram | Speech-to-Text | $200 credit | [console.deepgram.com](https://console.deepgram.com) |
| ElevenLabs | Text-to-Speech | 10k chars/month | [elevenlabs.io](https://elevenlabs.io) |
| NewsAPI | News Data | 100 req/day | [newsapi.org](https://newsapi.org) |

## Project Structure

```
bilingual-news-ai/
├── app.py                 # Main Streamlit app
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── API_SETUP_GUIDE.md    # Detailed API setup instructions
│
├── src/
│   ├── __init__.py
│   ├── config.py         # Configuration management
│   │
│   ├── voice/
│   │   ├── __init__.py
│   │   ├── speech_to_text.py    # Deepgram STT
│   │   └── text_to_speech.py    # ElevenLabs/Google TTS
│   │
│   ├── news/
│   │   ├── __init__.py
│   │   ├── fetcher.py           # News API integration
│   │   └── financial.py         # Financial data (yfinance)
│   │
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── claude_client.py     # Claude API wrapper
│   │   ├── translator.py        # Translation logic
│   │   └── explainer.py         # Knowledge adaptation
│   │
│   └── core/
│       ├── __init__.py
│       ├── conversation.py      # Conversation management
│       └── user_profile.py      # User preferences
│
└── tests/
    └── test_basic.py
```

## Usage Examples

### English Mode
```
User: "What's happening with Tesla stock?"
AI: "Tesla is up 2.3% today at $248. The jump came after
     their Q4 delivery numbers beat expectations. Their
     P/E ratio is now at 52, which is high compared to
     traditional automakers but lower than its peak of 200+.
     Would you like me to explain what P/E ratio means?"
```

### Hindi Mode
```
User: "Tesla ke stock ke baare mein batao"
AI: "Tesla aaj 2.3% upar hai, $248 pe. Q4 delivery numbers
     acche aaye isliye price badhi. Tesla ka P/E ratio
     (Price-to-Earnings ratio) 52 hai - matlab investors
     Tesla ki har dollar earning ke liye $52 pay kar rahe hain.
     Kya aap P/E ratio samajhna chahte ho?"
```

### Bilingual Mode
```
User: "Explain market cap in Hindi"
AI: "Market cap (बाजार पूंजीकरण) matlab company ki total value.

     Formula: Share Price × Total Shares = Market Cap

     Example: Agar Reliance ka share ₹2500 hai aur total
     6.7 billion shares hain, toh market cap = ₹16.75 trillion.

     Tesla ka market cap $780 billion hai, jo ki Reliance
     se 4 guna zyada hai."
```

## Development

```bash
# Run tests
pytest tests/

# Run with debug mode
DEBUG=true streamlit run app.py
```

## License

MIT License
