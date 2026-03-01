"""
Test Maintenance and Automatic Optimization
"""
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import json
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class TestMetrics:
    """Metrics for a test"""
    test_name: str
    execution_time: float
    failure_count: int
    success_count: int
    flakiness_score: float


class TestOptimizer:
    """Optimizes test execution"""
    
    def __init__(self):
        self.execution_history: List[Dict] = []
    
    def analyze_test_performance(self, test_results: List[Dict]) -> TestMetrics:
        """Analyze test performance metrics"""
        if not test_results:
            return TestMetrics("", 0.0, 0, 0, 0.0)
        
        test_name = test_results[0].get('test_name', '')
        
        execution_times = [r.get('execution_time', 0) for r in test_results]
        avg_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        failures = sum(1 for r in test_results if r.get('status') == 'FAILED')
        successes = sum(1 for r in test_results if r.get('status') == 'PASSED')
        
        flakiness = failures / len(test_results) if test_results else 0
        
        return TestMetrics(
            test_name=test_name,
            execution_time=avg_time,
            failure_count=failures,
            success_count=successes,
            flakiness_score=flakiness
        )
    
    def suggest_optimizations(self, metrics: TestMetrics) -> List[str]:
        """Suggest optimizations based on metrics"""
        suggestions = []
        
        if metrics.execution_time > 30:
            suggestions.append("Consider breaking test into smaller test cases")
        
        if metrics.flakiness_score > 0.2:
            suggestions.append("Test is flaky. Add explicit waits and retry logic")
        
        if metrics.failure_count > metrics.success_count:
            suggestions.append("Test is failing more than passing. Review test logic")
        
        return suggestions


class ParameterTuner:
    """Tunes test parameters for optimization"""
    
    @staticmethod
    def optimize_wait_times(test_code: str) -> str:
        """Optimize wait times in test code"""
        # Simple optimization: replace arbitrary sleeps with explicit waits
        optimized = test_code.replace(
            'time.sleep(2)',
            'WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))'
        )
        return optimized
    
    @staticmethod
    def optimize_selectors(test_code: str, selector_map: Dict[str, str]) -> str:
        """Replace selectors with optimized versions"""
        optimized = test_code
        for old_selector, new_selector in selector_map.items():
            optimized = optimized.replace(f'"{old_selector}"', f'"{new_selector}"')
        return optimized
    
    @staticmethod
    def extract_parameters(test_code: str) -> Dict[str, List[str]]:
        """Extract test parameters"""
        parameters = {
            'selectors': [],
            'values': [],
            'wait_times': []
        }
        
        import re
        
        # Extract selectors
        selectors = re.findall(r'(By\.\w+.*?["\']([^"\']+)["\'])', test_code)
        parameters['selectors'] = [s[1] for s in selectors]
        
        # Extract wait times
        wait_times = re.findall(r'time\.sleep\((\d+)\)', test_code)
        parameters['wait_times'] = wait_times
        
        return parameters


class TestDeduplicator:
    """Removes duplicate tests"""
    
    @staticmethod
    def calculate_test_similarity(test1_code: str, test2_code: str) -> float:
        """Calculate similarity between two tests"""
        from difflib import SequenceMatcher
        return SequenceMatcher(None, test1_code, test2_code).ratio()
    
    @staticmethod
    def find_duplicate_tests(
        test_files: List[str],
        similarity_threshold: float = 0.85
    ) -> List[Tuple[str, str, float]]:
        """Find duplicate or similar tests"""
        duplicates = []
        
        test_contents = {}
        for test_file in test_files:
            try:
                with open(test_file, 'r') as f:
                    test_contents[test_file] = f.read()
            except Exception as e:
                logger.warning(f"Could not read test file {test_file}: {str(e)}")
        
        # Compare all pairs
        test_files_list = list(test_contents.keys())
        for i in range(len(test_files_list)):
            for j in range(i + 1, len(test_files_list)):
                file1 = test_files_list[i]
                file2 = test_files_list[j]
                
                similarity = TestDeduplicator.calculate_test_similarity(
                    test_contents[file1],
                    test_contents[file2]
                )
                
                if similarity >= similarity_threshold:
                    duplicates.append((file1, file2, similarity))
        
        return duplicates
    
    @staticmethod
    def merge_duplicate_tests(
        primary_test: str,
        secondary_test: str
    ) -> str:
        """Merge duplicate tests into a parametrized test"""
        # Simple merge strategy: combine test methods
        merged = f"{primary_test}\n\n    # Merged from duplicate test:\n    {secondary_test}"
        return merged


class TestMaintainer:
    """Main test maintenance orchestrator"""
    
    def __init__(self):
        self.optimizer = TestOptimizer()
        self.tuner = ParameterTuner()
        self.deduplicator = TestDeduplicator()
    
    def maintain_tests(self, test_directory: str) -> Dict[str, any]:
        """Full maintenance pass on test suite"""
        report = {
            'optimizations': [],
            'duplicates': [],
            'parameter_improvements': []
        }
        
        try:
            # Find all test files
            test_files = list(Path(test_directory).glob('test_*.py'))
            test_files = [str(f) for f in test_files]
            
            # Find duplicates
            duplicates = self.deduplicator.find_duplicate_tests(test_files)
            report['duplicates'] = duplicates
            
            logger.info(f"Maintenance complete. Found {len(duplicates)} duplicate tests.")
            
        except Exception as e:
            logger.error(f"Error during maintenance: {str(e)}")
        
        return report
