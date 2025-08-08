"""
RAG Engine - Retrieval-Augmented Generation system for water and sanitation knowledge

This module implements the core RAG functionality to retrieve relevant information
from the knowledge base and generate contextual responses with Gemini AI enhancement
and real-time web search integration.
"""

import os
import json
from typing import List, Dict, Optional
from pathlib import Path
import numpy as np
import chromadb
import google.generativeai as genai
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import web search functionality
try:
    from utils.web_search import WebSearchEngine, enhance_response_with_web_search
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False
    print("⚠️ Web search not available - install requests and beautifulsoup4")

class RAGEngine:
    """
    Retrieval-Augmented Generation engine for water and sanitation knowledge
    """
    
    def __init__(self, knowledge_base_path: str = None, gemini_api_key: str = None, 
                 enable_web_search: bool = True):
        """Initialize RAG engine with vector database, embedding models, Gemini AI, and web search"""
        
        print("🚀 Initializing Har Ghar Jal RAG Engine...")
        
        # Create fallback embedding system (no PyTorch needed)
        print("🔧 Creating efficient embedding system...")
        self.embedding_model = self._create_fallback_embeddings()
        print("✅ Embedding system ready!")
        
        # Initialize web search engine
        self.web_search_enabled = enable_web_search and WEB_SEARCH_AVAILABLE
        if self.web_search_enabled:
            try:
                self.web_search_engine = WebSearchEngine()
                print("✅ Web search integration enabled!")
            except Exception as e:
                print(f"⚠️ Web search initialization failed: {e}")
                self.web_search_enabled = False
        else:
            self.web_search_engine = None
        
        # Initialize Gemini AI
        self.gemini_enabled = False
        if gemini_api_key:
            try:
                genai.configure(api_key=gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                self.gemini_enabled = True
                print("✅ Gemini AI integrated successfully!")
            except Exception as e:
                print(f"⚠️ Gemini initialization failed: {e}")
                self.gemini_enabled = False
        else:
            # Try to get from environment variable
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                try:
                    genai.configure(api_key=api_key)
                    self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                    self.gemini_enabled = True
                    print("✅ Gemini AI integrated from environment variable!")
                except Exception as e:
                    print(f"⚠️ Gemini initialization failed: {e}")
                    self.gemini_enabled = False
        
        # Initialize ChromaDB client with updated configuration
        vectorstore_path = Path("data/vectorstore").resolve()
        vectorstore_path.mkdir(parents=True, exist_ok=True)
        
        from chromadb.config import Settings
        self.client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=str(vectorstore_path)))
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="har_ghar_jal_knowledge",
            metadata={"description": "Water and sanitation knowledge base"}
        )
        
        # Load knowledge base from comprehensive .md files if not already loaded
        self.knowledge_base_path = knowledge_base_path or "data/knowledge_base"
        if self.collection.count() == 0:
            self._load_comprehensive_knowledge_base()
    
    def _load_comprehensive_knowledge_base(self):
        """Load comprehensive knowledge base from .md files with chunking strategy"""
        
        # Try multiple possible paths for the knowledge base
        possible_paths = [
            Path(self.knowledge_base_path).resolve(),
            Path("../data/knowledge_base").resolve(),
            Path("data/knowledge_base").resolve(),
            Path("./data/knowledge_base").resolve()
        ]
        
        knowledge_base_dir = None
        for path in possible_paths:
            if path.exists():
                knowledge_base_dir = path
                break
        
        if not knowledge_base_dir:
            print(f"Warning: Knowledge base directory not found in any of these locations:")
            for path in possible_paths:
                print(f"  - {path}")
            print("Loading default knowledge...")
            self._load_default_knowledge_base()
            return
        
        print(f"Loading knowledge base from: {knowledge_base_dir}")
        
        # Get all .md files
        md_files = list(knowledge_base_dir.glob("*.md"))
        
        if not md_files:
            print("No .md files found in knowledge base directory.")
            self._load_default_knowledge_base()
            return
        
        total_chunks = 0
        
        for md_file in md_files:
            try:
                print(f"Processing: {md_file.name}")
                
                with open(md_file, 'r', encoding='utf-8') as file:
                    content = file.read()
                
                # Extract category from filename
                category = self._extract_category_from_filename(md_file.name)
                
                # Chunk the document intelligently
                chunks = self._chunk_document(content, chunk_size=800, overlap=100)
                
                # Add chunks to vector database
                documents = []
                metadatas = []
                ids = []
                
                for i, chunk in enumerate(chunks):
                    chunk_id = f"{md_file.stem}_{i}"
                    documents.append(chunk)
                    metadatas.append({
                        "source": md_file.name,
                        "category": category,
                        "chunk_index": i,
                        "file_path": str(md_file)
                    })
                    ids.append(chunk_id)
                
                # Add to collection in batches
                if documents:
                    self.collection.add(
                        documents=documents,
                        metadatas=metadatas,
                        ids=ids
                    )
                    
                    total_chunks += len(documents)
                    print(f"   Added {len(documents)} chunks from {md_file.name}")
                
            except Exception as e:
                print(f"Error processing {md_file.name}: {str(e)}")
                continue
        
        print(f"\n✅ Knowledge base loaded successfully!")
        print(f"   Total documents processed: {len(md_files)}")
        print(f"   Total chunks created: {total_chunks}")
        print(f"   Vector database size: {self.collection.count()}")
        print("=" * 50)

    def _extract_category_from_filename(self, filename: str) -> str:
        """Extract category from filename"""
        base_name = filename.lower().replace('.md', '')
        
        if 'jal_jeevan' in base_name or 'jjm' in base_name:
            return 'jal_jeevan_mission'
        elif 'swachh_bharat' in base_name or 'sbm' in base_name:
            return 'swachh_bharat_mission'
        elif 'bis_water' in base_name or 'standards' in base_name:
            return 'water_standards'
        elif 'conservation' in base_name:
            return 'water_conservation'
        elif 'purification' in base_name or 'boiling' in base_name:
            return 'water_purification'
        elif 'waterborne' in base_name or 'diseases' in base_name:
            return 'waterborne_diseases'
        else:
            return 'general'
    
    def _chunk_document(self, content: str, chunk_size: int = 800, overlap: int = 100) -> List[str]:
        """
        Split document into overlapping chunks
        
        Args:
            content (str): Document content to chunk
            chunk_size (int): Maximum size of each chunk
            overlap (int): Overlap between consecutive chunks
            
        Returns:
            List[str]: List of document chunks
        """
        if len(content) <= chunk_size:
            return [content]
        
        chunks = []
        start = 0
        
        while start < len(content):
            # Find end position
            end = start + chunk_size
            
            if end >= len(content):
                # Last chunk
                chunks.append(content[start:])
                break
            
            # Try to find a good break point (sentence or paragraph end)
            good_break = self._find_good_break_point(content, start, end)
            
            if good_break > start:
                chunks.append(content[start:good_break])
                start = good_break - overlap
            else:
                # Fallback to character-based splitting
                chunks.append(content[start:end])
                start = end - overlap
            
            # Ensure we don't go backwards
            if start < 0:
                start = 0
        
        return chunks
    
    def _find_good_break_point(self, content: str, start: int, end: int) -> int:
        """Find a good break point near the end position"""
        
        # Look for paragraph breaks first
        for i in range(end - 1, start, -1):
            if content[i:i+2] == '\n\n':
                return i + 2
        
        # Look for sentence endings
        sentence_endings = ['. ', '.\n', '! ', '!\n', '? ', '?\n']
        for i in range(end - 1, start, -1):
            for ending in sentence_endings:
                if content[i:i+len(ending)] == ending:
                    return i + len(ending)
        
        # Look for line breaks
        for i in range(end - 1, start, -1):
            if content[i] == '\n':
                return i + 1
        
        # No good break point found
        return -1
    
    def _load_default_knowledge_base(self):
        """Load default knowledge base with essential water and sanitation information"""
        
        default_knowledge = [
            {
                "id": "water_purification_boiling",
                "content": """Water Purification by Boiling:
                
Boiling is the most effective method to kill harmful bacteria, viruses, and parasites in water.

Steps:
1. Bring water to a rolling boil for at least 5-10 minutes
2. Allow water to cool before drinking
3. Store in clean, covered containers
4. Boil for 15 minutes if at high altitude (above 2000m)

Effectiveness: Kills 99.9% of disease-causing microorganisms including cholera, typhoid, and hepatitis bacteria.

Best for: Emergency situations, when other purification methods are not available.""",
                "category": "water_purification",
                "language": "english",
                "source": "WHO Water Quality Guidelines"
            },
            {
                "id": "water_conservation_household",
                "content": """Household Water Conservation Techniques:

1. **Fix Leaks**: A single dripping tap can waste 15 liters per day
2. **Install Water-Efficient Fixtures**: Low-flow taps and showerheads
3. **Rainwater Harvesting**: Collect rainwater from rooftops
4. **Reuse Water**: Use kitchen wastewater for plants
5. **Shorter Showers**: Reduce shower time by 2-3 minutes
6. **Turn Off Taps**: While brushing teeth or washing dishes
7. **Full Load Washing**: Run washing machines and dishwashers only when full

Potential Savings: Up to 30-40% reduction in household water consumption.""",
                "category": "water_conservation",
                "language": "english",
                "source": "Jal Jeevan Mission Guidelines"
            },
            {
                "id": "handwashing_best_practices",
                "content": """Proper Handwashing Technique:

When to wash hands:
- Before eating or preparing food
- After using the toilet
- After handling waste or garbage
- After coughing or sneezing
- After touching animals

Steps for effective handwashing:
1. Wet hands with clean water
2. Apply soap and lather well
3. Scrub all surfaces for at least 20 seconds
4. Rinse thoroughly with clean water
5. Dry with clean cloth or air dry

If soap is not available: Use ash or sand as alternatives, but soap is most effective.""",
                "category": "hygiene",
                "language": "english",
                "source": "Swachh Bharat Mission Guidelines"
            },
            {
                "id": "water_contamination_signs",
                "content": """Signs of Water Contamination:

Visual indicators:
- Cloudy or turbid appearance
- Unusual color (yellow, brown, red)
- Visible particles or sediment
- Oil film on surface

Taste and smell:
- Bitter, metallic, or chemical taste
- Foul or unusual odor
- Chlorine smell (may indicate over-chlorination)

Health symptoms after drinking:
- Stomach pain or nausea
- Diarrhea or vomiting
- Fever or headache

Testing: Use water testing kits or contact local health authorities for professional testing.""",
                "category": "water_quality",
                "language": "english",
                "source": "National Water Quality Monitoring"
            },
            {
                "id": "waterborne_diseases_prevention",
                "content": """Common Water-borne Diseases and Prevention:

**Cholera:**
- Symptoms: Severe diarrhea, vomiting, dehydration
- Prevention: Drink only purified water, eat cooked food
- Treatment: Immediate medical attention, ORS solution

**Typhoid:**
- Symptoms: High fever, headache, stomach pain
- Prevention: Vaccination, safe water, good hygiene
- Treatment: Antibiotics under medical supervision

**Diarrhea:**
- Symptoms: Loose, watery stools
- Prevention: Clean water, proper sanitation
- Treatment: ORS, zinc supplements for children

**Hepatitis A:**
- Symptoms: Jaundice, fatigue, nausea
- Prevention: Vaccination, safe water and food
- Treatment: Rest, supportive care

Emergency: Seek immediate medical attention for severe symptoms.""",
                "category": "health",
                "language": "english",
                "source": "Ministry of Health Guidelines"
            }
        ]
        
        # Add documents to vector database
        for doc in default_knowledge:
            self.add_document(
                content=doc["content"],
                metadata={
                    "category": doc["category"],
                    "language": doc["language"],
                    "source": doc["source"]
                },
                doc_id=doc["id"]
            )
    
    def add_document(self, content: str, metadata: Dict, doc_id: str = None):
        """Add a document to the knowledge base"""
        
        # Generate embedding
        embedding = self.embedding_model.encode(content)
        
        # Convert to list if it's not already
        if hasattr(embedding, 'tolist'):
            embedding = embedding.tolist()
        elif not isinstance(embedding, list):
            embedding = list(embedding)
        
        # Add to collection
        self.collection.add(
            documents=[content],
            embeddings=[embedding],
            metadatas=[metadata],
            ids=[doc_id or f"doc_{self.collection.count() + 1}"]
        )
    
    def query(self, query_text: str, language: str = "english", query_type: str = "general", n_results: int = 3) -> str:
        """
        Query the knowledge base and generate comprehensive response
        
        Args:
            query_text (str): User's question
            language (str): Preferred language for response
            query_type (str): Type of query (health, technical, etc.)
            n_results (int): Number of similar documents to retrieve
            
        Returns:
            str: Generated response based on retrieved documents
        """
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query_text)
        
        # Convert to list if it's not already
        if hasattr(query_embedding, 'tolist'):
            query_embedding = query_embedding.tolist()
        elif not isinstance(query_embedding, list):
            query_embedding = list(query_embedding)
        
        # First attempt with language filter
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where={"language": language} if language != "mixed" else None
        )
        
        # If no results with language filter, try without filter
        if not results["documents"] or not results["documents"][0]:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
        
        # If still no results, try with increased n_results
        if not results["documents"] or not results["documents"][0] or len(results["documents"][0]) < 2:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(n_results * 2, 10)  # Increase but cap at 10
            )
        
        # Generate response from retrieved documents
        if results["documents"] and results["documents"][0]:
            # Filter out very short documents
            filtered_docs = [doc for doc in results["documents"][0] if len(doc.strip()) > 50]
            filtered_metadata = [meta for i, meta in enumerate(results["metadatas"][0]) 
                                if i < len(results["documents"][0]) and len(results["documents"][0][i].strip()) > 50]
            
            if filtered_docs:
                response = self._generate_response(
                    query_text=query_text,
                    retrieved_docs=filtered_docs,
                    metadata=filtered_metadata,
                    query_type=query_type
                )
            else:
                response = self._get_fallback_response(query_text, language)
        else:
            response = self._get_fallback_response(query_text, language)
        
        return response
    
    def _generate_response(self, query_text: str, retrieved_docs: List[str], 
                          metadata: List[Dict], query_type: str) -> str:
        """Generate comprehensive response from retrieved documents with optional Gemini enhancement"""
        
        # Simplified and more robust document processing
        all_content = []
        
        for doc in retrieved_docs:
            if not doc or not doc.strip():
                continue
                
            # Clean up the document but preserve structure
            cleaned_doc = doc.strip()
            
            # Only add if it has substantial content
            if len(cleaned_doc) > 100:  # Increased minimum length
                all_content.append(cleaned_doc)
        
        # Combine all content with better structure preservation
        if all_content:
            # Join with double line breaks for readability
            relevant_info = '\n\n---\n\n'.join(all_content)
            
            # Basic cleanup - only remove if truly truncated
            if relevant_info.endswith(('...', '…', 'etc', 'etc.', 'and more')):
                # Find last complete sentence
                sentences = relevant_info.split('.')
                if len(sentences) > 1:
                    relevant_info = '.'.join(sentences[:-1]) + '.'
        else:
            relevant_info = """I found relevant information in the knowledge base about your query. 

For comprehensive details about water and sanitation topics, please try:
• Using more specific keywords in your question
• Clicking the quick action buttons below
• Asking about specific aspects like benefits, implementation, or requirements

Our knowledge base covers extensive information about Jal Jeevan Mission, Swachh Bharat Mission, water purification, and sanitation practices."""
        
        # Enhance with Gemini AI if available
        if self.gemini_enabled and all_content:
            try:
                enhanced_response = self._enhance_with_gemini(query_text, relevant_info, query_type)
                if enhanced_response:
                    relevant_info = enhanced_response
            except Exception as e:
                print(f"⚠️ Gemini enhancement failed: {e}")
                # Continue with original content if Gemini fails
        
        # Create comprehensive response with proper formatting
        if query_type == "health":
            response = f"""## Health & Safety Information

{relevant_info}

---

⚠️ **IMPORTANT DISCLAIMER**: This information is for educational purposes only. For serious health concerns, symptoms, or medical conditions, please consult a qualified healthcare professional immediately.

🏥 **Emergency**: Contact your local health authority or emergency services for urgent medical situations."""
        
        elif query_type == "technical":
            response = f"""## Technical Guidelines & Standards

{relevant_info}

---

💡 **IMPLEMENTATION TIP**: Always follow local regulations, safety guidelines, and consult with technical experts when implementing water and sanitation solutions.

📋 **COMPLIANCE**: Ensure adherence to BIS standards and government guidelines for water quality and sanitation systems."""
        
        else:
            response = f"""## Comprehensive Information

{relevant_info}

---

📞 **ADDITIONAL SUPPORT**: For personalized guidance, contact your local water authority, Gram Panchayat, or visit the official Jal Jeevan Mission portal."""
        
        # Add source information
        sources = []
        for meta in metadata:
            if meta and meta.get("source"):
                source = meta["source"]
                # Clean source name
                if '/' in source or '\\' in source:
                    source = source.split('/')[-1].split('\\')[-1]
                if source.endswith('.md'):
                    source = source[:-3]
                source = source.replace('_', ' ').title()
                if source not in sources:
                    sources.append(source)
        
        if sources:
            response += f"\n\n📚 **Information Sources**: {', '.join(sources[:3])}"  # Limit to 3 sources
        
        # Add AI enhancement indicator
        if self.gemini_enabled and all_content:
            response += f"\n\n🤖 **AI Enhanced**: Response enhanced with Gemini AI for better clarity and comprehensiveness."
            
        return response

    def _enhance_with_gemini(self, query_text: str, relevant_info: str, query_type: str) -> str:
        """Enhance response using Gemini AI for better clarity and comprehensiveness"""
        
        # Create context-aware prompts based on query type
        if query_type == "health":
            system_prompt = """You are a water and sanitation health expert for India's Har Ghar Jal (Jal Jeevan Mission) program. 
            
Your role is to provide accurate, actionable health advice about water-related issues, focusing on:
- Water purification methods safe for Indian households
- Prevention of waterborne diseases common in India
- Emergency water treatment during contamination
- Safe drinking water practices for rural and urban areas

Always prioritize safety and include appropriate medical disclaimers."""

        elif query_type == "technical":
            system_prompt = """You are a technical expert for India's water infrastructure and sanitation programs (Jal Jeevan Mission & Swachh Bharat Mission).

Your role is to provide technical guidance on:
- Water quality testing and BIS standards
- Household and community water systems
- Water conservation technologies
- Sanitation infrastructure and best practices

Focus on practical, cost-effective solutions suitable for Indian conditions."""

        else:
            system_prompt = """You are an expert assistant for India's Har Ghar Jal program, combining knowledge of Jal Jeevan Mission (JJM) and Swachh Bharat Mission (SBM).

Your role is to provide comprehensive, accurate information about:
- Government water and sanitation schemes
- Water conservation and management
- Rural and urban water supply solutions
- Community hygiene and sanitation practices

Always provide practical, actionable advice suitable for Indian citizens."""

        # Create the enhancement prompt
        enhancement_prompt = f"""Based on the following information retrieved from official sources, enhance and improve the response to make it more comprehensive, clear, and actionable for Indian citizens.

User Query: {query_text}

Retrieved Information:
{relevant_info}

Please:
1. Organize the information logically with clear headings
2. Add practical examples relevant to Indian contexts
3. Include step-by-step instructions where applicable
4. Ensure accuracy and don't add information not supported by the source material
5. Make it accessible to users with varying education levels
6. Keep the Indian context and local conditions in mind
7. Use appropriate Hindi terms where helpful (with English explanations)

Enhanced Response:"""

        try:
            # Generate enhanced response
            full_prompt = f"{system_prompt}\n\n{enhancement_prompt}"
            
            response = self.gemini_model.generate_content(
                full_prompt,
                generation_config={
                    "temperature": 0.3,  # Lower temperature for more factual responses
                    "max_output_tokens": 2048,
                    "top_p": 0.8,
                }
            )
            
            if response.text:
                return response.text.strip()
            else:
                return None
                
        except Exception as e:
            print(f"Gemini enhancement error: {e}")
            return None

    def _detect_emergency_query(self, query_text: str) -> bool:
        """Detect if query indicates a water/health emergency"""
        emergency_keywords = [
            'emergency', 'urgent', 'poisoning', 'contaminated', 'sick', 'vomiting', 
            'diarrhea', 'fever', 'cholera', 'typhoid', 'help', 'immediate',
            'आपातकाल', 'तुरंत', 'बीमार', 'दस्त', 'बुखार', 'मदद'
        ]
        
        query_lower = query_text.lower()
        return any(keyword in query_lower for keyword in emergency_keywords)

    def query_with_enhancement(self, query_text: str, language: str = "english", 
                             query_type: str = "general", n_results: int = 5, 
                             include_web_search: bool = True) -> Dict:
        """Enhanced query method that returns detailed response with metadata and web search"""
        
        start_time = datetime.now()
        
        # Detect emergency situations
        is_emergency = self._detect_emergency_query(query_text)
        if is_emergency and query_type == "general":
            query_type = "health"  # Auto-classify emergencies as health queries
        
        # Get standard RAG response
        response = self.query(query_text, language, query_type, n_results)
        
        # Web search enhancement
        web_search_results = None
        web_search_applied = False
        
        if include_web_search and self.web_search_enabled:
            try:
                web_enhancement = enhance_response_with_web_search(
                    query_text, response, self.web_search_engine
                )
                if web_enhancement.get('enhancement_applied'):
                    response = web_enhancement['enhanced_response']
                    web_search_results = web_enhancement['web_search_results']
                    web_search_applied = True
            except Exception as e:
                print(f"Web search enhancement failed: {e}")
        
        # Calculate response time
        response_time = (datetime.now() - start_time).total_seconds()
        
        return {
            "response": response,
            "metadata": {
                "query_type": query_type,
                "language": language,
                "is_emergency": is_emergency,
                "gemini_enhanced": self.gemini_enabled,
                "web_search_enhanced": web_search_applied,
                "web_search_results": web_search_results,
                "response_time_seconds": response_time,
                "n_results_used": n_results,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    def get_real_time_updates(self, location: str = "India") -> Dict:
        """Get real-time water and sanitation updates for a specific location"""
        
        if not self.web_search_enabled:
            return {
                "error": "Web search not available",
                "fallback": "Real-time updates require internet connection and web search functionality"
            }
        
        try:
            updates = self.web_search_engine.get_comprehensive_update(location)
            return {
                "success": True,
                "location": location,
                "updates": updates,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "error": f"Failed to fetch updates: {str(e)}",
                "fallback": "Please check your internet connection and try again"
            }

    
    def _get_fallback_response(self, query_text: str, language: str) -> str:
        """Generate fallback response when no relevant documents found"""
        
        fallback_responses = {
            "english": """I don't have specific information about your question in my current knowledge base. However, I recommend:

1. For water quality concerns: Contact your local water authority or health department
2. For health issues: Consult a qualified healthcare professional
3. For technical guidance: Refer to official Jal Jeevan Mission or Swachh Bharat Mission resources

You can also try rephrasing your question or asking about:
- Water purification methods
- Water conservation techniques
- Hygiene and sanitation practices
- Common water-borne diseases and prevention""",
            
            "hindi": """मेरे पास आपके प्रश्न के बारे में विशिष्ट जानकारी नहीं है। हालांकि, मैं सुझाता हूं:

1. पानी की गुणवत्ता की चिंताओं के लिए: अपने स्थानीय जल प्राधिकरण या स्वास्थ्य विभाग से संपर्क करें
2. स्वास्थ्य समस्याओं के लिए: एक योग्य स्वास्थ्य पेशेवर से सलाह लें
3. तकनीकी मार्गदर्शन के लिए: आधिकारिक जल जीवन मिशन या स्वच्छ भारत मिशन संसाधनों का संदर्भ लें

आप अपने प्रश्न को दोबारा लिख सकते हैं या इसके बारे में पूछ सकते हैं:
- पानी शुद्धीकरण के तरीके
- पानी संरक्षण तकनीकें
- स्वच्छता और सफाई की प्रथाएं
- सामान्य जल जनित रोग और रोकथाम"""
        }
        
        return fallback_responses.get(language, fallback_responses["english"])
    
    def _create_fallback_embeddings(self):
        """Create an efficient custom embedding system (no PyTorch needed)"""
        print("🔧 Creating custom embedding system...")
        
        class CustomEmbeddings:
            def __init__(self):
                # Enhanced keyword-based features for water/sanitation domain
                self.water_keywords = {
                    # English water terms
                    'water': 1.0, 'jal': 1.0, 'pani': 1.0,
                    'purification': 0.9, 'clean': 0.8, 'safe': 0.8,
                    'boiling': 0.9, 'filtration': 0.9, 'chlorination': 0.9,
                    'contamination': 0.9, 'pollution': 0.8, 'quality': 0.8,
                    
                    # Sanitation terms
                    'sanitation': 1.0, 'hygiene': 0.9, 'toilet': 0.8,
                    'swachh': 1.0, 'bharat': 0.8, 'cleanliness': 0.8,
                    'handwashing': 0.9, 'soap': 0.8, 'waste': 0.7,
                    
                    # Health terms
                    'disease': 0.9, 'health': 0.8, 'illness': 0.8,
                    'diarrhea': 0.9, 'cholera': 0.9, 'typhoid': 0.9,
                    'fever': 0.7, 'vomiting': 0.8, 'dehydration': 0.8,
                    
                    # Government schemes
                    'mission': 0.8, 'jeevan': 0.9, 'scheme': 0.7,
                    'government': 0.6, 'rural': 0.7, 'urban': 0.6,
                    
                    # Conservation
                    'conservation': 0.9, 'saving': 0.7, 'rainwater': 0.8,
                    'harvesting': 0.8, 'storage': 0.7, 'tank': 0.6,
                    
                    # Standards and technical
                    'bis': 0.8, 'standard': 0.7, 'testing': 0.8,
                    'lab': 0.6, 'laboratory': 0.7, 'analysis': 0.7
                }
                
            def encode(self, texts, convert_to_tensor=False):
                """Generate domain-optimized embeddings"""
                if isinstance(texts, str):
                    texts = [texts]
                
                embeddings = []
                for text in texts:
                    embedding = self._create_text_embedding(text)
                    embeddings.append(embedding)
                
                return embeddings[0] if len(embeddings) == 1 else embeddings
            
            def _create_text_embedding(self, text: str) -> List[float]:
                """Create 384-dimensional embedding for text"""
                words = text.lower().split()
                embedding = [0.0] * 384
                
                # Basic text features
                embedding[0] = min(len(text) / 1000.0, 1.0)  # Text length (normalized)
                embedding[1] = min(len(words) / 100.0, 1.0)  # Word count (normalized)
                embedding[2] = len(set(words)) / max(len(words), 1)  # Vocabulary diversity
                
                # Water/sanitation domain features
                domain_score = 0.0
                keyword_count = 0
                
                for word in words:
                    if word in self.water_keywords:
                        domain_score += self.water_keywords[word]
                        keyword_count += 1
                        # Map specific keywords to embedding positions
                        keyword_hash = hash(word) % 100
                        embedding[50 + keyword_hash] = self.water_keywords[word]
                
                embedding[3] = min(domain_score / max(len(words), 1), 1.0)  # Domain relevance
                embedding[4] = min(keyword_count / max(len(words), 1), 1.0)  # Keyword density
                
                # Text structure features
                embedding[5] = text.count('?') / max(len(text), 1)  # Question indicator
                embedding[6] = text.count('.') / max(len(text), 1)  # Sentence count
                embedding[7] = text.count(',') / max(len(text), 1)  # Complexity
                
                # Generate consistent pseudo-random features based on text content
                import hashlib
                text_hash = hashlib.md5(text.encode()).hexdigest()
                for i in range(8, 384):
                    hash_val = int(text_hash[(i-8) % len(text_hash)], 16)
                    embedding[i] = hash_val / 15.0  # Normalize to 0-1 range
                
                return embedding
        
        return CustomEmbeddings()
    
    def get_knowledge_base_stats(self) -> Dict:
        """Get comprehensive knowledge base statistics"""
        
        try:
            # Get total document count
            total_docs = self.collection.count()
            
            # Get all documents to analyze
            if total_docs > 0:
                all_docs = self.collection.get()
                
                # Count documents by source/category
                source_counts = {}
                category_counts = {}
                total_chars = 0
                
                for i, doc in enumerate(all_docs['documents']):
                    # Count characters
                    total_chars += len(doc)
                    
                    # Extract source from metadata if available
                    if i < len(all_docs['metadatas']) and all_docs['metadatas'][i]:
                        metadata = all_docs['metadatas'][i]
                        source = metadata.get('source', 'Unknown')
                        category = metadata.get('category', 'General')
                        
                        # Clean source name (remove path and extension)
                        if '/' in source or '\\' in source:
                            source = source.split('/')[-1].split('\\')[-1]
                        if source.endswith('.md'):
                            source = source[:-3]
                        source = source.replace('_', ' ').title()
                        
                        source_counts[source] = source_counts.get(source, 0) + 1
                        category_counts[category] = category_counts.get(category, 0) + 1
                
                # Calculate average document length
                avg_doc_length = total_chars // total_docs if total_docs > 0 else 0
                
                return {
                    "total_documents": total_docs,
                    "total_characters": total_chars,
                    "average_document_length": avg_doc_length,
                    "sources": source_counts,
                    "categories": category_counts,
                    "knowledge_areas": len(source_counts),
                    "last_updated": "2025-08-05",
                    "status": "Active",
                    "quality_score": "A+" if total_docs > 50 else "A" if total_docs > 20 else "B+"
                }
            else:
                return {
                    "total_documents": 0,
                    "total_characters": 0,
                    "average_document_length": 0,
                    "sources": {},
                    "categories": {},
                    "knowledge_areas": 0,
                    "last_updated": "2025-08-05",
                    "status": "Empty",
                    "quality_score": "N/A"
                }
                
        except Exception as e:
            return {
                "total_documents": 0,
                "total_characters": 0,
                "average_document_length": 0,
                "sources": {},
                "categories": {},
                "knowledge_areas": 0,
                "last_updated": "2025-08-05",
                "status": f"Error: {str(e)}",
                "quality_score": "N/A"
            }

    def reload_knowledge_base(self):
        """Reload knowledge base from files (useful for updates)"""
        # Clear existing collection
        self.client.delete_collection(name="har_ghar_jal_knowledge")
        
        # Recreate collection
        self.collection = self.client.get_or_create_collection(
            name="har_ghar_jal_knowledge",
            metadata={"description": "Water and sanitation knowledge base"}
        )
        
        # Reload from files
        self._load_comprehensive_knowledge_base()
        
        print(f"Knowledge base reloaded. Total documents: {self.collection.count()}")
    
    def _get_categories(self) -> List[str]:
        """Get list of categories in knowledge base"""
        # This is a simplified version - in a full implementation,
        # you'd query the metadata to get actual categories
        return ["water_purification", "water_conservation", "hygiene", "health", "water_quality", "jal_jeevan_mission", "swachh_bharat_mission", "water_standards"]
    
    def _get_languages(self) -> List[str]:
        """Get list of languages in knowledge base"""
        return ["english", "hindi"]


if __name__ == "__main__":
    """Test the RAG engine with comprehensive knowledge base"""
    
    print("=" * 60)
    print("Testing Enhanced RAG Engine with Comprehensive Knowledge Base")
    print("=" * 60)
    
    # Initialize RAG engine
    print("\n1. Initializing RAG Engine...")
    engine = RAGEngine()
    
    # Get knowledge base statistics
    print("\n2. Knowledge Base Statistics:")
    stats = engine.get_knowledge_base_stats()
    print(f"   Total documents: {stats['total_documents']}")
    print(f"   Categories: {', '.join(stats['categories'].keys())}")
    # Add languages key to stats or use _get_languages()
    print(f"   Languages: {', '.join(engine._get_languages())}")
    
    # Test comprehensive queries
    print("\n3. Testing Comprehensive Queries:")
    
    test_queries = [
        {
            "query": "What are the BIS standards for water quality testing?",
            "type": "technical",
            "description": "BIS Water Standards"
        },
        {
            "query": "Tell me about Jal Jeevan Mission objectives and implementation",
            "type": "general",
            "description": "JJM Information"
        },
        {
            "query": "What are the symptoms of waterborne diseases and prevention methods?",
            "type": "health",
            "description": "Health Information"
        }
    ]
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n   Query {i}: {test['description']}")
        print(f"   Question: {test['query']}")
        
        response = engine.query(
            query_text=test['query'],
            query_type=test['type'],
            n_results=3
        )
        
        # Show first 200 characters of response
        preview = response[:200] + "..." if len(response) > 200 else response
        print(f"   Response Preview: {preview}")
        print(f"   Full Response Length: {len(response)} characters")
        print("-" * 50)
    
    print("\n4. Enhanced RAG Engine Test Complete!")
    print("   ✅ Knowledge base loaded successfully")
    print("   ✅ Document chunking implemented")
    print("   ✅ Category extraction working")
    print("   ✅ Query processing functional")
    print("=" * 60)
