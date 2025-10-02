"""
LLM mapping module for Ad-Compliance Scanner
Uses DeepSeek API to analyze and map text to health claims
"""

import os
import json
import logging
from typing import Dict, List, Any
import requests

logger = logging.getLogger(__name__)

class LLMMapper:
    def __init__(self):
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        self.model = "deepseek-chat"
        if not self.api_key:
            logger.warning("DeepSeek API key not found. Using placeholder implementation.")
    
    def analyze_and_map_claims(self, input_data: Dict[str, Any], claims_database: List[Dict]) -> Dict[str, Any]:
        """
        Analyze combined text and map to health claims using DeepSeek
        
        Args:
            input_data: {
                'ocr_text': str,
                'stt_text': str, 
                'headlines': str,
                'ad_copy': str,
                'cta': str,
                'target_countries': List[str]
            }
            claims_database: List of claim objects from database
        
        Returns:
            {
                'detected_phrases': List[Dict],
                'summary': str,
                'confidence_scores': Dict,
                'processing_notes': str
            }
        """
        try:
            if self.api_key:
                return self._analyze_with_deepseek(input_data, claims_database)
            else:
                return self._analyze_placeholder(input_data, claims_database)
        except Exception as e:
            logger.error(f"Error in LLM analysis: {e}")
            return {
                'detected_phrases': [],
                'summary': f"Error during analysis: {str(e)}",
                'confidence_scores': {},
                'processing_notes': f"LLM processing failed: {str(e)}"
            }
    
    def _analyze_with_deepseek(self, input_data: Dict[str, Any], claims_database: List[Dict]) -> Dict[str, Any]:
        """
        Analyze using DeepSeek API
        """
        try:
            # Prepare the prompt
            prompt = self._build_analysis_prompt(input_data, claims_database)
            
            # Call DeepSeek API
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'model': self.model,
                'messages': [
                    {
                        'role': 'system',
                        'content': self._get_system_prompt()
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                'temperature': 0.1,
                'max_tokens': 2000
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            # Parse the JSON response
            try:
                parsed_result = json.loads(content)
                return self._format_analysis_result(parsed_result)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return self._format_text_response(content)
                
        except Exception as e:
            logger.error(f"DeepSeek API error: {e}")
            return self._analyze_placeholder(input_data, claims_database)
    
    def _analyze_placeholder(self, input_data: Dict[str, Any], claims_database: List[Dict]) -> Dict[str, Any]:
        """
        Placeholder implementation when API is not available
        """
        try:
            # Combine all text sources
            combined_text = []
            for key, value in input_data.items():
                if key != 'target_countries' and value:
                    combined_text.append(f"{key}: {value}")
            
            full_text = '\n'.join(combined_text)
            
            # Simple keyword matching for demonstration
            detected_phrases = []
            
            # Look for common health claim keywords
            health_keywords = ['supports', 'helps', 'improves', 'enhances', 'reduces', 'maintains', 'promotes']
            
            for keyword in health_keywords:
                if keyword.lower() in full_text.lower():
                    detected_phrases.append({
                        'phrase': f"Contains keyword: {keyword}",
                        'normalized_claim': f"Sample claim containing '{keyword}'",
                        'confidence': 0.7,
                        'dosage_detected': 'Not specified',
                        'classification': 'claim',
                        'source': 'keyword_detection'
                    })
            
            # If no keywords found, add a generic detection
            if not detected_phrases:
                detected_phrases.append({
                    'phrase': 'No specific health claims detected',
                    'normalized_claim': 'General promotional content',
                    'confidence': 0.5,
                    'dosage_detected': 'None',
                    'classification': 'promo',
                    'source': 'placeholder_analysis'
                })
            
            return {
                'detected_phrases': detected_phrases,
                'summary': f"Placeholder analysis of {len(combined_text)} text sources. Found {len(detected_phrases)} potential claims.",
                'confidence_scores': {
                    'overall_confidence': 0.6,
                    'claim_detection': 0.7,
                    'classification': 0.5
                },
                'processing_notes': 'This is placeholder analysis. Configure DeepSeek API for real claim mapping.'
            }
            
        except Exception as e:
            logger.error(f"Placeholder analysis error: {e}")
            return {
                'detected_phrases': [],
                'summary': f"Placeholder analysis failed: {str(e)}",
                'confidence_scores': {},
                'processing_notes': f"Error in placeholder analysis: {str(e)}"
            }
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for DeepSeek"""
        return """You are an EU health-claim compliance assistant specialized in analyzing advertising content for regulatory compliance.

Your task is to:
1. Analyze all provided text (OCR, speech-to-text, headlines, ad copy, CTA)
2. Identify health claim-like phrases and promotional content
3. Map detected phrases to the closest authorized claims in the database
4. Classify each snippet as 'claim', 'promo', or 'irrelevant'
5. Extract dosage information where present
6. Provide confidence scores for your analysis

Return your analysis as a JSON object with this structure:
{
    "detected_phrases": [
        {
            "phrase": "exact text snippet detected",
            "normalized_claim": "closest matching authorized claim",
            "confidence": 0.0-1.0,
            "dosage_detected": "extracted dosage or 'Not specified'",
            "classification": "claim|promo|irrelevant",
            "source": "ocr|stt|headlines|ad_copy|cta"
        }
    ],
    "summary": "human-readable summary of findings",
    "confidence_scores": {
        "overall_confidence": 0.0-1.0,
        "claim_detection": 0.0-1.0,
        "classification": 0.0-1.0
    },
    "processing_notes": "any important notes about the analysis"
}

Be conservative in claim detection - only flag text that clearly relates to health benefits or functional claims."""
    
    def _build_analysis_prompt(self, input_data: Dict[str, Any], claims_database: List[Dict]) -> str:
        """Build the analysis prompt for DeepSeek"""
        
        # Combine all text sources
        text_sources = []
        for key, value in input_data.items():
            if key != 'target_countries' and value:
                text_sources.append(f"{key.upper()}:\n{value}\n")
        
        combined_text = '\n'.join(text_sources)
        
        # Prepare claims database sample (limit to avoid token limits)
        claims_sample = claims_database[:20] if len(claims_database) > 20 else claims_database
        claims_text = json.dumps(claims_sample, indent=2)
        
        prompt = f"""
Please analyze the following advertising content for health claim compliance:

TARGET COUNTRIES: {', '.join(input_data.get('target_countries', []))}

ADVERTISING CONTENT:
{combined_text}

AUTHORIZED CLAIMS DATABASE (sample):
{claims_text}

Please analyze this content and return your findings in the specified JSON format.
"""
        return prompt
    
    def _format_analysis_result(self, parsed_result: Dict) -> Dict[str, Any]:
        """Format the parsed JSON result from DeepSeek"""
        return {
            'detected_phrases': parsed_result.get('detected_phrases', []),
            'summary': parsed_result.get('summary', 'Analysis completed'),
            'confidence_scores': parsed_result.get('confidence_scores', {}),
            'processing_notes': parsed_result.get('processing_notes', '')
        }
    
    def _format_text_response(self, content: str) -> Dict[str, Any]:
        """Format non-JSON response from DeepSeek"""
        return {
            'detected_phrases': [],
            'summary': content[:500],  # Truncate if too long
            'confidence_scores': {
                'overall_confidence': 0.5,
                'claim_detection': 0.5,
                'classification': 0.5
            },
            'processing_notes': 'Response was not in expected JSON format'
        }

# Initialize LLM mapper
llm_mapper = LLMMapper()
