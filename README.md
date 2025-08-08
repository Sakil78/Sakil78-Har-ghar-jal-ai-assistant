# Har Ghar Jal AI Assistant 🚰💧

An AI-powered chatbot focused on providing Indian citizens with reliable, actionable information on clean water and sanitation practices. This project aligns with India's flagship programs: **Jal Jeevan Mission (JJM)** and **Swachh Bharat Mission (SBM)**.

## 🎯 Mission

To democratize access to critical water and sanitation knowledge, helping families answer essential questions like:
- "What are the safest methods to purify my drinking water at home?"
- "How can I check if my water is contaminated?"
- "What are the symptoms of water-borne diseases like Typhoid or Cholera?"
- "What are the best practices for handwashing to prevent disease?"
- "How can I conserve water in my household during a shortage?"

## 🏗️ Architecture

This is a **Retrieval-Augmented Generation (RAG)** based system that:
- Uses a curated knowledge base of official government documents
- Provides trustworthy answers from approved sources only
- Supports both Hindi and English languages
- Works offline once knowledge base is loaded

## 🚀 Features

### Core Functionality
- ✅ Interactive chatbot interface
- ✅ Water purification guidance (boiling, filters, chemicals)
- ✅ Water conservation techniques
- ✅ Sanitation and hygiene best practices
- ✅ Water-borne disease prevention
- ✅ Government scheme information

### Technical Features
- 🤖 RAG-based AI responses
- 🌐 Multilingual support (Hindi/English)
- 📱 Mobile-responsive web interface
- 💾 Offline capability
- 🔒 Safe, government-approved information only

## 📚 Knowledge Base Sources

Our AI is trained on official sources including:
- **Jal Jeevan Mission (JJM)** official guidelines
- **Swachh Bharat Mission (SBM)** documentation
- Ministry of Health water safety guidelines
- WHO water quality standards for India
- National Centre for Disease Control (NCDC) resources

## 🛠️ Installation

# Note: Selecting a Python environment in VS Code does NOT automatically create a virtual environment. You must explicitly create and activate one as shown below.

```bash
# Clone the repository
git clone https://github.com/Sakil78/Har-ghar-jal-assistant.git
cd Har-ghar-jal-ai-assistant

# Create virtual environment
python -m venv venv
# Activate the virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run src/app.py
```

## 🏃‍♂️ Quick Start

1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Run the App**: `streamlit run src/app.py`
3. **Open Browser**: Navigate to `http://localhost:8501`
4. **Start Chatting**: Ask questions about water and sanitation!

## 📁 Project Structure

```
har-ghar-jal-assistant/
├── src/
│   ├── app.py                 # Main Streamlit application
│   ├── chatbot.py            # Core chatbot logic
│   ├── rag_engine.py         # RAG implementation
│   ├── knowledge_base/       # Document processing
│   └── utils/               # Utility functions
├── data/
│   ├── documents/           # Official source documents
│   ├── processed/          # Processed knowledge base
│   └── vectorstore/        # Vector embeddings
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md              # This file
```

## 🌟 Contributing

We welcome contributions! Please see our contributing guidelines for:
- Adding new water/sanitation knowledge
- Improving language support
- Enhancing the user interface
- Bug fixes and optimizations

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Acknowledgments

- **Government of India** for Jal Jeevan Mission and Swachh Bharat Mission
- **Ministry of Health** for public health guidelines
- **WHO** for international water quality standards
- **Open source community** for AI/ML tools and libraries

---

**"Har Ghar Jal, Har Ghar Swachh"** - Clean water and sanitation for every home 🏠💧
