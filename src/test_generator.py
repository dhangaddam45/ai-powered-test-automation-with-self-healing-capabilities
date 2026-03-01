"""
Test Generation from User Behavior
"""
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json

logger = logging.getLogger(__name__)


@dataclass
class Interaction:
    """Represents a user interaction"""
    timestamp: float
    action_type: str  # 'click', 'type', 'navigate', 'wait'
    selector: str
    value: Optional[str] = None
    element_text: Optional[str] = None
    element_attributes: Optional[Dict[str, str]] = None
    

class BehaviorRecorder:
    """Records user behavior for test generation"""
    
    def __init__(self, driver):
        self.driver = driver
        self.interactions: List[Interaction] = []
        self.recording = False
        
    def start_recording(self) -> None:
        """Start recording user behavior"""
        self.interactions = []
        self.recording = True
        logger.info("Started recording behavior")
    
    def stop_recording(self) -> None:
        """Stop recording user behavior"""
        self.recording = False
        logger.info(f"Stopped recording. Captured {len(self.interactions)} interactions")
    
    def record_interaction(
        self,
        action_type: str,
        selector: str,
        value: Optional[str] = None,
        element_text: Optional[str] = None,
        element_attributes: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a user interaction"""
        if not self.recording:
            return
        
        interaction = Interaction(
            timestamp=datetime.now().timestamp(),
            action_type=action_type,
            selector=selector,
            value=value,
            element_text=element_text,
            element_attributes=element_attributes
        )
        self.interactions.append(interaction)
        logger.debug(f"Recorded interaction: {action_type} on {selector}")
    
    def get_interactions(self) -> List[Interaction]:
        """Get recorded interactions"""
        return self.interactions.copy()
    
    def export_interactions(self, filename: str) -> None:
        """Export interactions to JSON"""
        try:
            data = [asdict(interaction) for interaction in self.interactions]
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Exported {len(self.interactions)} interactions to {filename}")
        except Exception as e:
            logger.error(f"Error exporting interactions: {str(e)}")


class InteractionAnalyzer:
    """Analyzes recorded interactions to find patterns"""
    
    @staticmethod
    def group_by_action(interactions: List[Interaction]) -> Dict[str, List[Interaction]]:
        """Group interactions by action type"""
        grouped = {}
        for interaction in interactions:
            if interaction.action_type not in grouped:
                grouped[interaction.action_type] = []
            grouped[interaction.action_type].append(interaction)
        return grouped
    
    @staticmethod
    def find_repeated_sequences(
        interactions: List[Interaction],
        min_repetitions: int = 2
    ) -> List[List[Interaction]]:
        """Find repeated interaction sequences"""
        sequences = []
        
        if len(interactions) < 2:
            return sequences
        
        for start_idx in range(len(interactions) - 1):
            for end_idx in range(start_idx + 2, len(interactions) + 1):
                sequence = interactions[start_idx:end_idx]
                
                # Count occurrences of this sequence
                occurrences = 0
                for i in range(len(interactions) - len(sequence) + 1):
                    if InteractionAnalyzer._match_sequence(
                        sequence,
                        interactions[i:i + len(sequence)]
                    ):
                        occurrences += 1
                
                if occurrences >= min_repetitions and len(sequence) > 1:
                    if sequence not in sequences:
                        sequences.append(sequence)
        
        return sequences
    
    @staticmethod
    def _match_sequence(seq1: List[Interaction], seq2: List[Interaction]) -> bool:
        """Check if two sequences match"""
        if len(seq1) != len(seq2):
            return False
        
        for i1, i2 in zip(seq1, seq2):
            if (i1.action_type != i2.action_type or
                i1.selector != i2.selector):
                return False
        
        return True
    
    @staticmethod
    def calculate_interaction_frequency(
        interactions: List[Interaction]
    ) -> Dict[str, int]:
        """Calculate frequency of each interaction"""
        frequency = {}
        for interaction in interactions:
            key = f"{interaction.action_type}:{interaction.selector}"
            frequency[key] = frequency.get(key, 0) + 1
        return frequency


class TestGenerator:
    """Generates test cases from interactions"""
    
    def __init__(self):
        self.test_template = """
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class Test{test_name}:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.driver = webdriver.Chrome()
        self.wait = WebDriverWait(self.driver, 10)
        yield
        self.driver.quit()
    
    def test_{test_method_name}(self):
        \"\"\"Auto-generated test from recorded behavior\"\"\"
{test_body}
"""
    
    def generate_test_from_interactions(
        self,
        interactions: List[Interaction],
        test_name: str = "AutoGenerated",
        test_method_name: str = "test_workflow"
    ) -> str:
        """Generate a test case from recorded interactions"""
        
        test_body = self._generate_test_body(interactions)
        
        test_code = self.test_template.format(
            test_name=test_name.replace(' ', '_'),
            test_method_name=test_method_name.replace(' ', '_').lower(),
            test_body=test_body
        )
        
        return test_code
    
    def _generate_test_body(self, interactions: List[Interaction]) -> str:
        """Generate test body from interactions"""
        lines = []
        
        if not interactions:
            return "        pass"
        
        # Navigate to first page if available
        lines.append('        self.driver.get("http://example.com")')
        
        for interaction in interactions:
            if interaction.action_type == 'navigate':
                lines.append(f'        self.driver.get("{interaction.value}")')
            
            elif interaction.action_type == 'click':
                lines.append(f'        element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "{interaction.selector}")))')
                lines.append('        element.click()')
            
            elif interaction.action_type == 'type':
                lines.append(f'        element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "{interaction.selector}")))')
                lines.append('        element.clear()')
                lines.append(f'        element.send_keys("{interaction.value}")')
            
            elif interaction.action_type == 'wait':
                wait_time = interaction.value or "2"
                lines.append(f'        time.sleep({wait_time})')
        
        if not lines or all(line.strip() == '        pass' for line in lines):
            return "        pass"
        
        return '\n'.join(lines)
    
    def save_test(self, test_code: str, filename: str) -> None:
        """Save generated test to file"""
        try:
            with open(filename, 'w') as f:
                f.write(test_code)
            logger.info(f"Test saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving test: {str(e)}")
