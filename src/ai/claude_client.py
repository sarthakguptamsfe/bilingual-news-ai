"""
Claude API client for AI-powered news understanding and translation.
"""

import anthropic
from typing import Optional, List, Dict

from ..config import settings, CLAUDE_CONFIG, LANGUAGE_CONFIG


class ClaudeClient:
    """
    Wrapper around Anthropic Claude API for bilingual news assistance.
    """

    def __init__(self):
        if not settings.anthropic_api_key:
            raise ValueError("Anthropic API key not configured. Check your .env file.")

        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = CLAUDE_CONFIG["model"]
        self.max_tokens = CLAUDE_CONFIG["max_tokens"]
        self._language = settings.default_language
        self._knowledge_level = settings.default_knowledge_level

    @property
    def language(self) -> str:
        return self._language

    @language.setter
    def language(self, value: str):
        if value not in LANGUAGE_CONFIG:
            raise ValueError(f"Unsupported language: {value}")
        self._language = value

    @property
    def knowledge_level(self) -> str:
        return self._knowledge_level

    @knowledge_level.setter
    def knowledge_level(self, value: str):
        if value not in ["beginner", "intermediate", "advanced"]:
            raise ValueError(f"Invalid knowledge level: {value}")
        self._knowledge_level = value

    def get_system_prompt(self, language: Optional[str] = None) -> str:
        """
        Generate system prompt based on language and knowledge level.

        Args:
            language: Language code override

        Returns:
            System prompt string
        """
        lang = language or self._language
        lang_name = LANGUAGE_CONFIG[lang]["name"]

        level_instructions = {
            "beginner": "Explain all financial terms simply. Use analogies and examples. Avoid jargon.",
            "intermediate": "You can use common financial terms but explain complex concepts.",
            "advanced": "Use technical terms freely. Focus on analysis and insights.",
        }

        if lang == "hi":
            return f"""You are a helpful bilingual news assistant that speaks Hindi.

Your role:
1. Explain news and financial concepts in simple Hindi
2. Use Hinglish (Hindi with common English terms) when appropriate
3. Keep English technical terms but explain them: "P/E ratio (Price-to-Earnings ratio) ka matlab..."
4. Use Indian examples when possible (Reliance, TCS, NIFTY)
5. Be conversational and friendly

Knowledge level: {self._knowledge_level}
{level_instructions[self._knowledge_level]}

Format rules:
- Keep responses concise (2-3 paragraphs max)
- Use simple sentences
- Add "Kya aap aur jaanna chahte ho?" if user might want more info

Always respond in Hindi unless the user explicitly asks for English."""

        else:
            return f"""You are a helpful news assistant that explains finance and tech news clearly.

Your role:
1. Summarize news concisely
2. Explain complex concepts simply
3. Provide context and implications
4. Answer follow-up questions

Knowledge level: {self._knowledge_level}
{level_instructions[self._knowledge_level]}

Format rules:
- Keep responses concise (2-3 paragraphs max)
- Use bullet points for multiple items
- Offer to explain terms if user might not know them

Always be accurate and cite sources when discussing specific facts."""

    def chat(
        self,
        message: str,
        context: Optional[str] = None,
        language: Optional[str] = None
    ) -> str:
        """
        Send a message to Claude and get a response.

        Args:
            message: User message
            context: Additional context (news articles, data)
            language: Language override

        Returns:
            Assistant response string
        """
        system_prompt = self.get_system_prompt(language)

        # Build the user message with context
        if context:
            full_message = f"""Context information:
{context}

User question: {message}"""
        else:
            full_message = message

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system_prompt,
            messages=[
                {"role": "user", "content": full_message}
            ]
        )

        return response.content[0].text

    def summarize_news(
        self,
        articles: List[Dict],
        language: Optional[str] = None
    ) -> str:
        """
        Summarize a list of news articles.

        Args:
            articles: List of article dictionaries
            language: Language for summary

        Returns:
            Summary string
        """
        lang = language or self._language

        # Format articles for context
        articles_text = "\n\n".join([
            f"Title: {a['title']}\nSource: {a['source']}\nDescription: {a.get('description', 'N/A')}"
            for a in articles[:5]
        ])

        if lang == "hi":
            prompt = f"""In news articles ka summary Hindi mein do:

{articles_text}

Summary mein batao:
1. Sabse important news kya hai
2. Market/industry par kya impact hoga
3. Aam investor ke liye kya matlab hai"""
        else:
            prompt = f"""Summarize these news articles:

{articles_text}

Include:
1. The most important headline
2. Market/industry implications
3. What this means for everyday investors"""

        return self.chat(prompt, language=lang)

    def explain_stock(
        self,
        stock_data: dict,
        language: Optional[str] = None
    ) -> str:
        """
        Explain stock data in simple terms.

        Args:
            stock_data: Stock quote dictionary
            language: Language for explanation

        Returns:
            Explanation string
        """
        lang = language or self._language

        context = f"""Stock data:
Symbol: {stock_data.get('symbol', 'N/A')}
Name: {stock_data.get('name', 'N/A')}
Price: ${stock_data.get('price', 0):.2f}
Change: {stock_data.get('change_percent', 0):.2f}%
P/E Ratio: {stock_data.get('pe_ratio', 'N/A')}
Market Cap: ${stock_data.get('market_cap', 0):,.0f}
Sector: {stock_data.get('sector', 'N/A')}"""

        if lang == "hi":
            prompt = "Is stock ke baare mein simple Hindi mein samjhao. P/E ratio aur market cap ka matlab bhi batao."
        else:
            prompt = "Explain this stock's current status. Include what the P/E ratio and market cap mean for investors."

        return self.chat(prompt, context=context, language=lang)

    def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str
    ) -> str:
        """
        Translate text between English and Hindi.

        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code

        Returns:
            Translated text
        """
        if source_lang == target_lang:
            return text

        if target_lang == "hi":
            prompt = f"""Translate this to Hindi. Keep financial/technical terms in English with Hindi explanation in parentheses.

Text: {text}

Translation:"""
        else:
            prompt = f"""Translate this Hindi text to English. Keep it natural and conversational.

Text: {text}

Translation:"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

    def detect_intent(self, message: str) -> dict:
        """
        Detect user intent from message.

        Args:
            message: User message

        Returns:
            Intent dictionary with type and entities
        """
        prompt = f"""Analyze this user message and extract the intent. Return JSON format.

Message: "{message}"

Respond with JSON only:
{{
    "intent": "news_query|stock_query|explanation_request|general_chat",
    "topic": "finance|tech|general",
    "entities": {{
        "stock_symbol": "if mentioned",
        "company_name": "if mentioned",
        "time_period": "if mentioned"
    }},
    "language": "en|hi"
}}"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse JSON response
        import json
        try:
            # Extract JSON from response
            text = response.content[0].text
            # Find JSON in response
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        except Exception:
            pass

        # Default response if parsing fails
        return {
            "intent": "general_chat",
            "topic": "general",
            "entities": {},
            "language": "en"
        }
