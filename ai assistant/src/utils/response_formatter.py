"""
Response Formatter - Format responses based on query type and context

Provides specialized formatting for different types of responses including
health advice, technical instructions, and general information.
"""

from typing import Dict, List, Optional

def format_health_response(response: str, language: str = "english") -> str:
    """
    Format health-related responses with appropriate warnings and structure
    
    Args:
        response (str): Raw response text
        language (str): Language for formatting
        
    Returns:
        str: Formatted health response
    """
    
    health_icons = {
        "english": {
            "warning": "⚠️",
            "info": "ℹ️",
            "urgent": "🚨",
            "tip": "💡",
            "doctor": "👨‍⚕️"
        },
        "hindi": {
            "warning": "⚠️",
            "info": "ℹ️", 
            "urgent": "🚨",
            "tip": "💡",
            "doctor": "👨‍⚕️"
        }
    }
    
    warning_text = {
        "english": "Important Health Information",
        "hindi": "महत्वपूर्ण स्वास्थ्य जानकारी"
    }
    
    urgent_care_text = {
        "english": "Seek immediate medical attention if symptoms are severe or persistent.",
        "hindi": "यदि लक्षण गंभीर या लगातार हैं तो तुरंत चिकित्सा सहायता लें।"
    }
    
    icons = health_icons.get(language, health_icons["english"])
    
    # Structure the health response
    formatted_response = f"""{icons['info']} **{warning_text[language]}**

{response}

{icons['urgent']} **{urgent_care_text[language]}**"""
    
    return formatted_response

def format_technical_response(response: str, language: str = "english") -> str:
    """
    Format technical responses with clear steps and safety notes
    
    Args:
        response (str): Raw response text
        language (str): Language for formatting
        
    Returns:
        str: Formatted technical response
    """
    
    technical_icons = {
        "english": {
            "tools": "🔧",
            "safety": "⚠️",
            "step": "📋",
            "tip": "💡",
            "check": "✅"
        },
        "hindi": {
            "tools": "🔧",
            "safety": "⚠️", 
            "step": "📋",
            "tip": "💡",
            "check": "✅"
        }
    }
    
    safety_reminder = {
        "english": "Always follow safety guidelines and local regulations.",
        "hindi": "हमेशा सुरक्षा दिशानिर्देशों और स्थानीय नियमों का पालन करें।"
    }
    
    icons = technical_icons.get(language, technical_icons["english"])
    
    # Structure the technical response
    formatted_response = f"""{icons['step']} **Technical Information**

{response}

{icons['safety']} **Safety Note:** {safety_reminder[language]}"""
    
    return formatted_response

def format_conservation_response(response: str, language: str = "english") -> str:
    """
    Format water conservation responses with impact metrics
    
    Args:
        response (str): Raw response text
        language (str): Language for formatting
        
    Returns:
        str: Formatted conservation response
    """
    
    conservation_icons = {
        "english": {
            "save": "💧",
            "impact": "🌍",
            "money": "💰",
            "tip": "💡"
        },
        "hindi": {
            "save": "💧",
            "impact": "🌍",
            "money": "💰", 
            "tip": "💡"
        }
    }
    
    impact_text = {
        "english": "Environmental Impact: Every drop saved helps preserve our water resources for future generations.",
        "hindi": "पर्यावरणीय प्रभाव: बचाया गया हर बूंद भविष्य की पीढ़ियों के लिए हमारे जल संसाधनों को संरक्षित करने में मदद करता है।"
    }
    
    icons = conservation_icons.get(language, conservation_icons["english"])
    
    # Structure the conservation response
    formatted_response = f"""{icons['save']} **Water Conservation Guide**

{response}

{icons['impact']} **{impact_text[language]}**"""
    
    return formatted_response

def format_government_scheme_response(response: str, language: str = "english") -> str:
    """
    Format government scheme information with official links and contacts
    
    Args:
        response (str): Raw response text
        language (str): Language for formatting
        
    Returns:
        str: Formatted scheme response
    """
    
    scheme_icons = {
        "english": {
            "govt": "🏛️",
            "info": "ℹ️",
            "contact": "📞",
            "web": "🌐"
        },
        "hindi": {
            "govt": "🏛️",
            "info": "ℹ️",
            "contact": "📞", 
            "web": "🌐"
        }
    }
    
    contact_info = {
        "english": "For more information, contact your local government office or visit official websites.",
        "hindi": "अधिक जानकारी के लिए, अपने स्थानीय सरकारी कार्यालय से संपर्क करें या आधिकारिक वेबसाइटों पर जाएं।"
    }
    
    icons = scheme_icons.get(language, scheme_icons["english"])
    
    # Structure the government scheme response
    formatted_response = f"""{icons['govt']} **Government Scheme Information**

{response}

{icons['contact']} **{contact_info[language]}**"""
    
    return formatted_response

def format_emergency_response(response: str, language: str = "english") -> str:
    """
    Format emergency responses with urgency indicators
    
    Args:
        response (str): Raw response text
        language (str): Language for formatting
        
    Returns:
        str: Formatted emergency response
    """
    
    emergency_icons = {
        "english": {
            "urgent": "🚨",
            "phone": "📞",
            "first_aid": "🏥",
            "time": "⏰"
        },
        "hindi": {
            "urgent": "🚨",
            "phone": "📞",
            "first_aid": "🏥",
            "time": "⏰"
        }
    }
    
    emergency_text = {
        "english": "EMERGENCY INFORMATION",
        "hindi": "आपातकालीन जानकारी"
    }
    
    urgent_action = {
        "english": "Take immediate action. Contact emergency services if needed: 102 (Health), 108 (Ambulance)",
        "hindi": "तुरंत कार्रवाई करें। यदि आवश्यक हो तो आपातकालीन सेवाओं से संपर्क करें: 102 (स्वास्थ्य), 108 (एम्बुलेंस)"
    }
    
    icons = emergency_icons.get(language, emergency_icons["english"])
    
    # Structure the emergency response
    formatted_response = f"""{icons['urgent']} **{emergency_text[language]}**

{response}

{icons['phone']} **{urgent_action[language]}**"""
    
    return formatted_response

def add_source_attribution(response: str, sources: List[str], language: str = "english") -> str:
    """
    Add source attribution to responses
    
    Args:
        response (str): Response text
        sources (List[str]): List of sources
        language (str): Language for formatting
        
    Returns:
        str: Response with source attribution
    """
    
    source_text = {
        "english": "Sources",
        "hindi": "स्रोत"
    }
    
    if sources:
        source_list = ", ".join(sources)
        return f"{response}\n\n📚 **{source_text[language]}:** {source_list}"
    
    return response

def format_quick_tip(tip: str, language: str = "english") -> str:
    """
    Format quick tips with special styling
    
    Args:
        tip (str): Tip text
        language (str): Language for formatting
        
    Returns:
        str: Formatted tip
    """
    
    tip_text = {
        "english": "Quick Tip",
        "hindi": "त्वरित सुझाव"
    }
    
    return f"💡 **{tip_text[language]}:** {tip}"
