"""
Compliance checking module for Ad-Compliance Scanner
Matches detected phrases against authorized claims and determines risk levels
"""

import logging
from typing import Dict, List, Any, Tuple
from difflib import SequenceMatcher
import re

logger = logging.getLogger(__name__)

class ComplianceChecker:
    def __init__(self):
        self.similarity_threshold = 0.7  # Minimum similarity for claim matching
        self.risk_levels = {
            'allowed': '✅',
            'on_hold': '⚠️', 
            'not_allowed': '🚫'
        }
    
    def check_compliance(self, detected_phrases: List[Dict], claims_database: List[Dict], target_countries: List[str]) -> List[Dict]:
        """
        Check compliance for all detected phrases against the claims database
        
        Args:
            detected_phrases: List of phrases detected by LLM
            claims_database: List of authorized claims from database
            target_countries: List of target countries for compliance check
        
        Returns:
            List of compliance results with risk levels and recommendations
        """
        compliance_results = []
        
        for phrase_data in detected_phrases:
            try:
                result = self._check_single_phrase(phrase_data, claims_database, target_countries)
                compliance_results.append(result)
            except Exception as e:
                logger.error(f"Error checking compliance for phrase: {e}")
                compliance_results.append(self._create_error_result(phrase_data, str(e)))
        
        return compliance_results
    
    def _check_single_phrase(self, phrase_data: Dict, claims_database: List[Dict], target_countries: List[str]) -> Dict:
        """
        Check compliance for a single detected phrase
        """
        phrase = phrase_data.get('phrase', '')
        normalized_claim = phrase_data.get('normalized_claim', '')
        classification = phrase_data.get('classification', 'unknown')
        dosage_detected = phrase_data.get('dosage_detected', '')
        confidence = phrase_data.get('confidence', 0.0)
        
        # Skip irrelevant content
        if classification == 'irrelevant':
            return {
                'phrase': phrase,
                'source': phrase_data.get('source', 'unknown'),
                'classification': classification,
                'risk_level': '✅',
                'risk_status': 'allowed',
                'matched_claim': None,
                'countries': target_countries,
                'disclaimer': '',
                'dosage_guidance': '',
                'compliance_notes': 'Content classified as irrelevant to health claims'
            }
        
        # Find best matching claim
        best_match = self._find_best_claim_match(phrase, normalized_claim, claims_database, target_countries)
        
        if not best_match:
            return {
                'phrase': phrase,
                'source': phrase_data.get('source', 'unknown'),
                'classification': classification,
                'risk_level': '🚫',
                'risk_status': 'not_allowed',
                'matched_claim': None,
                'countries': target_countries,
                'disclaimer': 'No authorized claim found for this phrase',
                'dosage_guidance': '',
                'compliance_notes': 'Phrase does not match any authorized claims in the database'
            }
        
        # Check if claim is on-hold
        is_on_hold = best_match.get('on_hold', False)
        
        # Check dosage compliance
        dosage_compliance = self._check_dosage_compliance(dosage_detected, best_match.get('dosage', ''))
        
        # Determine risk level
        if is_on_hold:
            risk_level = '⚠️'
            risk_status = 'on_hold'
            disclaimer = best_match.get('disclaimer', 'This claim is pending European authorization and may require additional disclaimers.')
        elif dosage_compliance['compliant']:
            risk_level = '✅'
            risk_status = 'allowed'
            disclaimer = ''
        else:
            risk_level = '🚫'
            risk_status = 'not_allowed'
            disclaimer = f"Dosage issue: {dosage_compliance['issue']}"
        
        return {
            'phrase': phrase,
            'source': phrase_data.get('source', 'unknown'),
            'classification': classification,
            'risk_level': risk_level,
            'risk_status': risk_status,
            'matched_claim': {
                'ingredient': best_match.get('ingredient', ''),
                'claim': best_match.get('claim', ''),
                'country': best_match.get('country', ''),
                'dosage': best_match.get('dosage', ''),
                'on_hold': is_on_hold,
                'category': best_match.get('category', '')
            },
            'countries': target_countries,
            'disclaimer': disclaimer,
            'dosage_guidance': best_match.get('dosage', ''),
            'compliance_notes': dosage_compliance.get('notes', ''),
            'confidence': confidence,
            'similarity_score': best_match.get('similarity_score', 0.0)
        }
    
    def _find_best_claim_match(self, phrase: str, normalized_claim: str, claims_database: List[Dict], target_countries: List[str]) -> Dict:
        """
        Find the best matching claim in the database
        """
        best_match = None
        best_score = 0.0
        
        # Filter claims by target countries
        country_claims = [claim for claim in claims_database if claim.get('country') in target_countries]
        
        if not country_claims:
            logger.warning(f"No claims found for target countries: {target_countries}")
            return None
        
        # Try to match against normalized claim first
        if normalized_claim:
            for claim in country_claims:
                claim_text = claim.get('claim', '')
                score = self._calculate_similarity(normalized_claim, claim_text)
                if score > best_score and score >= self.similarity_threshold:
                    best_score = score
                    best_match = claim.copy()
                    best_match['similarity_score'] = score
        
        # If no good match found, try matching against original phrase
        if not best_match or best_score < self.similarity_threshold:
            for claim in country_claims:
                claim_text = claim.get('claim', '')
                score = self._calculate_similarity(phrase, claim_text)
                if score > best_score and score >= self.similarity_threshold:
                    best_score = score
                    best_match = claim.copy()
                    best_match['similarity_score'] = score
        
        return best_match
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two text strings
        """
        if not text1 or not text2:
            return 0.0
        
        # Normalize text
        text1_norm = self._normalize_text(text1)
        text2_norm = self._normalize_text(text2)
        
        # Calculate sequence similarity
        similarity = SequenceMatcher(None, text1_norm, text2_norm).ratio()
        
        # Boost score for exact substring matches
        if text1_norm in text2_norm or text2_norm in text1_norm:
            similarity = max(similarity, 0.8)
        
        return similarity
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison
        """
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)
        
        return text.strip()
    
    def _check_dosage_compliance(self, detected_dosage: str, authorized_dosage: str) -> Dict:
        """
        Check if detected dosage complies with authorized dosage
        """
        if not detected_dosage or detected_dosage.lower() in ['not specified', 'none', '']:
            return {
                'compliant': True,
                'issue': '',
                'notes': 'No dosage specified in content'
            }
        
        if not authorized_dosage:
            return {
                'compliant': True,
                'issue': '',
                'notes': 'No dosage restrictions in database'
            }
        
        # Simple dosage comparison (this could be enhanced with more sophisticated parsing)
        detected_lower = detected_dosage.lower()
        authorized_lower = authorized_dosage.lower()
        
        # Check if detected dosage contains authorized dosage
        if authorized_lower in detected_lower:
            return {
                'compliant': True,
                'issue': '',
                'notes': 'Dosage appears compliant'
            }
        
        # Check for common dosage units and amounts
        dosage_pattern = r'(\d+(?:\.\d+)?)\s*(mg|g|ml|μg|mcg|iu|units?)'
        detected_match = re.search(dosage_pattern, detected_lower)
        authorized_match = re.search(dosage_pattern, authorized_lower)
        
        if detected_match and authorized_match:
            detected_amount = float(detected_match.group(1))
            detected_unit = detected_match.group(2)
            authorized_amount = float(authorized_match.group(1))
            authorized_unit = authorized_match.group(2)
            
            # Convert units for comparison (simplified)
            if detected_unit == authorized_unit:
                if detected_amount <= authorized_amount * 1.1:  # Allow 10% tolerance
                    return {
                        'compliant': True,
                        'issue': '',
                        'notes': 'Dosage within acceptable range'
                    }
                else:
                    return {
                        'compliant': False,
                        'issue': f'Dosage {detected_amount}{detected_unit} exceeds authorized {authorized_amount}{authorized_unit}',
                        'notes': 'Dosage exceeds authorized amount'
                    }
        
        return {
            'compliant': False,
            'issue': f'Cannot verify dosage compliance: detected "{detected_dosage}" vs authorized "{authorized_dosage}"',
            'notes': 'Manual dosage review required'
        }
    
    def _create_error_result(self, phrase_data: Dict, error_message: str) -> Dict:
        """
        Create a compliance result for an error case
        """
        return {
            'phrase': phrase_data.get('phrase', ''),
            'source': phrase_data.get('source', 'unknown'),
            'classification': 'error',
            'risk_level': '🚫',
            'risk_status': 'error',
            'matched_claim': None,
            'countries': [],
            'disclaimer': f'Error during compliance check: {error_message}',
            'dosage_guidance': '',
            'compliance_notes': 'Technical error occurred during analysis'
        }
    
    def generate_summary(self, compliance_results: List[Dict]) -> Dict[str, Any]:
        """
        Generate a summary of compliance results
        """
        total_phrases = len(compliance_results)
        allowed_count = len([r for r in compliance_results if r.get('risk_status') == 'allowed'])
        on_hold_count = len([r for r in compliance_results if r.get('risk_status') == 'on_hold'])
        not_allowed_count = len([r for r in compliance_results if r.get('risk_status') == 'not_allowed'])
        error_count = len([r for r in compliance_results if r.get('risk_status') == 'error'])
        
        # Calculate overall risk level
        if not_allowed_count > 0 or error_count > 0:
            overall_risk = 'high'
        elif on_hold_count > 0:
            overall_risk = 'medium'
        else:
            overall_risk = 'low'
        
        # Get unique countries
        countries = set()
        for result in compliance_results:
            countries.update(result.get('countries', []))
        
        return {
            'total_phrases_analyzed': total_phrases,
            'allowed_claims': allowed_count,
            'on_hold_claims': on_hold_count,
            'not_allowed_claims': not_allowed_count,
            'errors': error_count,
            'overall_risk_level': overall_risk,
            'target_countries': list(countries),
            'summary_text': self._generate_summary_text(total_phrases, allowed_count, on_hold_count, not_allowed_count, overall_risk)
        }
    
    def _generate_summary_text(self, total: int, allowed: int, on_hold: int, not_allowed: int, overall_risk: str) -> str:
        """
        Generate human-readable summary text
        """
        if total == 0:
            return "No content was analyzed."
        
        summary_parts = [f"Analyzed {total} phrases from the advertising content."]
        
        if allowed > 0:
            summary_parts.append(f"✅ {allowed} claims appear to be authorized.")
        
        if on_hold > 0:
            summary_parts.append(f"⚠️ {on_hold} claims are on-hold and may require disclaimers.")
        
        if not_allowed > 0:
            summary_parts.append(f"🚫 {not_allowed} claims are not authorized and should be removed or modified.")
        
        risk_messages = {
            'low': "Overall risk level is LOW - content appears compliant.",
            'medium': "Overall risk level is MEDIUM - some claims require attention.",
            'high': "Overall risk level is HIGH - significant compliance issues detected."
        }
        
        summary_parts.append(risk_messages.get(overall_risk, "Risk assessment completed."))
        
        return " ".join(summary_parts)

# Initialize compliance checker
compliance_checker = ComplianceChecker()
