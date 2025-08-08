"""
UI Components - Streamlit UI components for the Har Ghar Jal AI Assistant

Provides reusable UI components for creating an intuitive and accessible
interface for the water and sanitation chatbot.
"""

import streamlit as st
from typing import Dict, List, Optional
from utils.language_support import get_text

def create_sidebar():
    """Create the sidebar with language selection and information"""
    
    with st.sidebar:
        st.markdown("### 🚰 Har Ghar Jal AI")
        st.markdown("*Your Water & Sanitation Companion*")
        
        # Language selection
        st.markdown("---")
        st.markdown("### 🌐 Language / भाषा")
        
        language_option = st.selectbox(
            "Choose your language:",
            options=["English", "हिंदी (Hindi)"],
            index=0
        )
        
        # Update session state based on selection
        if language_option == "हिंदी (Hindi)":
            st.session_state.language = "hindi"
        else:
            st.session_state.language = "english"
        
        # Quick actions
        st.markdown("---")
        st.markdown("### 🔧 Quick Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🧹 Clear Chat"):
                st.session_state.messages = []
                st.rerun()
        
        with col2:
            if st.button("📰 Real-Time Updates"):
                st.session_state.show_updates = True
                st.rerun()
        
        # Web search settings
        st.markdown("### 🌐 Search Settings")
        
        web_search_enabled = st.checkbox(
            "Enable Real-Time Web Search", 
            value=st.session_state.get('web_search_enabled', True),
            help="Get latest information from government sources and news"
        )
        st.session_state.web_search_enabled = web_search_enabled
        
        if web_search_enabled:
            st.success("🔍 Live information enabled")
        else:
            st.info("📚 Using knowledge base only")
        
        if st.button("📋 Download Conversation"):
            if st.session_state.messages:
                conversation_text = export_conversation_text(st.session_state.messages)
                st.download_button(
                    label="💾 Download as Text",
                    data=conversation_text,
                    file_name="har_ghar_jal_conversation.txt",
                    mime="text/plain"
                )
        
        # Information section
        st.markdown("---")
        st.markdown("### ℹ️ About")
        
        with st.expander("🎯 Mission"):
            st.markdown("""
            Supporting India's **Jal Jeevan Mission** and **Swachh Bharat Mission** 
            by providing accessible information on:
            - Water purification techniques
            - Conservation methods
            - Hygiene practices
            - Disease prevention
            """)
        
        with st.expander("📞 Emergency Contacts"):
            st.markdown("""
            **Medical Emergency:**
            - Ambulance: 108
            - Health Helpline: 104
            
            **Water Quality Issues:**
            - Contact local water authority
            - Pollution Control Board
            """)
        
        with st.expander("🔗 Official Resources"):
            st.markdown("""
            - [Jal Jeevan Mission](https://jaljeevanmission.gov.in)
            - [Swachh Bharat Mission](https://swachhbharatmission.gov.in)
            - [Ministry of Health](https://mohfw.gov.in)
            """)
        
        # Knowledge Base Statistics
        st.markdown("---")
        st.markdown("### 📊 Knowledge Base")
        
        with st.expander("📈 Statistics", expanded=False):
            create_knowledge_base_mini_stats()

def display_real_time_updates(rag_engine):
    """Display real-time updates in the main area"""
    
    st.markdown("## 📰 Real-Time Water & Sanitation Updates")
    
    with st.spinner("Fetching latest information..."):
        try:
            updates = rag_engine.get_real_time_updates("India")
            
            if updates.get('success'):
                update_data = updates['updates']
                st.success(f"✅ Updates retrieved for {updates['location']}")
                
                # Create tabs for different update categories
                tab1, tab2, tab3 = st.tabs(["💧 Water Quality", "🏛️ Government Schemes", "🚨 Health Alerts"])
                
                with tab1:
                    if 'water_quality' in update_data:
                        wq = update_data['water_quality']
                        st.markdown("### Latest Water Quality Information")
                        
                        if wq.get('summary'):
                            st.info(wq['summary'])
                        
                        if wq.get('results'):
                            for i, result in enumerate(wq['results'][:3], 1):
                                with st.expander(f"📄 {result.get('title', f'Result {i}')}"):
                                    st.write(result.get('snippet', 'No description available'))
                                    if result.get('url'):
                                        st.markdown(f"🔗 [Read more]({result['url']})")
                                    st.caption(f"Source: {result.get('source', 'Unknown')}")
                    else:
                        st.info("No water quality updates found")
                
                with tab2:
                    if 'government_schemes' in update_data:
                        gs = update_data['government_schemes']
                        st.markdown("### Government Scheme Updates")
                        
                        if gs.get('summary'):
                            st.info(gs['summary'])
                        
                        if gs.get('results'):
                            for i, result in enumerate(gs['results'][:3], 1):
                                with st.expander(f"🏛️ {result.get('title', f'Update {i}')}"):
                                    st.write(result.get('snippet', 'No description available'))
                                    if result.get('url'):
                                        st.markdown(f"🔗 [Read more]({result['url']})")
                                    st.caption(f"Source: {result.get('source', 'Unknown')}")
                    else:
                        st.info("No government scheme updates found")
                
                with tab3:
                    if 'health_alerts' in update_data:
                        ha = update_data['health_alerts']
                        st.markdown("### Health & Safety Alerts")
                        
                        urgency = ha.get('urgency', 'normal')
                        if urgency == 'high':
                            st.error("🚨 High urgency health alerts detected!")
                        
                        if ha.get('summary'):
                            st.info(ha['summary'])
                        
                        if ha.get('results'):
                            for i, result in enumerate(ha['results'][:3], 1):
                                with st.expander(f"🚨 {result.get('title', f'Alert {i}')}"):
                                    st.write(result.get('snippet', 'No description available'))
                                    if result.get('url'):
                                        st.markdown(f"🔗 [Read more]({result['url']})")
                                    st.caption(f"Source: {result.get('source', 'Unknown')}")
                    else:
                        st.info("No health alerts found")
                
                st.caption(f"Last updated: {updates.get('timestamp', 'Unknown')}")
                
            else:
                st.error(f"❌ Failed to fetch updates: {updates.get('error', 'Unknown error')}")
                st.info("💡 Please check your internet connection and try again")
                
        except Exception as e:
            st.error(f"❌ Error fetching updates: {str(e)}")
            st.info("💡 Real-time updates require internet connection")

def display_welcome_message():
    """Display welcome message and quick start options"""
    
    language = st.session_state.get('language', 'english')
    welcome_text = get_text('welcome_message', language)
    
    # Welcome message with custom styling
    st.markdown(
        f"""
        <div class="info-box">
            🙏 Welcome to Har Ghar Jal AI Assistant!<br><br>
            I'm here to help you with:<br>
            • 💧 Water purification techniques<br>
            • 🏠 Water conservation methods<br>
            • 🧼 Hygiene and sanitation practices<br>
            • 🩺 Water-borne disease prevention<br>
            • 🏛️ Government schemes (JJM, SBM)<br><br>
            Ask me anything about water and sanitation!
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Quick start examples
    st.markdown("### 🚀 Try asking me:")
    
    example_questions = get_example_questions(language)
    
    col1, col2 = st.columns(2)
    
    with col1:
        for i, question in enumerate(example_questions[:3]):
            if st.button(f"❓ {question}", key=f"example_{i}"):
                # Add question to chat
                st.session_state.messages.append({"role": "user", "content": question})
                
                # Generate response using RAG engine
                try:
                    with st.spinner("🔍 Searching knowledge base..."):
                        from rag_engine import RAGEngine
                        rag_engine = RAGEngine()
                        
                        # Detect query type
                        health_keywords = ['symptom', 'disease', 'illness', 'fever', 'diarrhea', 'cholera', 'typhoid', 'hepatitis']
                        technical_keywords = ['purify', 'conservation', 'standard', 'technique', 'method']
                        
                        query_type = "general"
                        question_lower = question.lower()
                        if any(keyword in question_lower for keyword in health_keywords):
                            query_type = "health"
                        elif any(keyword in question_lower for keyword in technical_keywords):
                            query_type = "technical"
                        
                        response = rag_engine.query(question, st.session_state.language, query_type, 3)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    st.error(f"Error generating response: {str(e)}")
                    st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
                
                st.rerun()
    
    with col2:
        for i, question in enumerate(example_questions[3:6]):
            if st.button(f"❓ {question}", key=f"example_{i+3}"):
                # Add question to chat
                st.session_state.messages.append({"role": "user", "content": question})
                
                # Generate response using RAG engine
                try:
                    with st.spinner("🔍 Searching knowledge base..."):
                        from rag_engine import RAGEngine
                        rag_engine = RAGEngine()
                        
                        # Detect query type
                        health_keywords = ['symptom', 'disease', 'illness', 'fever', 'diarrhea', 'cholera', 'typhoid', 'hepatitis']
                        technical_keywords = ['purify', 'conservation', 'standard', 'technique', 'method']
                        
                        query_type = "general"
                        question_lower = question.lower()
                        if any(keyword in question_lower for keyword in health_keywords):
                            query_type = "health"
                        elif any(keyword in question_lower for keyword in technical_keywords):
                            query_type = "technical"
                        
                        response = rag_engine.query(question, st.session_state.language, query_type, 3)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    st.error(f"Error generating response: {str(e)}")
                    st.session_state.messages.append({"role": "assistant", "content": f"Sorry, I encountered an error: {str(e)}"})
                
                st.rerun()
    
    # Display knowledge base statistics
    create_statistics_display()

def get_example_questions(language: str = "english") -> List[str]:
    """Get example questions based on language"""
    
    examples = {
        "english": [
            "How to purify water at home?",
            "Best water conservation tips?",
            "Symptoms of cholera?",
            "Proper handwashing technique?",
            "Check if water is contaminated?",
            "Jal Jeevan Mission benefits?"
        ],
        "hindi": [
            "घर पर पानी कैसे शुद्ध करें?",
            "पानी संरक्षण के तरीके?",
            "हैजा के लक्षण क्या हैं?",
            "हाथ धोने की सही विधि?",
            "पानी दूषित है या नहीं कैसे पता करें?",
            "जल जीवन मिशन के फायदे?"
        ]
    }
    
    return examples.get(language, examples["english"])

def format_response(response: str, message_type: str = "bot") -> str:
    """Format response text with appropriate styling"""
    
    if message_type == "user":
        return f'<div class="user-message">{response}</div>'
    else:
        return f'<div class="bot-message">{response}</div>'

def create_topic_cards():
    """Create topic cards for easy navigation"""
    
    st.markdown("### 📚 Explore Topics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("💧\nWater Purification", key="topic_purification"):
            return "water_purification"
    
    with col2:
        if st.button("🏠\nConservation", key="topic_conservation"):
            return "conservation"
    
    with col3:
        if st.button("🧼\nHygiene", key="topic_hygiene"):
            return "hygiene"
    
    with col4:
        if st.button("🏛️\nGovernment Schemes", key="topic_schemes"):
            return "government_schemes"
    
    return None

def display_health_warning():
    """Display health disclaimer banner"""
    
    st.warning("""
    ⚠️ **Important Health Notice**: This AI assistant provides educational information only. 
    For serious health concerns, emergencies, or medical advice, please consult qualified 
    healthcare professionals or contact emergency services (108 for ambulance, 102 for health).
    """)

def create_feedback_section():
    """Create feedback collection section"""
    
    st.markdown("---")
    st.markdown("### 💬 Your Feedback")
    
    with st.expander("📝 Share your experience"):
        
        rating = st.select_slider(
            "How helpful was this conversation?",
            options=["😞 Not helpful", "😐 Somewhat helpful", "🙂 Helpful", "😊 Very helpful", "🤩 Excellent"],
            value="🙂 Helpful"
        )
        
        feedback_text = st.text_area(
            "Any suggestions or comments?",
            placeholder="Your feedback helps us improve..."
        )
        
        if st.button("📤 Submit Feedback"):
            # In a real application, this would save to a database
            st.success("Thank you for your feedback! 🙏")


def export_conversation_text(messages: List[Dict]) -> str:
    """Export conversation history as text"""
    conversation_text = "Har Ghar Jal AI Assistant - Conversation History\n"
    conversation_text += "=" * 50 + "\n\n"
    for i, message in enumerate(messages, 1):
        role = "You" if message["role"] == "user" else "Assistant"
        conversation_text += f"{i}. {role}: {message['content']}\n\n"
    conversation_text += "=" * 50 + "\n"
    conversation_text += "Generated by Har Ghar Jal AI Assistant\n"
    conversation_text += "Supporting Jal Jeevan Mission & Swachh Bharat Mission"
    return conversation_text

def create_statistics_display():
    """Display professional knowledge base statistics in PMIndia.gov.in style"""
    
    if hasattr(st.session_state, 'rag_engine') and st.session_state.rag_engine:
        try:
            # Get knowledge base statistics
            stats = st.session_state.rag_engine.get_knowledge_base_stats()
            
            if stats["total_documents"] > 0:
                st.markdown(
                    """
                    <div class="stats-header">
                        📊 Knowledge Base Statistics
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Main statistics cards
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown(
                        f"""
                        <div class="metric-card primary">
                            <div class="metric-value">{stats['total_documents']}</div>
                            <div class="metric-label">Total Knowledge Chunks</div>
                            <div class="metric-icon">📚</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col2:
                    st.markdown(
                        f"""
                        <div class="metric-card secondary">
                            <div class="metric-value">{stats['knowledge_areas']}</div>
                            <div class="metric-label">Knowledge Areas</div>
                            <div class="metric-icon">🎯</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col3:
                    chars_formatted = f"{stats['total_characters']:,}"
                    st.markdown(
                        f"""
                        <div class="metric-card accent">
                            <div class="metric-value">{chars_formatted}</div>
                            <div class="metric-label">Total Characters</div>
                            <div class="metric-icon">📝</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col4:
                    st.markdown(
                        f"""
                        <div class="metric-card success">
                            <div class="metric-value">{stats['quality_score']}</div>
                            <div class="metric-label">Quality Score</div>
                            <div class="metric-icon">⭐</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                # Knowledge sources breakdown
                if stats['sources']:
                    st.markdown(
                        """
                        <div class="sources-section">
                            <h3>📖 Knowledge Sources Coverage</h3>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    sources_cols = st.columns(min(3, len(stats['sources'])))
                    for i, (source, count) in enumerate(stats['sources'].items()):
                        with sources_cols[i % len(sources_cols)]:
                            st.markdown(
                                f"""
                                <div class="source-item">
                                    <div class="source-name">{source}</div>
                                    <div class="source-count">{count} chunks</div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                
                # System status
                st.markdown(
                    f"""
                    <div class="system-status">
                        <div class="status-indicator active"></div>
                        <span>System Status: {stats['status']} | Last Updated: {stats['last_updated']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                    
        except Exception as e:
            st.markdown(
                f"""
                <div class="error-card">
                    ⚠️ Unable to load knowledge base statistics: {str(e)}
                </div>
                """,
                unsafe_allow_html=True
            )

def create_knowledge_base_mini_stats():
    """Create compact knowledge base statistics for sidebar"""
    
    if hasattr(st.session_state, 'rag_engine') and st.session_state.rag_engine:
        try:
            stats = st.session_state.rag_engine.get_knowledge_base_stats()
            
            if stats["total_documents"] > 0:
                st.markdown(f"""
                **📚 Documents:** {stats['total_documents']}  
                **🎯 Knowledge Areas:** {stats['knowledge_areas']}  
                **⭐ Quality Score:** {stats['quality_score']}  
                **📅 Updated:** {stats['last_updated']}
                """)
                
                if stats['sources']:
                    st.markdown("**📖 Top Sources:**")
                    for source, count in list(stats['sources'].items())[:3]:
                        st.markdown(f"• {source}: {count} chunks")
            else:
                st.markdown("⚠️ Knowledge base loading...")
                
        except Exception as e:
            st.markdown(f"❌ Error: {str(e)[:50]}...")
    else:
        st.markdown("🔄 Initializing knowledge base...")

def create_help_section():
    """Create help and tips section"""
    
    with st.expander("❓ How to use this assistant"):
        st.markdown("""
        **Getting Started:**
        1. Type your question in the chat box below
        2. Press Enter or click the send button
        3. The assistant will provide helpful information
        
        **Best Practices:**
        - Be specific about your water or sanitation concern
        - Mention your location if relevant (urban/rural)
        - Ask follow-up questions for clarification
        
        **Example Questions:**
        - "How do I purify well water for drinking?"
        - "What are the signs of water contamination?"
        - "How to build a simple water filter at home?"
        - "What is the Jal Jeevan Mission scheme?"
        
        **Languages Supported:**
        - English and Hindi (हिंदी)
        - Switch language using the sidebar
        """)

def create_emergency_banner():
    """Create emergency information banner when needed"""
    
    st.error("""
    🚨 **EMERGENCY?** 
    
    If this is a medical emergency or water contamination crisis:
    - Call 108 (Ambulance) or 102 (Health Emergency)
    - Contact your local water authority immediately
    - Seek professional help - don't rely only on this AI assistant
    """)

def display_loading_animation():
    """Display loading animation while processing"""
    
    with st.spinner("🤖 Getting information for you..."):
        # This creates a spinner animation
        pass
