"""
AI-Based Element Identification using Computer Vision and Machine Learning
"""
import logging
from typing import Optional, List, Dict
import numpy as np
import cv2
from PIL import Image
import io
from selenium.webdriver.remote.webelement import WebElement

logger = logging.getLogger(__name__)


class VisualElementMatcher:
    """Matches elements using visual features"""
    
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
        
    @staticmethod
    def extract_visual_features(element_screenshot: bytes) -> np.ndarray:
        """Extract visual features from element screenshot"""
        try:
            image = Image.open(io.BytesIO(element_screenshot))
            image_array = np.array(image)
            
            # Convert to grayscale
            if len(image_array.shape) == 3:
                gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = image_array
            
            # Extract histogram features
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            
            return hist
        except Exception as e:
            logger.error(f"Error extracting visual features: {str(e)}")
            return np.array([])
    
    @staticmethod
    def compare_elements(features1: np.ndarray, features2: np.ndarray) -> float:
        """Compare two elements based on visual features"""
        if len(features1) == 0 or len(features2) == 0:
            return 0.0
        
        # Use histogram comparison
        return cv2.compareHist(features1.reshape(256, 1), 
                              features2.reshape(256, 1), 
                              cv2.HISTCMP_BHATTACHARYYA)


class AILocator:
    """AI-based element locator"""
    
    def __init__(self, driver, model_type: str = 'ensemble'):
        self.driver = driver
        self.model_type = model_type
        self.matcher = VisualElementMatcher()
        
    def find_element_by_description(self, description: str) -> Optional[WebElement]:
        """Find element by natural language description"""
        # Get all interactive elements
        all_elements = self.driver.find_elements("xpath", 
            "//*[self::button or self::a or self::input or self::textarea or self::select]")
        
        best_match = None
        best_score = 0.0
        
        for element in all_elements:
            score = self._calculate_match_score(element, description)
            if score > best_score:
                best_score = score
                best_match = element
        
        if best_match and best_score > 0.5:
            logger.info(f"Element found with description score: {best_score}")
            return best_match
        
        return None
    
    def _calculate_match_score(self, element: WebElement, description: str) -> float:
        """Calculate match score between element and description"""
        score = 0.0
        
        try:
            # Text-based matching
            element_text = element.text.lower()
            description_lower = description.lower()
            
            if description_lower in element_text or element_text in description_lower:
                score += 0.5
            
            # Attribute matching
            aria_label = element.get_attribute('aria-label')
            if aria_label and description_lower in aria_label.lower():
                score += 0.3
            
            placeholder = element.get_attribute('placeholder')
            if placeholder and description_lower in placeholder.lower():
                score += 0.2
            
        except Exception as e:
            logger.warning(f"Error calculating match score: {str(e)}")
        
        return min(score, 1.0)
    
    def find_similar_elements(self, reference_element: WebElement) -> List[WebElement]:
        """Find elements similar to reference element"""
        try:
            reference_html = reference_element.get_attribute('outerHTML')
            reference_text = reference_element.text
            
            similar_elements = []
            
            # Find elements with similar HTML structure and text
            all_elements = self.driver.find_elements("xpath", "//*")
            
            for element in all_elements:
                if self._is_similar(element, reference_html, reference_text):
                    similar_elements.append(element)
            
            return similar_elements
        except Exception as e:
            logger.error(f"Error finding similar elements: {str(e)}")
            return []
    
    def _is_similar(self, element: WebElement, ref_html: str, ref_text: str) -> bool:
        """Check if element is similar to reference"""
        try:
            elem_html = element.get_attribute('outerHTML')
            elem_text = element.text
            
            # Simple similarity check
            html_similarity = self._string_similarity(elem_html, ref_html)
            text_similarity = self._string_similarity(elem_text, ref_text)
            
            return (html_similarity + text_similarity) / 2 > 0.7
        except Exception:
            return False
    
    @staticmethod
    def _string_similarity(s1: str, s2: str) -> float:
        """Calculate string similarity ratio"""
        from difflib import SequenceMatcher
        return SequenceMatcher(None, s1, s2).ratio()


class SemanticAnalyzer:
    """Analyzes semantic meaning of UI elements"""
    
    def __init__(self):
        self.element_roles = {
            'button': ['button', 'a[role="button"]', 'input[type="button"]', 'input[type="submit"]'],
            'input': ['input[type="text"]', 'textarea', 'input:not([type])'],
            'checkbox': ['input[type="checkbox"]'],
            'radio': ['input[type="radio"]'],
            'dropdown': ['select', '[role="combobox"]'],
            'link': ['a:not([role="button"])'],
        }
    
    def identify_element_role(self, element: WebElement) -> str:
        """Identify the semantic role of an element"""
        try:
            tag_name = element.tag_name.lower()
            elem_type = element.get_attribute('type')
            role = element.get_attribute('role')
            
            # Check explicit role
            if role:
                return role
            
            # Infer from tag and type
            if tag_name == 'button':
                return 'button'
            elif tag_name == 'input':
                return self._identify_input_role(elem_type)
            elif tag_name == 'select':
                return 'dropdown'
            elif tag_name == 'a':
                return 'link'
            elif tag_name == 'textarea':
                return 'input'
            else:
                return 'unknown'
        except Exception as e:
            logger.warning(f"Error identifying element role: {str(e)}")
            return 'unknown'
    
    @staticmethod
    def _identify_input_role(input_type: Optional[str]) -> str:
        """Identify role of input element"""
        if not input_type:
            return 'input'
        
        input_type_lower = input_type.lower()
        if input_type_lower == 'checkbox':
            return 'checkbox'
        elif input_type_lower == 'radio':
            return 'radio'
        elif input_type_lower in ['button', 'submit', 'reset']:
            return 'button'
        else:
            return 'input'
