# API Documentation

## Core Classes

### AITestDriver

Base class for test drivers with AI capabilities.

```python
from src.base import AITestDriver

class MyTestDriver(AITestDriver):
    def find_element_ai(self, *args, **kwargs):
        # Implement AI-based element finding
        pass
    
    def find_elements_ai(self, *args, **kwargs):
        # Implement finding multiple elements
        pass
```

### ElementRecoverer

Handles automatic recovery when element locators fail.

```python
from src.element_recoverer import ElementRecoverer

recoverer = ElementRecoverer(driver, max_retries=3)

# Find element with automatic recovery
element = recoverer.find_element_with_recovery(
    primary_selector="id=submit_button",
    fallback_selectors=["class=btn-primary", "xpath=//button[@type='submit']"]
)

# Click with recovery
recoverer.click_with_recovery(element, fallback_selectors)

# Set text with recovery
recoverer.set_text_with_recovery(element, "text_value", fallback_selectors)
```

### AILocator

AI-based element identification using computer vision and semantic analysis.

```python
from src.ai_locator import AILocator

locator = AILocator(driver, model_type='ensemble')

# Find element by description
element = locator.find_element_by_description("Search button in header")

# Find similar elements
similar_elements = locator.find_similar_elements(reference_element)
```

### BehaviorRecorder

Records user behavior for test generation.

```python
from src.test_generator import BehaviorRecorder

recorder = BehaviorRecorder(driver)
recorder.start_recording()

# Your test actions here
...

recorder.stop_recording()

# Export interactions
recorder.export_interactions("interactions.json")
```

### TestGenerator

Generates test cases from recorded interactions.

```python
from src.test_generator import TestGenerator, BehaviorRecorder

recorder = BehaviorRecorder(driver)
recorder.start_recording()
# ... perform actions ...
interactions = recorder.get_interactions()

generator = TestGenerator()
test_code = generator.generate_test_from_interactions(
    interactions,
    test_name="LoginTest",
    test_method_name="test_user_login"
)

generator.save_test(test_code, "test_login.py")
```

### VisualComparator

Performs visual regression testing.

```python
from src.visual_testing import VisualComparator, ScreenshotHandler

handler = ScreenshotHandler("./screenshots")
baseline_path = handler.capture_screenshot(driver, "login_page", is_baseline=True)
current_path = handler.capture_screenshot(driver, "login_page", is_baseline=False)

comparator = VisualComparator(threshold=0.95)
diff = comparator.compare_screenshots(baseline_path, current_path)

# Check results
if diff.similar:
    print("No significant visual changes")
else:
    print(f"Similarity score: {diff.similarity_score}")
    print(f"Changed areas: {len(diff.changed_areas)}")
```

### DiffAnalyzer

Analyzes visual differences.

```python
from src.visual_testing import DiffAnalyzer

# Categorize change
category = DiffAnalyzer.categorize_change(diff)
# Returns: 'no_change', 'minor_change', 'moderate_change', 'major_change'

# Generate report
report = DiffAnalyzer.generate_report(diff)
```

### TestOptimizer

Optimizes test execution.

```python
from src.test_maintenance import TestOptimizer

optimizer = TestOptimizer()

test_results = [
    {'test_name': 'test_login', 'status': 'PASSED', 'execution_time': 5.2},
    {'test_name': 'test_login', 'status': 'FAILED', 'execution_time': 4.8},
]

metrics = optimizer.analyze_test_performance(test_results)
suggestions = optimizer.suggest_optimizations(metrics)
```

### TestDeduplicator

Finds and removes duplicate tests.

```python
from src.test_maintenance import TestDeduplicator

test_files = [
    "tests/test_login.py",
    "tests/test_auth.py",
    "tests/test_sign_in.py"
]

duplicates = TestDeduplicator.find_duplicate_tests(test_files, similarity_threshold=0.85)

for file1, file2, similarity in duplicates:
    print(f"{file1} and {file2} are {similarity*100:.1f}% similar")
```

## Utility Functions

### ConfigManager

Manages application configuration.

```python
from utils.helpers import ConfigManager

config = ConfigManager(env='dev')
base_url = config.get_base_url()
browser = config.get_browser()
is_headless = config.is_headless()
```

### Logging

```python
from utils.logger import setup_logging

logger = setup_logging()
logger.info("Test started")
logger.error("Test failed")
```

## Complete Example

```python
from src.element_recoverer import ElementRecoverer
from src.ai_locator import AILocator
from src.test_generator import BehaviorRecorder
from src.visual_testing import ScreenshotHandler, VisualComparator
from selenium import webdriver
from utils.helpers import ConfigManager

# Setup
config = ConfigManager('dev')
driver = webdriver.Chrome()
driver.get(config.get_base_url())

# Element recovery
recoverer = ElementRecoverer(driver)
element = recoverer.find_element_with_recovery("id=username")
element.send_keys("testuser")

# Visual testing
handler = ScreenshotHandler()
baseline = handler.capture_screenshot(driver, "login_form", is_baseline=True)
current = handler.capture_screenshot(driver, "login_form")

comparator = VisualComparator()
diff = comparator.compare_screenshots(baseline, current)

# Behavior recording
recorder = BehaviorRecorder(driver)
recorder.start_recording()
# ... perform actions ...
recorder.stop_recording()

driver.quit()
```

## Error Handling

All major classes handle exceptions gracefully and return None or empty collections on failure:

```python
try:
    element = recoverer.find_element_with_recovery(selector)
    if element is None:
        print("Element could not be found or recovered")
except Exception as e:
    logger.error(f"Error finding element: {str(e)}")
```
