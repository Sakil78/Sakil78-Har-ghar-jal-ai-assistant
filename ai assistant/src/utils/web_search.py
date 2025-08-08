"""
Web Search Integration for Har Ghar Jal AI Assistant
Provides real-time information retrieval for water quality reports, news, and government updates
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
import re
from urllib.parse import quote_plus

class WebSearchEngine:
    """
    Web search engine for retrieving real-time water and sanitation information
    Uses DuckDuckGo Instant Answer API (free, no API key required)
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Government and reliable sources for water information
        self.trusted_domains = [
            'jalshakti-dowr.gov.in',
            'swachhbharatmission.gov.in',
            'nic.in',
            'pib.gov.in',
            'who.int',
            'cpcb.nic.in',
            'cgwb.gov.in',
            'indiawater.gov.in'
        ]
        
        # Search patterns for different types of queries
        self.search_patterns = {
            'water_quality': [
                'water quality report {location}',
                'drinking water test results {location}',
                'water contamination {location}'
            ],
            'government_schemes': [
                'Jal Jeevan Mission latest updates',
                'Swachh Bharat Mission news',
                'water scheme application {location}'
            ],
            'health_alerts': [
                'water borne disease outbreak India',
                'cholera typhoid alert India',
                'water safety advisory India'
            ],
            'conservation_news': [
                'water conservation India news',
                'drought flood alert India',
                'groundwater depletion India'
            ]
        }
    
    def search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Search using DuckDuckGo Instant Answer API (free)
        """
        try:
            # DuckDuckGo Instant Answer API
            url = "https://api.duckduckgo.com/"
            params = {
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            data = response.json()
            
            results = []
            
            # Extract instant answer if available
            if data.get('Abstract'):
                results.append({
                    'title': data.get('Heading', 'Information'),
                    'snippet': data.get('Abstract', ''),
                    'url': data.get('AbstractURL', ''),
                    'source': data.get('AbstractSource', 'DuckDuckGo'),
                    'type': 'instant_answer'
                })
            
            # Extract related topics
            for topic in data.get('RelatedTopics', [])[:max_results]:
                if isinstance(topic, dict) and topic.get('Text'):
                    results.append({
                        'title': topic.get('FirstURL', '').split('/')[-1].replace('_', ' '),
                        'snippet': topic.get('Text', ''),
                        'url': topic.get('FirstURL', ''),
                        'source': 'Wikipedia',
                        'type': 'related_topic'
                    })
            
            return results[:max_results]
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []
    
    def search_government_sites(self, query: str) -> List[Dict]:
        """
        Search specifically on government websites for official information
        """
        results = []
        
        for domain in self.trusted_domains[:3]:  # Limit to avoid too many requests
            try:
                search_query = f"site:{domain} {query}"
                # Use Google search with site restriction (fallback method)
                google_url = f"https://www.google.com/search?q={quote_plus(search_query)}"
                
                response = self.session.get(google_url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract search results (simplified)
                for result in soup.find_all('div', {'class': 'g'})[:2]:
                    title_elem = result.find('h3')
                    snippet_elem = result.find('span', {'class': 'aCOpRe'})
                    link_elem = result.find('a')
                    
                    if title_elem and link_elem:
                        results.append({
                            'title': title_elem.get_text(),
                            'snippet': snippet_elem.get_text() if snippet_elem else '',
                            'url': link_elem.get('href', ''),
                            'source': domain,
                            'type': 'government'
                        })
                
                time.sleep(1)  # Respectful delay
                
            except Exception as e:
                print(f"Government site search error for {domain}: {e}")
                continue
        
        return results
    
    def get_water_quality_updates(self, location: str = "India") -> Dict:
        """
        Get latest water quality reports and updates
        """
        queries = [
            f"water quality report {location} 2024",
            f"drinking water safety {location}",
            f"water contamination alerts {location}"
        ]
        
        all_results = []
        for query in queries:
            results = self.search_duckduckgo(query, max_results=3)
            all_results.extend(results)
            time.sleep(0.5)  # Rate limiting
        
        return {
            'category': 'Water Quality Updates',
            'location': location,
            'timestamp': datetime.now().isoformat(),
            'results': all_results[:8],  # Limit total results
            'summary': self._generate_summary(all_results, 'water quality')
        }
    
    def get_government_scheme_updates(self) -> Dict:
        """
        Get latest updates on Jal Jeevan Mission and Swachh Bharat Mission
        """
        queries = [
            "Jal Jeevan Mission latest news 2024",
            "Swachh Bharat Mission updates",
            "water scheme application process India"
        ]
        
        all_results = []
        for query in queries:
            results = self.search_duckduckgo(query, max_results=3)
            gov_results = self.search_government_sites(query)
            all_results.extend(results + gov_results)
            time.sleep(0.5)
        
        return {
            'category': 'Government Scheme Updates',
            'timestamp': datetime.now().isoformat(),
            'results': all_results[:10],
            'summary': self._generate_summary(all_results, 'government schemes')
        }
    
    def get_health_alerts(self) -> Dict:
        """
        Get health alerts related to water-borne diseases
        """
        queries = [
            "water borne disease outbreak India 2024",
            "cholera typhoid alert India",
            "drinking water safety advisory"
        ]
        
        all_results = []
        for query in queries:
            results = self.search_duckduckgo(query, max_results=3)
            all_results.extend(results)
            time.sleep(0.5)
        
        return {
            'category': 'Health Alerts',
            'timestamp': datetime.now().isoformat(),
            'results': all_results[:6],
            'summary': self._generate_summary(all_results, 'health alerts'),
            'urgency': self._assess_urgency(all_results)
        }
    
    def search_contextual(self, query: str, context_type: str = 'general') -> Dict:
        """
        Perform contextual search based on query type
        """
        # Determine search strategy based on context
        if any(word in query.lower() for word in ['quality', 'contamination', 'test', 'report']):
            return self.get_water_quality_updates()
        elif any(word in query.lower() for word in ['jjm', 'mission', 'scheme', 'application']):
            return self.get_government_scheme_updates()
        elif any(word in query.lower() for word in ['disease', 'outbreak', 'sick', 'health', 'emergency']):
            return self.get_health_alerts()
        else:
            # General search
            results = self.search_duckduckgo(query, max_results=5)
            return {
                'category': 'General Information',
                'query': query,
                'timestamp': datetime.now().isoformat(),
                'results': results,
                'summary': self._generate_summary(results, 'general')
            }
    
    def _generate_summary(self, results: List[Dict], category: str) -> str:
        """
        Generate a summary of search results
        """
        if not results:
            return "No recent information found."
        
        summaries = []
        for result in results[:3]:  # Top 3 results
            if result.get('snippet'):
                summaries.append(result['snippet'][:100] + "...")
        
        if category == 'water quality':
            prefix = "Latest water quality information: "
        elif category == 'government schemes':
            prefix = "Government scheme updates: "
        elif category == 'health alerts':
            prefix = "Health and safety alerts: "
        else:
            prefix = "Recent information: "
        
        return prefix + " | ".join(summaries[:2])
    
    def _assess_urgency(self, results: List[Dict]) -> str:
        """
        Assess urgency level for health-related results
        """
        urgent_keywords = ['outbreak', 'emergency', 'alert', 'warning', 'critical']
        
        for result in results:
            text = (result.get('title', '') + ' ' + result.get('snippet', '')).lower()
            if any(keyword in text for keyword in urgent_keywords):
                return 'high'
        
        return 'normal'
    
    def get_comprehensive_update(self, location: str = "India") -> Dict:
        """
        Get comprehensive update combining all information types
        """
        return {
            'timestamp': datetime.now().isoformat(),
            'location': location,
            'water_quality': self.get_water_quality_updates(location),
            'government_schemes': self.get_government_scheme_updates(),
            'health_alerts': self.get_health_alerts()
        }

# Integration functions for RAG engine
def enhance_response_with_web_search(query: str, base_response: str, web_search_engine: WebSearchEngine) -> Dict:
    """
    Enhance RAG response with real-time web search information
    """
    try:
        # Get contextual search results
        search_results = web_search_engine.search_contextual(query)
        
        # Format enhanced response
        enhanced_response = base_response
        
        if search_results.get('results'):
            enhanced_response += "\n\n🌐 **Latest Information:**\n"
            enhanced_response += search_results.get('summary', '')
            
            # Add recent sources
            enhanced_response += "\n\n📰 **Recent Sources:**"
            for i, result in enumerate(search_results['results'][:3], 1):
                if result.get('title') and result.get('url'):
                    enhanced_response += f"\n{i}. {result['title']}"
                    if result.get('source'):
                        enhanced_response += f" - {result['source']}"
        
        return {
            'enhanced_response': enhanced_response,
            'web_search_results': search_results,
            'enhancement_applied': True
        }
        
    except Exception as e:
        print(f"Web search enhancement error: {e}")
        return {
            'enhanced_response': base_response,
            'web_search_results': None,
            'enhancement_applied': False,
            'error': str(e)
        }
