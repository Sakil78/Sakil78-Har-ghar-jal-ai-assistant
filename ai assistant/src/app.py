"""
Har Ghar Jal AI Assistant - Main Streamlit Application

Enhanced version using the superior RAG Engine for comprehensive water and sanitation guidance.
Provides an interactive web interface for users to get information about:
- Water purification techniques (BIS standards, WHO guidelines)
- Water conservation methods (household and community)
- Sanitation best practices (Swachh Bharat Mission)
- Disease prevention (waterborne diseases)
- Government schemes (Jal Jeevan Mission, SBM)
"""

import streamlit as st
import os
import re
from pathlib import Path
from rag_engine import RAGEngine
from utils.language_support import get_text, set_language
from utils.ui_components import create_sidebar, display_welcome_message, format_response, display_real_time_updates

# Page configuration
st.set_page_config(
    page_title="Har Ghar Jal AI Assistant",
    page_icon="🚰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional enterprise UI
st.markdown("""
<style>
    /* Import professional fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styling */
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    /* Government Banner Styling */
    .government-banner {
        background: transparent;
        border: none;
        border-radius: 12px;
        padding: 0;
        margin: 2rem 0;
        text-align: center;
        position: relative;
        overflow: hidden;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    
    .image-carousel {
        position: relative;
        width: fit-content;
        height: auto;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 8px 24px rgba(0,0,0,0.15);
        background: transparent;
    }
    
    .banner-image {
        width: 100%;
        max-width: 800px;
        height: auto;
        border-radius: 8px;
        display: block;
        transition: opacity 0.8s ease-in-out, transform 0.8s ease;
        object-fit: cover;
    }
    
    .banner-image.active {
        animation: fadeInScale 0.8s ease-in-out;
    }
    
    @keyframes fadeInScale {
        0% {
            opacity: 0.8;
            transform: scale(1.02);
        }
        100% {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    .image-carousel:hover .banner-image {
        transform: scale(1.02);
    }
    
    /* Carousel indicators */
    .carousel-indicators {
        position: absolute;
        bottom: 15px;
        left: 50%;
        transform: translateX(-50%);
        display: flex;
        gap: 8px;
        z-index: 3;
    }
    
    .indicator {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: rgba(255,255,255,0.5);
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .indicator.active {
        background: rgba(255,255,255,0.9);
        transform: scale(1.2);
    }
    
    /* Progress bar */
    .carousel-progress {
        position: absolute;
        bottom: 5px;
        left: 50%;
        transform: translateX(-50%);
        width: 60px;
        height: 2px;
        background: rgba(255,255,255,0.3);
        border-radius: 1px;
        overflow: hidden;
        z-index: 3;
    }
    
    .progress-bar {
        width: 0%;
        height: 100%;
        background: rgba(255,255,255,0.8);
        border-radius: 1px;
        animation: progressBar 4s infinite linear;
    }
    
    @keyframes progressBar {
        0% { width: 0%; }
        100% { width: 100%; }
    }
    
    /* Image caption styling */
    .image-caption {
        position: absolute;
        bottom: 40px;
        left: 50%;
        transform: translateX(-50%);
        background: linear-gradient(135deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.6) 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 20px;
        text-align: center;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        z-index: 4;
        min-width: 250px;
    }
    
    .image-caption h4 {
        margin: 0 0 0.25rem 0;
        font-size: 0.9rem;
        font-weight: 600;
        line-height: 1.2;
    }
    
    .image-counter {
        font-size: 0.75rem;
        opacity: 0.8;
        font-weight: 500;
    }
    
    /* Fallback message styling */
    .fallback-message {
        padding: 3rem 2rem;
        text-align: center;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border: 2px dashed #cbd5e0;
        border-radius: 12px;
        color: #4a5568;
    }
    
    .fallback-message h3 {
        margin: 0 0 1rem 0;
        color: #2d3748;
        font-size: 1.2rem;
    }
    
    .fallback-message p {
        margin: 0;
        font-size: 0.9rem;
        opacity: 0.8;
    }
    
    @media (max-width: 768px) {
        .government-banner {
            padding: 0;
            margin: 1rem 0;
        }
        
        .banner-image {
            max-width: 100%;
            border-radius: 8px;
        }
        
        .image-carousel {
            width: 100%;
            border-radius: 8px;
        }
        
        .carousel-indicators {
            bottom: 10px;
        }
        
        .indicator {
            width: 8px;
            height: 8px;
        }
        
        .image-caption {
            bottom: 30px;
            padding: 0.5rem 1rem;
            min-width: 200px;
        }
        
        .image-caption h4 {
            font-size: 0.8rem;
        }
        
        .image-counter {
            font-size: 0.7rem;
        }
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        padding: 2rem 0;
        margin: -1rem -1rem 2rem -1rem;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 600;
        margin: 0;
        letter-spacing: -0.02em;
    }
    
    .main-header .subtitle {
        font-size: 1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
        font-weight: 400;
    }
    
    /* Chat header styling */
    .chat-header {
        background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        margin: 2rem 0 1rem 0;
        font-size: 1.1rem;
        font-weight: 600;
        text-align: center;
        box-shadow: 0 4px 15px rgba(74, 144, 226, 0.3);
    }
    
    /* Professional welcome card */
    .welcome-card {
        background: white;
        border: 1px solid #e1e5e9;
        border-radius: 12px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    
    .welcome-title {
        font-size: 1.4rem;
        font-weight: 600;
        color: #1a1a1a;
        margin-bottom: 1rem;
        border-bottom: 2px solid #2a5298;
        padding-bottom: 0.5rem;
    }
    
    .capabilities-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    .capability-item {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .capability-item:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-color: #2a5298;
    }
    
    .capability-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    .capability-title {
        font-weight: 600;
        color: #1a1a1a;
        font-size: 0.9rem;
    }
    
    /* Chat interface */
    .chat-header {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px 8px 0 0;
        padding: 1rem;
        font-weight: 600;
        color: #374151;
        border-bottom: none;
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.25rem;
        border-radius: 16px 16px 4px 16px;
        margin: 0.75rem 0;
        margin-left: 20%;
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        font-weight: 500;
    }
    
    .bot-message {
        background: white;
        border: 1px solid #e2e8f0;
        color: #374151;
        padding: 1rem 1.25rem;
        border-radius: 16px 16px 16px 4px;
        margin: 0.75rem 0;
        margin-right: 20%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        line-height: 1.6;
    }
    
    /* Professional buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
        font-size: 0.9rem;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(102, 126, 234, 0.2);
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Quick actions section */
    .quick-actions {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
    }
    
    .quick-actions h3 {
        color: #374151;
        font-weight: 600;
        margin-bottom: 1rem;
        font-size: 1.1rem;
    }
    
    /* Statistics cards */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    .stat-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1.25rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #2a5298;
        display: block;
    }
    
    .stat-label {
        font-size: 0.85rem;
        color: #6b7280;
        font-weight: 500;
        margin-top: 0.25rem;
    }
    
    /* Footer */
    .professional-footer {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        color: white;
        padding: 2rem;
        border-radius: 12px;
        margin: 2rem 0;
        text-align: center;
    }
    
    .footer-title {
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .footer-subtitle {
        font-size: 0.9rem;
        opacity: 0.9;
        margin-bottom: 1rem;
    }
    
    .footer-badge {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
        display: inline-block;
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    /* Professional Statistics Section - PMIndia.gov.in Style */
    .stats-header {
        background: linear-gradient(135deg, #ff7b00 0%, #ff9500 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        margin: 2rem 0 1.5rem 0;
        font-size: 1.3rem;
        font-weight: 600;
        text-align: center;
        box-shadow: 0 4px 15px rgba(255, 123, 0, 0.3);
    }
    
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        position: relative;
        border-left: 4px solid;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    .metric-card.primary { border-left-color: #1e3c72; }
    .metric-card.secondary { border-left-color: #2a5298; }
    .metric-card.accent { border-left-color: #ff7b00; }
    .metric-card.success { border-left-color: #28a745; }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #666;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .metric-icon {
        position: absolute;
        top: 1rem;
        right: 1rem;
        font-size: 1.5rem;
        opacity: 0.3;
    }
    
    .sources-section {
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e2e8f0;
    }
    
    .sources-section h3 {
        color: #1e3c72;
        font-size: 1.2rem;
        font-weight: 600;
        margin: 0;
    }
    
    .source-item {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        border: 1px solid #cbd5e0;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        text-align: center;
    }
    
    .source-name {
        font-weight: 600;
        color: #2d3748;
        font-size: 0.95rem;
        margin-bottom: 0.3rem;
    }
    
    .source-count {
        font-size: 0.8rem;
        color: #718096;
        font-weight: 500;
    }
    
    .system-status {
        background: linear-gradient(135deg, #e6fffa 0%, #b2f5ea 100%);
        border: 1px solid #81e6d9;
        border-radius: 8px;
        padding: 1rem;
        margin: 1.5rem 0;
        text-align: center;
        font-size: 0.9rem;
        color: #234e52;
        font-weight: 500;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
    }
    
    .status-indicator {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #28a745;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .error-card {
        background: #fed7d7;
        border: 1px solid #feb2b2;
        border-radius: 8px;
        padding: 1rem;
        color: #742a2a;
        text-align: center;
        margin: 1rem 0;
    }
    
    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    
    /* Auto-refresh carousel animation */
    .banner-image {
        animation: fadeIn 0.5s ease-in-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header h1 { font-size: 1.8rem; }
        .user-message, .bot-message { margin-left: 0; margin-right: 0; }
        .capabilities-grid { grid-template-columns: 1fr; }
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'rag_engine' not in st.session_state:
        with st.spinner("Loading comprehensive knowledge base with web search..."):
            st.session_state.rag_engine = RAGEngine(enable_web_search=True)
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'language' not in st.session_state:
        st.session_state.language = 'english'
    
    if 'web_search_enabled' not in st.session_state:
        st.session_state.web_search_enabled = True
    
    if 'show_updates' not in st.session_state:
        st.session_state.show_updates = False

# Cache the RAG engine to avoid reloading on each interaction
@st.cache_resource
def load_rag_engine():
    """Load and cache the RAG engine"""
    return RAGEngine()

def detect_query_type(user_input: str) -> str:
    """Detect the type of query to provide appropriate formatting"""
    health_keywords = ['symptom', 'disease', 'illness', 'fever', 'diarrhea', 'cholera', 'typhoid', 'hepatitis', 'treatment', 'medicine']
    technical_keywords = ['standard', 'bis', 'specification', 'method', 'technique', 'implementation', 'test', 'quality', 'parameter']
    
    user_input_lower = user_input.lower()
    
    if any(keyword in user_input_lower for keyword in health_keywords):
        return "health"
    elif any(keyword in user_input_lower for keyword in technical_keywords):
        return "technical"
    else:
        return "general"

def main():
    """Main application function"""
    initialize_session_state()
    
    # Sidebar
    create_sidebar()
    
    # Professional header
    st.markdown(
        """
        <div class="main-header">
            <h1>🚰 Har Ghar Jal AI Assistant</h1>
            <div class="subtitle">Advanced Water & Sanitation Knowledge System</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Professional Government Banner - Single Image Display
    st.markdown(
        """
        <div style="text-align: center; margin: 2rem 0;">
            <img src="https://static.pib.gov.in/WriteReadData/userfiles/image/image0081OTT.png" 
                 alt="Government Water & Sanitation Initiative" 
                 style="max-width: 800px; width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Welcome message and quick actions
    if not st.session_state.messages:
        display_welcome_message()
    
    # Check if real-time updates were requested
    if st.session_state.get('show_updates', False):
        display_real_time_updates(st.session_state.rag_engine)
        st.session_state.show_updates = False  # Reset flag
        return
    
    # Chat interface with professional header
    st.markdown(
        """
        <div class="chat-header">
            💬 Intelligent Consultation System
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(
                    f'<div class="user-message"><strong>You:</strong> {message["content"]}</div>',
                    unsafe_allow_html=True
                )
            else:
                # Enhanced formatting for RAG responses
                response_content = message["content"]
                
                # Ensure we have the complete response
                formatted_response = str(response_content).strip()
                
                # Advanced truncation cleanup
                if formatted_response and not formatted_response.strip().endswith(('.', '!', '?', ':', ')', ']', '}')):
                    lines = formatted_response.split('\n')
                    
                    # More sophisticated incomplete line detection
                    if lines:
                        last_line = lines[-1].strip()
                        # Remove if last line is very short, incomplete, or ends abruptly
                        if (len(last_line) < 30 and 
                            not last_line.endswith(('.', '!', '?', ':', ')', ']', '}')) and
                            not last_line.startswith(('•', '-', '*', '1.', '2.', '3.', '4.', '5.'))):
                            lines = lines[:-1]
                            
                        # Also check second-to-last line if it exists
                        if len(lines) > 1:
                            second_last = lines[-1].strip() if lines else ""
                            if (len(second_last) < 50 and 
                                second_last.endswith(':') and 
                                not any(second_last.startswith(prefix) for prefix in ['**', '##', '###', '#'])):
                                lines = lines[:-1]
                    
                    formatted_response = '\n'.join(lines)
                
                # Ensure response ends properly
                if formatted_response and not formatted_response.endswith(('.', '!', '?')):
                    formatted_response += '.'
                
                # Convert headers with proper closing tags
                formatted_response = re.sub(r'### (.*?)(?=\n|$)', r'<h3>\1</h3>', formatted_response)
                formatted_response = re.sub(r'## (.*?)(?=\n|$)', r'<h2>\1</h2>', formatted_response)
                formatted_response = re.sub(r'# (.*?)(?=\n|$)', r'<h1>\1</h1>', formatted_response)
                
                # Convert bold text
                formatted_response = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', formatted_response)
                
                # Convert numbered lists
                formatted_response = re.sub(r'^(\d+\.\s)', r'<strong>\1</strong>', formatted_response, flags=re.MULTILINE)
                
                # Convert bullet points
                formatted_response = re.sub(r'^[-•]\s', r'<strong>• </strong>', formatted_response, flags=re.MULTILINE)
                
                # Convert line breaks but preserve structure
                formatted_response = formatted_response.replace('\n\n', '<br><br>')
                formatted_response = formatted_response.replace('\n', '<br>')
                
                st.markdown(
                    f'<div class="bot-message"><strong>🤖 Assistant:</strong><br>{formatted_response}</div>',
                    unsafe_allow_html=True
                )
    
    # User input
    user_input = st.chat_input("Ask me about water purification, conservation, sanitation, or health...")
    
    if user_input:
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Get bot response using enhanced RAG engine with web search
        with st.spinner("🔍 Searching knowledge base and real-time information..."):
            try:
                # Detect query type for appropriate formatting
                query_type = detect_query_type(user_input)
                
                # Get enhanced response with web search integration
                rag_engine = st.session_state.rag_engine
                response_data = rag_engine.query_with_enhancement(
                    query_text=user_input,
                    language=st.session_state.language,
                    query_type=query_type,
                    n_results=5,
                    include_web_search=st.session_state.web_search_enabled
                )
                
                response = response_data['response']
                metadata = response_data['metadata']
                
                # Add enhancement indicators
                enhancement_info = []
                if metadata.get('gemini_enhanced'):
                    enhancement_info.append("🤖 AI Enhanced")
                if metadata.get('web_search_enhanced'):
                    enhancement_info.append("🌐 Real-time Info")
                if metadata.get('is_emergency'):
                    enhancement_info.append("🚨 Emergency Detected")
                
                if enhancement_info:
                    response += f"\n\n*{' • '.join(enhancement_info)}*"
                
                # Validate response quality
                if len(response.strip()) < 100:
                    # If response is too short, try with more results
                    response_data = rag_engine.query_with_enhancement(
                        query_text=user_input,
                        language=st.session_state.language,
                        query_type=query_type,
                        n_results=8,
                        include_web_search=st.session_state.web_search_enabled
                    )
                    response = response_data['response']
                
                # Ensure minimum response quality
                if not response or len(response.strip()) < 50:
                    response = f"""I found some relevant information about your query "{user_input}". 

For detailed information about water and sanitation topics, please try:
• Using more specific keywords
• Asking about specific aspects (like "methods", "benefits", "process")
• Enabling real-time web search in the sidebar
• Trying the quick action buttons below

Our knowledge base covers water purification, conservation, sanitation, and government schemes comprehensively."""
                
                # Add bot response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
                # Show web search results if available
                if metadata.get('web_search_results') and metadata['web_search_results'].get('results'):
                    with st.expander("🌐 Real-time search results used"):
                        web_results = metadata['web_search_results']
                        st.markdown(f"**Category:** {web_results.get('category', 'General')}")
                        
                        for i, result in enumerate(web_results['results'][:3], 1):
                            st.markdown(f"**{i}.** {result.get('title', 'No title')}")
                            if result.get('snippet'):
                                st.caption(result['snippet'][:150] + "...")
                            if result.get('url'):
                                st.markdown(f"🔗 [Source]({result['url']})")
                            st.divider()
                
                # Rerun to update the chat display
                st.rerun()
                
            except Exception as e:
                st.error(f"Sorry, I encountered an error: {str(e)}")
                st.info("💡 Try disabling web search in the sidebar if connection issues persist")
                st.error("Please try again or contact support if the problem persists.")
    
    # Quick action buttons
    st.markdown("### 🔄 Quick Questions")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("💧 Water Purification"):
            quick_query = "What are the best methods to purify drinking water at home according to WHO and BIS standards?"
            st.session_state.messages.append({"role": "user", "content": quick_query})
            
            try:
                with st.spinner("🔍 Searching knowledge base..."):
                    rag_engine = load_rag_engine()
                    response = rag_engine.query(quick_query, st.session_state.language, "technical", 5)
                    st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")
                st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
            
            st.rerun()
    
    with col2:
        if st.button("🏠 Water Conservation"):
            quick_query = "How can I conserve water in my household? Give me practical tips."
            st.session_state.messages.append({"role": "user", "content": quick_query})
            
            try:
                with st.spinner("🔍 Searching knowledge base..."):
                    rag_engine = load_rag_engine()
                    response = rag_engine.query(quick_query, st.session_state.language, "technical", 3)
                    st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")
                st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
            
            st.rerun()
    
    with col3:
        if st.button("🧼 Hygiene Practices"):
            quick_query = "What are the best handwashing practices to prevent waterborne diseases?"
            st.session_state.messages.append({"role": "user", "content": quick_query})
            
            try:
                with st.spinner("🔍 Searching knowledge base..."):
                    rag_engine = load_rag_engine()
                    response = rag_engine.query(quick_query, st.session_state.language, "health", 3)
                    st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")
                st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
            
            st.rerun()
    
    with col4:
        if st.button("🚰 Get Water Connection"):
            quick_query = "I don't have water connection at home. How can I get water supply through government schemes like Jal Jeevan Mission?"
            st.session_state.messages.append({"role": "user", "content": quick_query})
            
            try:
                with st.spinner("🔍 Searching knowledge base..."):
                    rag_engine = load_rag_engine()
                    response = rag_engine.query(quick_query, st.session_state.language, "general", 3)
                    st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")
                st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
            
            st.rerun()
    
    # Footer with RAG engine stats
    st.markdown("---")
    
    # Show knowledge base statistics with enhanced styling
    try:
        rag_engine = load_rag_engine()
        stats = rag_engine.get_knowledge_base_stats()
        
        st.markdown(
            """
            <div class="stats-container">
                <h4 style="text-align: center; color: #333; margin-bottom: 1rem;">📊 Knowledge Base Statistics</h4>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📚 Knowledge Base", f"{stats['total_documents']} documents")
        with col2:
            st.metric("🗂️ Categories", f"{len(stats['categories'])} topics")
        with col3:
            st.metric("🌐 Languages", f"{len(stats['languages'])} supported")
    except:
        pass

if __name__ == "__main__":
    main()
