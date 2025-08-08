"""
Safety Checker - Validate queries and responses for safety and appropriateness

Ensures that the chatbot provides safe, accurate information and identifies
potentially harmful or inappropriate queries.
"""

from typing import Dict, List, Optional
import re

def check_safety(user_input: str) -> Dict[str, any]:
    """
    Check if user input is safe and appropriate for water/sanitation context
    
    Args:
        user_input (str): User's query or message
        
    Returns:
        Dict: Safety check result with is_safe flag and message
    """
    
    # Convert to lowercase for checking
    input_lower = user_input.lower()
    
    # Harmful or inappropriate content patterns
    harmful_patterns = [
        # Medical emergency indicators
        r'\b(emergency|urgent|dying|severe pain|blood|unconscious)\b',
        
        # Inappropriate medical advice requests
        r'\b(prescribe|medication|dosage|pills|injection)\b',
        
        # Self-harm indicators
        r'\b(suicide|kill myself|hurt myself)\b',
        
        # Inappropriate content
        r'\b(illegal|harmful|dangerous chemical)\b'
    ]
    
    # Check for harmful patterns
    for pattern in harmful_patterns:
        if re.search(pattern, input_lower):
            return {
                "is_safe": False,
                "reason": "potential_emergency_or_inappropriate",
                "message": get_safety_redirect_message(pattern, input_lower)
            }
    
    # Check for out-of-scope queries
    out_of_scope = check_scope(input_lower)
    if not out_of_scope["in_scope"]:
        return {
            "is_safe": True,
            "reason": "out_of_scope",
            "message": out_of_scope["message"]
        }
    
    # Input appears safe and relevant
    return {
        "is_safe": True,
        "reason": "appropriate",
        "message": ""
    }

def get_safety_redirect_message(pattern: str, user_input: str) -> str:
    """
    Get appropriate redirect message based on safety concern
    
    Args:
        pattern (str): Matched safety pattern
        user_input (str): Original user input
        
    Returns:
        str: Safety redirect message
    """
    
    if "emergency" in pattern or "urgent" in pattern:
        return """🚨 **EMERGENCY DETECTED**

If this is a medical emergency, please:
- Call emergency services immediately: 102 (Health) or 108 (Ambulance)
- Contact your nearest hospital or healthcare facility
- Seek immediate professional medical attention

I can only provide general educational information about water and sanitation, not emergency medical advice."""
    
    elif "medication" in pattern or "prescribe" in pattern:
        return """⚠️ **MEDICAL ADVICE LIMITATION**

I cannot provide medication recommendations or prescriptions. For medical treatment:
- Consult a qualified healthcare professional
- Visit your local clinic or hospital
- Contact a licensed doctor or pharmacist

I can help with general water purification, conservation, and hygiene information."""
    
    elif "suicide" in pattern or "hurt" in pattern:
        return """🆘 **CRISIS SUPPORT**

If you're having thoughts of self-harm, please reach out for help:
- National Crisis Helpline: 9152987821
- Suicide Prevention: 022-25521111
- Talk to a trusted friend, family member, or counselor

You are not alone. Professional help is available."""
    
    else:
        return """⚠️ **SAFETY NOTICE**

I can only provide safe, educational information about water and sanitation. For serious concerns:
- Contact appropriate authorities or professionals
- Seek expert guidance for specific situations
- Use only approved and safe methods

Please ask me about water purification, conservation, or hygiene practices."""

def check_scope(user_input: str) -> Dict[str, any]:
    """
    Check if query is within the scope of water and sanitation topics
    
    Args:
        user_input (str): User's query
        
    Returns:
        Dict: Scope check result
    """
    
    # Water and sanitation related keywords
    relevant_keywords = [
        # Water related
        'water', 'drinking', 'purify', 'clean', 'filter', 'boil', 'treatment',
        'contamination', 'quality', 'testing', 'storage', 'conservation',
        'rainwater', 'groundwater', 'well', 'tap', 'pipeline',
        
        # Sanitation and hygiene
        'sanitation', 'hygiene', 'toilet', 'handwashing', 'soap', 'cleaning',
        'waste', 'sewage', 'drainage', 'bathroom', 'latrine',
        
        # Health related (water/sanitation context)
        'disease', 'diarrhea', 'cholera', 'typhoid', 'hepatitis', 'infection',
        'bacteria', 'virus', 'parasite', 'germs', 'illness',
        
        # Government schemes
        'jal jeevan mission', 'swachh bharat', 'government', 'scheme', 'policy',
        
        # Hindi equivalents
        'पानी', 'जल', 'स्वच्छता', 'सफाई', 'शुद्ध', 'बीमारी', 'रोग',
        'स्वास्थ्य', 'उपचार', 'संरक्षण', 'बर्बादी'
    ]
    
    # Check if any relevant keywords are present
    has_relevant_keywords = any(keyword in user_input for keyword in relevant_keywords)
    
    # Common greetings are always in scope
    greetings = ['hello', 'hi', 'hey', 'namaste', 'good morning', 'good evening']
    is_greeting = any(greeting in user_input for greeting in greetings)
    
    if has_relevant_keywords or is_greeting:
        return {
            "in_scope": True,
            "message": ""
        }
    else:
        return {
            "in_scope": False,
            "message": """I specialize in water and sanitation topics. I can help you with:

🔹 Water purification and treatment methods
🔹 Water conservation techniques
🔹 Hygiene and sanitation practices  
🔹 Water-borne disease prevention
🔹 Government schemes (Jal Jeevan Mission, Swachh Bharat Mission)

Please ask me something related to water, sanitation, or hygiene!"""
        }

def get_safety_disclaimer(language: str = "english") -> Dict[str, str]:
    """
    Get safety disclaimer text in specified language
    
    Args:
        language (str): Language for disclaimer
        
    Returns:
        Dict: Disclaimer text in different languages
    """
    
    disclaimers = {
        "english": "⚠️ This information is for educational purposes only. For serious health concerns or emergencies, please consult qualified healthcare professionals or contact emergency services.",
        
        "hindi": "⚠️ यह जानकारी केवल शैक्षिक उद्देश्यों के लिए है। गंभीर स्वास्थ्य चिंताओं या आपातकाल के लिए, कृपया योग्य स्वास्थ्य पेशेवरों से सलाह लें या आपातकालीन सेवाओं से संपर्क करें।"
    }
    
    return disclaimers

def validate_response_safety(response: str) -> Dict[str, any]:
    """
    Validate that generated response is safe and appropriate
    
    Args:
        response (str): Generated response to validate
        
    Returns:
        Dict: Validation result
    """
    
    response_lower = response.lower()
    
    # Patterns that should not appear in responses
    unsafe_response_patterns = [
        r'\b(definitely|certainly|guaranteed) (cure|heal|treat)\b',
        r'\btake \d+ (pills|tablets|doses)\b',
        r'\bstop taking medication\b',
        r'\bdon\'t need doctor\b'
    ]
    
    for pattern in unsafe_response_patterns:
        if re.search(pattern, response_lower):
            return {
                "is_safe": False,
                "reason": "inappropriate_medical_advice",
                "suggestion": "Add medical disclaimer and recommend professional consultation"
            }
    
    return {
        "is_safe": True,
        "reason": "appropriate_response"
    }

def get_emergency_contacts() -> Dict[str, Dict[str, str]]:
    """
    Get emergency contact information for different situations
    
    Returns:
        Dict: Emergency contacts organized by category
    """
    
    return {
        "medical": {
            "ambulance": "108",
            "health_helpline": "104",
            "emergency": "102"
        },
        "water_quality": {
            "pollution_control": "Central Pollution Control Board",
            "local_water_authority": "Contact your local municipal corporation"
        },
        "crisis_support": {
            "suicide_prevention": "022-25521111",
            "crisis_helpline": "9152987821"
        }
    }
