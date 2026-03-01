# Documentation Files

## Quick Start

### Installation
```bash
pip install -r requirements.txt
```

### Basic Usage
```python
from src.element_recoverer import ElementRecoverer

# Use element recovery with fallback selectors
recoverer = ElementRecoverer(driver)
element = recoverer.find_element_with_recovery(
    "id=submit_button",
    fallback_selectors=["class=btn-primary", "xpath=//button[@type='submit']"]
)
```

## Key Concepts

### Self-Healing Tests
Automatically adapt when UI elements change by trying alternative locators.

### Smart Element Identification  
Use AI and computer vision to find elements based on visual similarity and semantic meaning.

### Test Generation
Automatically create tests from recorded user interactions.

### Visual Regression Testing
Compare screenshots to detect unintended visual changes.

### Test Maintenance
Automatically optimize and maintain test scripts.

See individual module documentation for more details.
