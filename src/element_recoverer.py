"""
Self-healing mechanisms for handling UI element changes
"""
import logging
from typing import Optional, List, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time

logger = logging.getLogger(__name__)


class LocatorGenerator:
    """Generates alternative locators for elements"""
    
    @staticmethod
    def generate_alternatives(element: WebElement, driver: webdriver.Remote) -> List[str]:
        """Generate alternative locators for an element"""
        alternatives = []
        
        try:
            # ID-based locator
            element_id = element.get_attribute('id')
            if element_id:
                alternatives.append(f"id={element_id}")
            
            # Class-based locator
            class_attr = element.get_attribute('class')
            if class_attr:
                alternatives.append(f"class={class_attr.split()[0]}")
            
            # Name-based locator
            name_attr = element.get_attribute('name')
            if name_attr:
                alternatives.append(f"name={name_attr}")
            
            # XPath based on text
            text = element.text
            if text:
                alternatives.append(f"xpath=//*[contains(text(), '{text}')]")
            
            # XPath based on tag and attributes
            tag = element.tag_name
            alternatives.append(f"xpath=//{tag}")
            
        except Exception as e:
            logger.warning(f"Could not generate all alternatives: {str(e)}")
        
        return alternatives
    
    @staticmethod
    def parse_locator(locator: str) -> Tuple[By, str]:
        """Parse locator string into By strategy and value"""
        if "id=" in locator:
            return By.ID, locator.split("id=")[1]
        elif "class=" in locator:
            return By.CLASS_NAME, locator.split("class=")[1]
        elif "name=" in locator:
            return By.NAME, locator.split("name=")[1]
        elif "xpath=" in locator:
            return By.XPATH, locator.split("xpath=")[1]
        elif "css=" in locator:
            return By.CSS_SELECTOR, locator.split("css=")[1]
        else:
            return By.CSS_SELECTOR, locator


class RecoveryStrategy:
    """Base recovery strategy"""
    
    def __init__(self, driver: webdriver.Remote):
        self.driver = driver
        
    def recover(self, fallback_locators: List[str]) -> Optional[WebElement]:
        """Attempt to recover element using fallback locators"""
        for locator in fallback_locators:
            try:
                by_strategy, selector = LocatorGenerator.parse_locator(locator)
                element = self.driver.find_element(by_strategy, selector)
                logger.info(f"Element recovered using locator: {locator}")
                return element
            except NoSuchElementException:
                continue
            except Exception as e:
                logger.warning(f"Error with locator {locator}: {str(e)}")
                continue
        return None


class ElementRecoverer:
    """Handles recovery when element locators fail"""
    
    def __init__(self, driver: webdriver.Remote, max_retries: int = 3):
        self.driver = driver
        self.max_retries = max_retries
        self.recovery_history = []
        
    def find_element_with_recovery(
        self, 
        primary_selector: str,
        fallback_selectors: List[str] = None,
        timeout: int = 10
    ) -> Optional[WebElement]:
        """Find element with automatic recovery"""
        
        if fallback_selectors is None:
            fallback_selectors = []
        
        all_selectors = [primary_selector] + fallback_selectors
        
        for attempt in range(self.max_retries):
            try:
                # Try primary selector first
                by_strategy, selector = LocatorGenerator.parse_locator(primary_selector)
                element = self.driver.find_element(by_strategy, selector)
                logger.info(f"Element found with primary selector on attempt {attempt + 1}")
                return element
                
            except NoSuchElementException:
                logger.warning(f"Primary selector failed on attempt {attempt + 1}. Attempting recovery...")
                
                # Try fallback selectors
                strategy = RecoveryStrategy(self.driver)
                element = strategy.recover(fallback_selectors)
                
                if element:
                    self.recovery_history.append({
                        'attempt': attempt + 1,
                        'primary': primary_selector,
                        'recovered_with': fallback_selectors
                    })
                    return element
                
                # Wait before retry
                if attempt < self.max_retries - 1:
                    time.sleep(1)
        
        logger.error(f"Could not find element after {self.max_retries} attempts")
        return None
    
    def click_with_recovery(
        self,
        element: WebElement,
        fallback_selectors: List[str] = None
    ) -> bool:
        """Click element with recovery mechanism"""
        try:
            element.click()
            return True
        except Exception as e:
            logger.warning(f"Primary click failed: {str(e)}")
            
            if fallback_selectors:
                strategy = RecoveryStrategy(self.driver)
                recovered_element = strategy.recover(fallback_selectors)
                if recovered_element:
                    try:
                        recovered_element.click()
                        return True
                    except Exception as e2:
                        logger.error(f"Recovery click also failed: {str(e2)}")
                        return False
            
            return False
    
    def set_text_with_recovery(
        self,
        element: WebElement,
        text: str,
        fallback_selectors: List[str] = None
    ) -> bool:
        """Set text with recovery mechanism"""
        try:
            element.clear()
            element.send_keys(text)
            return True
        except Exception as e:
            logger.warning(f"Primary text input failed: {str(e)}")
            
            if fallback_selectors:
                strategy = RecoveryStrategy(self.driver)
                recovered_element = strategy.recover(fallback_selectors)
                if recovered_element:
                    try:
                        recovered_element.clear()
                        recovered_element.send_keys(text)
                        return True
                    except Exception as e2:
                        logger.error(f"Recovery text input also failed: {str(e2)}")
                        return False
            
            return False
