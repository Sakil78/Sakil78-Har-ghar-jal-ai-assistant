"""
Language Support Module - Multilingual capabilities for the chatbot

Provides translation and language detection functionality to support
both Hindi and English users.
"""

from typing import Dict, Optional

def get_text(key: str, language: str = "english") -> str:
    """
    Get text in specified language
    
    Args:
        key (str): Text key
        language (str): Language code ("english" or "hindi")
        
    Returns:
        str: Localized text
    """
    
    texts = {
        "welcome_message": {
            "english": """🙏 Welcome to Har Ghar Jal AI Assistant!

I'm here to help you with:
• 💧 Water purification techniques
• 🏠 Water conservation methods
• 🧼 Hygiene and sanitation practices
• 🩺 Water-borne disease prevention
• 🏛️ Government schemes (JJM, SBM)

Ask me anything about water and sanitation!""",
            "hindi": """🙏 हर घर जल AI सहायक में आपका स्वागत है!

मैं आपकी इन चीजों में मदद कर सकता हूं:
• 💧 पानी शुद्धीकरण की तकनीकें
• 🏠 पानी संरक्षण के तरीके
• 🧼 स्वच्छता और सफाई की प्रथाएं
• 🩺 जल जनित रोगों की रोकथाम
• 🏛️ सरकारी योजनाएं (JJM, SBM)

पानी और स्वच्छता के बारे में कुछ भी पूछें!"""
        },
        "processing_message": {
            "english": "Getting information for you...",
            "hindi": "आपके लिए जानकारी प्राप्त कर रहा हूं..."
        },
        "error_message": {
            "english": "I apologize, but I encountered an error. Please try again.",
            "hindi": "मुझे खुशी है, लेकिन मुझे एक त्रुटि का सामना करना पड़ा। कृपया पुनः प्रयास करें।"
        },
        "safety_disclaimer": {
            "english": "⚠️ This information is for educational purposes only. For serious health concerns, please consult a qualified healthcare professional.",
            "hindi": "⚠️ यह जानकारी केवल शैक्षिक उद्देश्यों के लिए है। गंभीर स्वास्थ्य चिंताओं के लिए, कृपया एक योग्य स्वास्थ्य पेशेवर से सलाह लें।"
        }
    }
    
    return texts.get(key, {}).get(language, texts.get(key, {}).get("english", "Text not found"))

def detect_language(text: str) -> str:
    """
    Simple language detection based on script and common words
    
    Args:
        text (str): Input text
        
    Returns:
        str: Detected language ("hindi" or "english")
    """
    
    # Check for Devanagari script (Hindi)
    devanagari_chars = any('\u0900' <= char <= '\u097f' for char in text)
    
    # Common Hindi words
    hindi_words = [
        'पानी', 'जल', 'स्वच्छता', 'स्वास्थ्य', 'रोग', 'बीमारी', 
        'उपचार', 'सफाई', 'धोना', 'उबालना', 'फिल्टर'
    ]
    
    # Common English words
    english_words = [
        'water', 'clean', 'purify', 'health', 'disease', 'treatment',
        'hygiene', 'wash', 'boil', 'filter', 'conservation'
    ]
    
    text_lower = text.lower()
    
    if devanagari_chars or any(word in text for word in hindi_words):
        return "hindi"
    elif any(word in text_lower for word in english_words):
        return "english"
    else:
        # Default to English if uncertain
        return "english"

def translate_text(text: str, target_language: str) -> str:
    """
    Simple translation function (placeholder for actual translation service)
    
    Args:
        text (str): Text to translate
        target_language (str): Target language ("hindi" or "english")
        
    Returns:
        str: Translated text (or original if translation not available)
    """
    
    # Basic translations for common phrases
    translations = {
        "english_to_hindi": {
            "Hello": "नमस्ते",
            "Thank you": "धन्यवाद",
            "Water": "पानी",
            "Clean": "साफ",
            "Health": "स्वास्थ्य",
            "Disease": "बीमारी",
            "Treatment": "उपचार",
            "Prevention": "रोकथाम",
            "Hygiene": "स्वच्छता",
            "Sanitation": "स्वच्छता"
        },
        "hindi_to_english": {
            "नमस्ते": "Hello",
            "धन्यवाद": "Thank you",
            "पानी": "Water",
            "साफ": "Clean",
            "स्वास्थ्य": "Health",
            "बीमारी": "Disease",
            "उपचार": "Treatment",
            "रोकथाम": "Prevention",
            "स्वच्छता": "Hygiene"
        }
    }
    
    current_lang = detect_language(text)
    
    if current_lang == "english" and target_language == "hindi":
        translation_dict = translations["english_to_hindi"]
    elif current_lang == "hindi" and target_language == "english":
        translation_dict = translations["hindi_to_english"]
    else:
        return text  # Return original if no translation needed
    
    # Simple word-by-word translation (very basic)
    words = text.split()
    translated_words = []
    
    for word in words:
        translated_word = translation_dict.get(word, word)
        translated_words.append(translated_word)
    
    return " ".join(translated_words)

def set_language(language: str) -> bool:
    """
    Set the preferred language for the session
    
    Args:
        language (str): Language to set ("hindi" or "english")
        
    Returns:
        bool: True if language set successfully
    """
    
    supported_languages = ["english", "hindi"]
    
    if language.lower() in supported_languages:
        return True
    else:
        return False

def get_supported_languages() -> list:
    """
    Get list of supported languages
    
    Returns:
        list: List of supported language codes
    """
    return ["english", "hindi"]

def format_bilingual_response(english_text: str, hindi_text: str, 
                            primary_language: str = "english") -> str:
    """
    Format a bilingual response with primary language first
    
    Args:
        english_text (str): English version
        hindi_text (str): Hindi version
        primary_language (str): Primary language to show first
        
    Returns:
        str: Formatted bilingual text
    """
    
    if primary_language == "hindi":
        return f"{hindi_text}\n\n🔄 **English:** {english_text}"
    else:
        return f"{english_text}\n\n🔄 **हिंदी:** {hindi_text}"
