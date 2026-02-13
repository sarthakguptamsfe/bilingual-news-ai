"""
Bilingual News AI - Main Streamlit Application
Phase 1: English/Hindi voice-powered news assistant
"""

import streamlit as st
import io
import base64
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import our modules
from src.config import settings, LANGUAGE_CONFIG
from src.ai.news_assistant import NewsAssistant
from src.core.conversation import ConversationManager
from src.core.user_profile import UserProfile

# Import sentiment analysis modules
from src.agents.tools.scraper import StockTwitsScraper
from src.agents.agents import SentimentAgent
from src.agents.tools.search import StockDataFetcher

# Try to import voice modules (optional)
try:
    from src.voice.speech_to_text import SpeechToText
    from src.voice.text_to_speech import TextToSpeech
    VOICE_AVAILABLE = True
except Exception as e:
    VOICE_AVAILABLE = False
    print(f"Voice modules not available: {e}")

# Page configuration
st.set_page_config(
    page_title="Bilingual News AI",
    page_icon="🗞️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
    }
    .assistant-message {
        background-color: #f5f5f5;
    }
    .source-badge {
        background-color: #4CAF50;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
    }
    .stock-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
    }
    .news-card {
        border-left: 4px solid #2196F3;
        padding-left: 1rem;
        margin-bottom: 1rem;
    }
    .sentiment-positive {
        color: #4CAF50;
        font-weight: bold;
    }
    .sentiment-negative {
        color: #f44336;
        font-weight: bold;
    }
    .sentiment-neutral {
        color: #9e9e9e;
        font-weight: bold;
    }
    .sentiment-gauge {
        text-align: center;
        font-size: 2rem;
        font-weight: bold;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "assistant" not in st.session_state:
        st.session_state.assistant = NewsAssistant()

    if "conversation" not in st.session_state:
        st.session_state.conversation = ConversationManager()

    if "profile" not in st.session_state:
        st.session_state.profile = UserProfile.load()

    if "language" not in st.session_state:
        st.session_state.language = st.session_state.profile.preferred_language

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "tts" not in st.session_state and VOICE_AVAILABLE:
        try:
            st.session_state.tts = TextToSpeech()
        except Exception:
            st.session_state.tts = None

    if "stt" not in st.session_state and VOICE_AVAILABLE:
        try:
            st.session_state.stt = SpeechToText()
        except Exception:
            st.session_state.stt = None

    if "sentiment_results" not in st.session_state:
        st.session_state.sentiment_results = None


def render_sidebar():
    """Render the sidebar with settings."""
    with st.sidebar:
        st.markdown("### Settings")

        # Language selection
        language = st.selectbox(
            "Language / भाषा",
            options=["en", "hi"],
            format_func=lambda x: "English" if x == "en" else "हिंदी (Hindi)",
            index=0 if st.session_state.language == "en" else 1
        )

        if language != st.session_state.language:
            st.session_state.language = language
            st.session_state.assistant.language = language
            st.session_state.profile.preferred_language = language
            st.rerun()

        # Knowledge level
        level = st.selectbox(
            "Knowledge Level",
            options=["beginner", "intermediate", "advanced"],
            index=["beginner", "intermediate", "advanced"].index(
                st.session_state.profile.knowledge_level
            )
        )

        if level != st.session_state.profile.knowledge_level:
            st.session_state.profile.knowledge_level = level
            st.session_state.assistant.claude.knowledge_level = level

        # Voice settings
        st.markdown("---")
        st.markdown("### Voice Settings")

        voice_enabled = st.checkbox(
            "Enable Voice Output",
            value=st.session_state.profile.voice_enabled and VOICE_AVAILABLE,
            disabled=not VOICE_AVAILABLE
        )
        st.session_state.profile.voice_enabled = voice_enabled

        if not VOICE_AVAILABLE:
            st.caption("Voice requires API keys configured")

        # Quick actions
        st.markdown("---")
        st.markdown("### Quick Actions")

        if st.button("📊 Market Overview", use_container_width=True):
            process_quick_action("market_overview")

        if st.button("📰 Daily Briefing", use_container_width=True):
            process_quick_action("daily_briefing")

        # Watchlist
        st.markdown("---")
        st.markdown("### Watchlist")

        watchlist = st.session_state.profile.watched_stocks
        if watchlist:
            for symbol in watchlist:
                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button(f"📈 {symbol}", key=f"watch_{symbol}"):
                        process_query(f"Tell me about {symbol} stock")
                with col2:
                    if st.button("❌", key=f"remove_{symbol}"):
                        st.session_state.profile.remove_watched_stock(symbol)
                        st.rerun()
        else:
            st.caption("No stocks in watchlist")

        # Add to watchlist
        new_stock = st.text_input("Add stock symbol", placeholder="e.g., TSLA")
        if st.button("Add to Watchlist") and new_stock:
            st.session_state.profile.add_watched_stock(new_stock)
            st.rerun()

        # Clear conversation
        st.markdown("---")
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.conversation.clear()
            st.rerun()


def process_quick_action(action: str):
    """Process quick action buttons."""
    if action == "market_overview":
        with st.spinner("Fetching market data..."):
            result = st.session_state.assistant.get_market_overview()
            add_message("assistant", result["response"], result.get("data"))

    elif action == "daily_briefing":
        with st.spinner("Preparing your briefing..."):
            result = st.session_state.assistant.get_daily_briefing()
            add_message("assistant", result["response"], result.get("data"))


def process_query(query: str):
    """Process a user query."""
    # Add user message
    add_message("user", query)

    # Process with assistant
    with st.spinner("Thinking..." if st.session_state.language == "en" else "Soch raha hoon..."):
        result = st.session_state.assistant.process_query(query)

    # Add assistant response
    add_message("assistant", result["response"], result.get("data"))

    # Update profile
    st.session_state.profile.increment_query()


def add_message(role: str, content: str, data: dict = None):
    """Add a message to the conversation."""
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now().strftime("%H:%M"),
        "data": data or {},
        "language": st.session_state.language
    }
    st.session_state.messages.append(message)

    # Also add to conversation manager
    if role == "user":
        st.session_state.conversation.add_user_message(content, st.session_state.language)
    else:
        st.session_state.conversation.add_assistant_message(content, st.session_state.language)


def render_messages():
    """Render conversation messages."""
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.markdown(msg["content"])
        else:
            with st.chat_message("assistant"):
                st.markdown(msg["content"])

                # Render additional data if available
                data = msg.get("data", {})

                # Stock data
                if "stock" in data:
                    render_stock_card(data["stock"])

                # News articles
                if "news" in data and data["news"]:
                    render_news_list(data["news"])

                # Market data
                if "market" in data:
                    render_market_summary(data["market"])

                # Audio playback button
                if st.session_state.profile.voice_enabled and VOICE_AVAILABLE:
                    if st.button("🔊 Play", key=f"play_{msg['timestamp']}_{id(msg)}"):
                        play_audio(msg["content"], msg.get("language", "en"))


def render_stock_card(stock: dict):
    """Render a stock information card."""
    if "error" in stock:
        st.error(f"Error: {stock['error']}")
        return

    change_color = "green" if stock.get("change", 0) >= 0 else "red"
    change_symbol = "↑" if stock.get("change", 0) >= 0 else "↓"

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label=stock.get("name", stock.get("symbol", "Unknown")),
            value=f"${stock.get('price', 0):.2f}",
            delta=f"{stock.get('change_percent', 0):.2f}%"
        )

    with col2:
        st.metric(
            label="P/E Ratio",
            value=f"{stock.get('pe_ratio', 'N/A')}" if stock.get('pe_ratio') else "N/A"
        )

    with col3:
        market_cap = stock.get("market_cap", 0)
        if market_cap >= 1e12:
            cap_str = f"${market_cap/1e12:.1f}T"
        elif market_cap >= 1e9:
            cap_str = f"${market_cap/1e9:.1f}B"
        else:
            cap_str = f"${market_cap/1e6:.1f}M"

        st.metric(label="Market Cap", value=cap_str)


def render_news_list(articles: list):
    """Render a list of news articles."""
    st.markdown("**Related News:**")

    for article in articles[:3]:
        with st.expander(f"📰 {article.get('title', 'Untitled')[:60]}..."):
            st.markdown(f"**Source:** {article.get('source', 'Unknown')}")
            st.markdown(article.get("description", "No description available"))
            if article.get("url"):
                st.markdown(f"[Read more]({article['url']})")


def render_market_summary(market: dict):
    """Render market summary."""
    cols = st.columns(len(market))

    for col, (name, data) in zip(cols, market.items()):
        with col:
            st.metric(
                label=name,
                value=f"{data.get('value', 0):,.0f}",
                delta=f"{data.get('change_percent', 0):.2f}%"
            )


def play_audio(text: str, language: str):
    """Play text as audio."""
    if not st.session_state.tts:
        st.warning("Text-to-speech not available")
        return

    try:
        with st.spinner("Generating audio..."):
            audio_bytes = st.session_state.tts.synthesize(text, language)
            st.audio(audio_bytes, format="audio/mp3")
    except Exception as e:
        st.error(f"Audio error: {str(e)}")


def check_api_status():
    """Check if all required APIs are configured."""
    if not settings.is_ready():
        missing = settings.get_missing_keys()

        st.error("⚠️ Some API keys are missing. Please configure them in your .env file.")

        st.markdown("### Missing APIs:")
        for key in missing:
            if key == "anthropic":
                st.markdown("- **Anthropic Claude** - Get your key at [console.anthropic.com](https://console.anthropic.com)")
            elif key == "deepgram":
                st.markdown("- **Deepgram** - Get your key at [console.deepgram.com](https://console.deepgram.com)")
            elif key == "elevenlabs":
                st.markdown("- **ElevenLabs** - Get your key at [elevenlabs.io](https://elevenlabs.io)")
            elif key == "newsapi":
                st.markdown("- **NewsAPI** - Get your key at [newsapi.org](https://newsapi.org)")

        st.markdown("---")
        st.markdown("See `API_SETUP_GUIDE.md` for detailed instructions.")

        return False

    return True


def render_sentiment_tab():
    """Render the Market Sentiment analysis tab."""
    st.markdown("### Analyze Stock Sentiment")
    st.caption("Powered by StockTwits social data + VADER NLP")

    col_input, col_btn = st.columns([3, 1])
    with col_input:
        ticker = st.text_input(
            "Stock Ticker",
            placeholder="e.g., TSLA, AAPL, NVDA",
            label_visibility="collapsed"
        )
    with col_btn:
        analyze_clicked = st.button("Analyze", type="primary", use_container_width=True)

    if analyze_clicked and ticker:
        ticker = ticker.upper().strip()
        with st.spinner(f"Analyzing sentiment for {ticker}..."):
            try:
                scraper = StockTwitsScraper()
                agent = SentimentAgent()
                fetcher = StockDataFetcher()

                # Scrape StockTwits
                posts = scraper.scrape_ticker(ticker)

                if not posts:
                    st.warning(f"No StockTwits messages found for {ticker}")
                    return

                # Analyze sentiment
                sentiment_df = agent.analyze_posts(posts)
                summary = agent.aggregate_sentiment(sentiment_df)

                # Get stock data
                stock_data = fetcher.get_stock_data(ticker)

                # Count user-tagged sentiments from StockTwits
                bullish = sum(1 for p in posts if p.get('user_sentiment') == 'Bullish')
                bearish = sum(1 for p in posts if p.get('user_sentiment') == 'Bearish')
                untagged = len(posts) - bullish - bearish

                st.session_state.sentiment_results = {
                    'ticker': ticker,
                    'summary': summary,
                    'stock_data': stock_data,
                    'bullish': bullish,
                    'bearish': bearish,
                    'untagged': untagged,
                    'top_posts': sentiment_df.nlargest(5, 'score')[
                        ['title', 'sentiment_score', 'score', 'source', 'url', 'author']
                    ].to_dict('records') if not sentiment_df.empty else [],
                }

            except Exception as e:
                st.error(f"Error analyzing {ticker}: {str(e)}")
                return

    # Display results
    if st.session_state.sentiment_results:
        render_sentiment_results(st.session_state.sentiment_results)


def render_sentiment_results(results: dict):
    """Render sentiment analysis results."""
    ticker = results['ticker']
    summary = results['summary']
    stock_data = results.get('stock_data')

    st.markdown(f"## {ticker} Sentiment Analysis")
    st.markdown("---")

    # Row 1: Overall sentiment gauge
    avg = summary.get('average_sentiment', 0)
    if avg > 0.05:
        sentiment_label = "BULLISH"
        sentiment_class = "sentiment-positive"
        gauge_bg = "#e8f5e9"
    elif avg < -0.05:
        sentiment_label = "BEARISH"
        sentiment_class = "sentiment-negative"
        gauge_bg = "#ffebee"
    else:
        sentiment_label = "NEUTRAL"
        sentiment_class = "sentiment-neutral"
        gauge_bg = "#f5f5f5"

    st.markdown(
        f'<div class="sentiment-gauge" style="background:{gauge_bg}">'
        f'<span class="{sentiment_class}">{sentiment_label}</span>'
        f'<br><span style="font-size:1rem;color:#666">Score: {avg:.3f}</span></div>',
        unsafe_allow_html=True
    )

    # Row 2: NLP Sentiment metrics
    st.markdown("#### NLP Sentiment Breakdown")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Positive", summary.get('positive_count', 0),
                  f"{summary.get('positive_pct', 0):.1f}%")
    with c2:
        st.metric("Negative", summary.get('negative_count', 0),
                  f"-{summary.get('negative_pct', 0):.1f}%")
    with c3:
        st.metric("Neutral", summary.get('neutral_count', 0))
    with c4:
        st.metric("Total Posts", summary.get('total_posts', 0))

    # Row 3: StockTwits user-tagged sentiment
    st.markdown("#### StockTwits Community Tags")
    t1, t2, t3 = st.columns(3)
    with t1:
        st.metric("Bullish", results.get('bullish', 0))
    with t2:
        st.metric("Bearish", results.get('bearish', 0))
    with t3:
        st.metric("No Tag", results.get('untagged', 0))

    # Row 4: Stock price data
    if stock_data and stock_data.get('current_price'):
        st.markdown("#### Stock Data")
        s1, s2, s3 = st.columns(3)
        with s1:
            st.metric(
                stock_data.get('company_name', ticker),
                f"${stock_data['current_price']:.2f}",
                f"{stock_data.get('price_change_pct', 0):.2f}%"
            )
        with s2:
            vol = stock_data.get('volume', 0)
            if vol >= 1e9:
                vol_str = f"{vol/1e9:.1f}B"
            elif vol >= 1e6:
                vol_str = f"{vol/1e6:.1f}M"
            else:
                vol_str = f"{vol:,.0f}"
            st.metric("Volume", vol_str)
        with s3:
            st.metric("Sector", stock_data.get('sector', 'N/A'))

    # Row 5: Top posts
    top_posts = results.get('top_posts', [])
    if top_posts:
        st.markdown("#### Top StockTwits Messages")
        for post in top_posts:
            score = post.get('sentiment_score', 0)
            if score > 0.05:
                icon = "+"
            elif score < -0.05:
                icon = "-"
            else:
                icon = "~"
            with st.expander(f"[{icon}{score:.2f}] {post.get('title', '')[:70]}"):
                st.markdown(f"**Author:** {post.get('author', 'unknown')}")
                st.markdown(f"**Engagement:** {post.get('score', 0)} likes")


def main():
    """Main application entry point."""
    # Initialize
    init_session_state()

    # Header
    st.markdown('<p class="main-header">🗞️ Bilingual News AI</p>', unsafe_allow_html=True)

    lang_text = "Your AI-powered news assistant" if st.session_state.language == "en" else "Aapka AI news assistant"
    st.markdown(f'<p class="sub-header">{lang_text}</p>', unsafe_allow_html=True)

    # Render sidebar
    render_sidebar()

    # Tabs: Chat + Market Sentiment
    tab_chat, tab_sentiment = st.tabs(["Chat", "Market Sentiment"])

    with tab_chat:
        # Check API status
        if not check_api_status():
            return

        # Main chat interface
        render_messages()

        # Chat input
        placeholder = "Ask about news, stocks, or finance..." if st.session_state.language == "en" else "News, stocks, ya finance ke baare mein puchiye..."

        if prompt := st.chat_input(placeholder):
            process_query(prompt)
            st.rerun()

        # Example queries
        if not st.session_state.messages:
            st.markdown("### Try asking:")

            examples = {
                "en": [
                    "What's happening in the stock market today?",
                    "Tell me about Tesla stock",
                    "Explain what P/E ratio means",
                    "Latest tech news",
                ],
                "hi": [
                    "Aaj market mein kya ho raha hai?",
                    "Tesla ke baare mein batao",
                    "P/E ratio kya hota hai?",
                    "Tech news sunao",
                ]
            }

            cols = st.columns(2)
            for i, example in enumerate(examples[st.session_state.language]):
                with cols[i % 2]:
                    if st.button(example, key=f"example_{i}"):
                        process_query(example)
                        st.rerun()

    with tab_sentiment:
        render_sentiment_tab()


if __name__ == "__main__":
    main()
