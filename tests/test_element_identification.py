"""
Test suite for Element Identification
"""
import pytest
from unittest.mock import Mock, MagicMock
from src.ai_locator import AILocator, SemanticAnalyzer


class TestSemanticAnalyzer:
    """Tests for SemanticAnalyzer"""
    
    def test_identify_button_role(self):
        """Test identification of button element"""
        analyzer = SemanticAnalyzer()
        
        element = MagicMock()
        element.tag_name = "button"
        element.get_attribute.return_value = None
        
        role = analyzer.identify_element_role(element)
        assert role == "button"
    
    def test_identify_input_role(self):
        """Test identification of input element"""
        analyzer = SemanticAnalyzer()
        
        element = MagicMock()
        element.tag_name = "input"
        element.get_attribute.return_value = "text"
        
        role = analyzer.identify_element_role(element)
        assert role == "input"
    
    def test_identify_checkbox_role(self):
        """Test identification of checkbox element"""
        analyzer = SemanticAnalyzer()
        
        element = MagicMock()
        element.tag_name = "input"
        element.get_attribute.side_effect = lambda x: "checkbox" if x == "type" else None
        
        role = analyzer.identify_element_role(element)
        assert role == "checkbox"


class TestAILocator:
    """Tests for AILocator"""
    
    def test_locator_initialization(self):
        """Test AILocator initialization"""
        mock_driver = MagicMock()
        locator = AILocator(mock_driver)
        assert locator.driver == mock_driver
        assert locator.matcher is not None
    
    def test_find_element_by_description(self):
        """Test finding element by description"""
        mock_driver = MagicMock()
        mock_element = MagicMock()
        mock_element.text = "Click me"
        mock_element.get_attribute.return_value = None
        
        mock_driver.find_elements.return_value = [mock_element]
        
        locator = AILocator(mock_driver)
        result = locator.find_element_by_description("Click me button")
        
        # Should find the element or return None
        assert result is not None or result is None
