import json
import os
from typing import Dict, Any

class Localization:
    def __init__(self, locales_file: str = "locales.json"):
        self.locales_file = locales_file
        self._locales = {}
        self._default_language = "vi"  # Default to Vietnamese
        self.load_locales()

    def load_locales(self):
        """Load locales from JSON file"""
        try:
            with open(self.locales_file, 'r', encoding='utf-8') as f:
                self._locales = json.load(f)
        except FileNotFoundError:
            print(f"Warning: {self.locales_file} not found. Using empty locales.")
            self._locales = {}
        except json.JSONDecodeError as e:
            print(f"Error loading locales: {e}")
            self._locales = {}

    def get_text(self, key: str, language: str = None, **kwargs) -> str:
        """
        Get localized text by key

        Args:
            key: Dot-separated key like "messages.welcome" or "buttons.confirm"
            language: Language code (vi, en, etc.). Uses default if None
            **kwargs: Format string arguments

        Returns:
            Localized and formatted text
        """
        if language is None:
            language = self._default_language

        if language not in self._locales:
            language = self._default_language

        # Navigate through nested keys
        keys = key.split('.')
        value = self._locales.get(language, {})

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, "")
            else:
                return f"[{key}]"  # Return key in brackets if not found

        if not isinstance(value, str):
            return f"[{key}]"

        # Format the string with provided arguments
        try:
            return value.format(**kwargs)
        except (KeyError, ValueError):
            return value

    async def get_text_for_user(self, user_id: int, key: str, **kwargs) -> str:
        """
        Get localized text for a specific user based on their language preference

        Args:
            user_id: Telegram user ID
            key: Dot-separated key like "messages.welcome"
            **kwargs: Format string arguments

        Returns:
            Localized and formatted text
        """
        from bot.database import db  # Import here to avoid circular imports

        try:
            user_data = db.get_user_data(user_id)
            if user_data and 'language' in user_data:
                language = user_data['language']
            else:
                language = self._default_language
        except Exception:
            language = self._default_language

        return self.get_text(key, language, **kwargs)

    def set_default_language(self, language: str):
        """Set the default language"""
        self._default_language = language

    def get_available_languages(self) -> list:
        """Get list of available languages"""
        return list(self._locales.keys())

    def reload_locales(self):
        """Reload locales from file"""
        self.load_locales()

# Global instance
locales = Localization()

# Convenience functions
def _(key: str, language: str = None, **kwargs) -> str:
    """Shortcut function for getting localized text"""
    return locales.get_text(key, language, **kwargs)

async def _user(user_id: int, key: str, **kwargs) -> str:
    """Shortcut function for getting localized text for a specific user"""
    return await locales.get_text_for_user(user_id, key, **kwargs)

def set_language(language: str):
    """Set default language"""
    locales.set_default_language(language)