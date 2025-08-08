"""
Har Ghar Jal Chatbot - Core chatbot logic and conversation handling

This module implements the main chatbot functionality using RAG (Retrieval-Augmented Generation)
to provide accurate, context-aware responses about water and sanitation topics.
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime
from rag_engine import RAGEngine
from utils.language_support import translate_text, detect_language
from utils.response_formatter import format_health_response, format_technical_response
from utils.safety_checker import check_safety, get_safety_disclaimer

class HarGharJalChatbot:
    """
    Main chatbot class for handling water and sanitation queries
    """
    
    def __init__(self):
        """Initialize the chatbot with RAG engine and knowledge base"""
        self.rag_engine = RAGEngine()
        self.conversation_history = []
        self.user_context = {}
        
        # Load predefined responses for common queries
        self.load_common_responses()
        
        # Initialize safety and disclaimer messages
        self.safety_disclaimer = get_safety_disclaimer()
    
    def load_common_responses(self):
        """Load common predefined responses for frequently asked questions"""
        self.common_responses = {
            "greetings": {
                "english": "Hello! I'm your Har Ghar Jal AI Assistant. I'm here to help you with water purification, conservation, sanitation, and hygiene practices. How can I assist you today?",
                "hindi": "नमस्ते! मैं आपका हर घर जल AI सहायक हूं। मैं पानी की शुद्धता, संरक्षण, स्वच्छता और स्वास्थ्य प्रथाओं में आपकी मदद करने के लिए यहां हूं। आज मैं आपकी कैसे सहायता कर सकता हूं?"
            },
            "water_purification_intro": {
                "english": """Here are the main methods to purify water at home:

1. **Boiling**: Most effective - boil water for 5-10 minutes
2. **Filtration**: Use cloth, sand, or commercial filters
3. **Chlorination**: Add water purification tablets
4. **UV Treatment**: If UV purifier is available
5. **Solar Disinfection**: Clear bottles in sunlight for 6+ hours

Which method would you like to know more about?""",
                "hindi": """घर पर पानी शुद्ध करने के मुख्य तरीके:

1. **उबालना**: सबसे प्रभावी - पानी को 5-10 मिनट तक उबालें
2. **छानना**: कपड़ा, रेत, या व्यावसायिक फिल्टर का उपयोग करें
3. **क्लोरीनेशन**: पानी शुद्धीकरण की गोलियां डालें
4. **UV उपचार**: यदि UV शुद्धीकारक उपलब्ध है
5. **सौर कीटाणुशोधन**: 6+ घंटे धूप में साफ बोतलें रखें

आप किस विधि के बारे में और जानना चाहेंगे?"""
            }
        }
    
    def get_response(self, user_input: str, language: str = "english") -> str:
        """
        Generate response to user input using RAG and predefined responses
        
        Args:
            user_input (str): User's question or message
            language (str): Preferred response language ("english" or "hindi")
            
        Returns:
            str: Formatted response from the chatbot
        """
        
        # Store conversation in history
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "language": language
        })
        
        # Detect if input is a greeting
        if self._is_greeting(user_input):
            return self.common_responses["greetings"][language]
        
        # Check for safety concerns
        safety_check = check_safety(user_input)
        if not safety_check["is_safe"]:
            return f"{safety_check['message']} {self.safety_disclaimer[language]}"
        
        # Detect query type and get appropriate response
        query_type = self._classify_query(user_input)
        
        try:
            # Use RAG engine to get contextual response
            rag_response = self.rag_engine.query(
                user_input, 
                language=language,
                query_type=query_type
            )
            
            # Format response based on query type
            if query_type in ["health", "disease", "symptoms"]:
                formatted_response = format_health_response(rag_response, language)
            elif query_type in ["technical", "purification", "conservation"]:
                formatted_response = format_technical_response(rag_response, language)
            else:
                formatted_response = rag_response
            
            # Add safety disclaimer for health-related queries
            if query_type in ["health", "disease", "symptoms"]:
                formatted_response += f"\n\n⚠️ {self.safety_disclaimer[language]}"
            
            # Store response in history
            self.conversation_history[-1]["response"] = formatted_response
            self.conversation_history[-1]["query_type"] = query_type
            
            return formatted_response
            
        except Exception as e:
            error_message = {
                "english": f"I apologize, but I encountered an error while processing your question. Please try rephrasing your question or contact support. Error: {str(e)}",
                "hindi": f"मुझे खेद है, लेकिन आपके प्रश्न को प्रोसेस करते समय मुझे एक त्रुटि का सामना करना पड़ा। कृपया अपने प्रश्न को दोबारा लिखने का प्रयास करें या समर्थन से संपर्क करें। त्रुटि: {str(e)}"
            }
            return error_message[language]
    
    def _is_greeting(self, text: str) -> bool:
        """Check if the input is a greeting"""
        greetings = [
            "hello", "hi", "hey", "namaste", "namaskar", "good morning", "good evening",
            "हैलो", "नमस्ते", "नमस्कार", "सुप्रभात", "शुभ संध्या"
        ]
        return any(greeting in text.lower() for greeting in greetings)
    
    def _classify_query(self, text: str) -> str:
        """Classify the type of query to provide appropriate response formatting"""
        text_lower = text.lower()
        
        # Health and disease related
        health_keywords = [
            "disease", "illness", "sick", "symptoms", "fever", "diarrhea", "cholera", 
            "typhoid", "hepatitis", "infection", "bacteria", "virus",
            "बीमारी", "लक्षण", "बुखार", "दस्त", "हैजा", "टाइफाइड", "संक्रमण"
        ]
        
        # Technical/purification related
        technical_keywords = [
            "purify", "filter", "boil", "chlorine", "uv", "reverse osmosis", "ro",
            "treatment", "clean", "method", "technique", "process",
            "शुद्ध", "फिल्टर", "उबालना", "क्लोरीन", "उपचार", "साफ", "विधि"
        ]
        
        # Conservation related
        conservation_keywords = [
            "save", "conserve", "waste", "shortage", "rainwater", "storage",
            "बचाना", "संरक्षण", "बर्बादी", "कमी", "वर्षा जल", "भंडारण"
        ]
        
        # Government schemes
        scheme_keywords = [
            "jal jeevan mission", "swachh bharat", "government", "scheme", "policy",
            "जल जीवन मिशन", "स्वच्छ भारत", "सरकार", "योजना", "नीति"
        ]
        
        if any(keyword in text_lower for keyword in health_keywords):
            return "health"
        elif any(keyword in text_lower for keyword in technical_keywords):
            return "technical"
        elif any(keyword in text_lower for keyword in conservation_keywords):
            return "conservation"
        elif any(keyword in text_lower for keyword in scheme_keywords):
            return "government_schemes"
        else:
            return "general"
    
    def get_conversation_summary(self) -> Dict:
        """Get a summary of the current conversation"""
        return {
            "total_messages": len(self.conversation_history),
            "query_types": [msg.get("query_type", "unknown") for msg in self.conversation_history],
            "languages_used": list(set([msg.get("language", "english") for msg in self.conversation_history])),
            "last_interaction": self.conversation_history[-1]["timestamp"] if self.conversation_history else None
        }
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.user_context = {}
    
    def export_conversation(self, filepath: str):
        """Export conversation history to JSON file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "conversation_history": self.conversation_history,
                "summary": self.get_conversation_summary()
            }, f, indent=2, ensure_ascii=False)
