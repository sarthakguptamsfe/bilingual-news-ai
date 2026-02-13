"""
User profile management for personalization.
"""

from dataclasses import dataclass, field
from typing import Literal, List, Set
import json
from pathlib import Path


@dataclass
class UserProfile:
    """
    User profile for personalization.
    Tracks preferences, knowledge level, and learning progress.
    """

    # Basic settings
    preferred_language: Literal["en", "hi"] = "en"
    knowledge_level: Literal["beginner", "intermediate", "advanced"] = "beginner"

    # Interest tracking
    favorite_topics: List[str] = field(default_factory=lambda: ["finance", "tech"])
    watched_stocks: List[str] = field(default_factory=list)

    # Learning tracking
    known_terms: Set[str] = field(default_factory=set)
    unknown_terms: Set[str] = field(default_factory=set)

    # Voice settings
    voice_enabled: bool = True
    auto_play_audio: bool = True

    # Usage stats
    queries_count: int = 0
    terms_learned: int = 0

    def add_watched_stock(self, symbol: str):
        """Add a stock to watchlist."""
        symbol = symbol.upper()
        if symbol not in self.watched_stocks:
            self.watched_stocks.append(symbol)

    def remove_watched_stock(self, symbol: str):
        """Remove a stock from watchlist."""
        symbol = symbol.upper()
        if symbol in self.watched_stocks:
            self.watched_stocks.remove(symbol)

    def mark_term_known(self, term: str):
        """Mark a term as known by the user."""
        term = term.lower()
        self.known_terms.add(term)
        if term in self.unknown_terms:
            self.unknown_terms.remove(term)
            self.terms_learned += 1

    def mark_term_unknown(self, term: str):
        """Mark a term as unknown by the user."""
        term = term.lower()
        if term not in self.known_terms:
            self.unknown_terms.add(term)

    def knows_term(self, term: str) -> bool:
        """Check if user knows a term."""
        return term.lower() in self.known_terms

    def needs_explanation(self, term: str) -> bool:
        """Check if user needs explanation for a term."""
        term = term.lower()
        # If in unknown terms or not in known terms (for beginners)
        if term in self.unknown_terms:
            return True
        if self.knowledge_level == "beginner" and term not in self.known_terms:
            return True
        return False

    def increment_query(self):
        """Increment query count."""
        self.queries_count += 1

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "preferred_language": self.preferred_language,
            "knowledge_level": self.knowledge_level,
            "favorite_topics": self.favorite_topics,
            "watched_stocks": self.watched_stocks,
            "known_terms": list(self.known_terms),
            "unknown_terms": list(self.unknown_terms),
            "voice_enabled": self.voice_enabled,
            "auto_play_audio": self.auto_play_audio,
            "queries_count": self.queries_count,
            "terms_learned": self.terms_learned,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "UserProfile":
        """Create from dictionary."""
        profile = cls()
        profile.preferred_language = data.get("preferred_language", "en")
        profile.knowledge_level = data.get("knowledge_level", "beginner")
        profile.favorite_topics = data.get("favorite_topics", ["finance", "tech"])
        profile.watched_stocks = data.get("watched_stocks", [])
        profile.known_terms = set(data.get("known_terms", []))
        profile.unknown_terms = set(data.get("unknown_terms", []))
        profile.voice_enabled = data.get("voice_enabled", True)
        profile.auto_play_audio = data.get("auto_play_audio", True)
        profile.queries_count = data.get("queries_count", 0)
        profile.terms_learned = data.get("terms_learned", 0)
        return profile

    def save(self, path: str = "user_profile.json"):
        """Save profile to file."""
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str = "user_profile.json") -> "UserProfile":
        """Load profile from file."""
        try:
            with open(path, "r") as f:
                data = json.load(f)
            return cls.from_dict(data)
        except FileNotFoundError:
            return cls()
