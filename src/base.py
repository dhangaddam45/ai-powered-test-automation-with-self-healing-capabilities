"""
Base classes and interfaces for AI Test Automation Framework
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

logger = logging.getLogger(__name__)


class AIElement(ABC):
    """Base class for AI-enabled web elements"""
    
    def __init__(self, element: WebElement, confidence: float = 1.0):
        self.element = element
        self.confidence = confidence
        self.interaction_history = []
        
    @abstractmethod
    def click_with_healing(self) -> bool:
        """Click element with self-healing capability"""
        pass
    
    @abstractmethod
    def set_text_with_healing(self, text: str) -> bool:
        """Set text with self-healing capability"""
        pass
    
    def get_properties(self) -> Dict[str, Any]:
        """Get element properties"""
        try:
            return {
                'tag_name': self.element.tag_name,
                'text': self.element.text,
                'id': self.element.get_attribute('id'),
                'class': self.element.get_attribute('class'),
                'name': self.element.get_attribute('name'),
                'type': self.element.get_attribute('type'),
                'confidence': self.confidence
            }
        except Exception as e:
            logger.error(f"Error getting element properties: {str(e)}")
            return {}


class AITestDriver(ABC):
    """Base class for AI-enabled test drivers"""
    
    def __init__(self, browser: str = 'chrome', headless: bool = False):
        self.browser = browser
        self.headless = headless
        self.driver = self._initialize_driver()
        self.wait = WebDriverWait(self.driver, 10)
        self.interaction_log = []
        
    def _initialize_driver(self) -> webdriver.Remote:
        """Initialize WebDriver"""
        from webdriver_manager.chrome import ChromeDriverManager
        from webdriver_manager.firefox import GeckoDriverManager
        
        if self.browser.lower() == 'chrome':
            options = webdriver.ChromeOptions()
            if self.headless:
                options.add_argument('--headless')
            service = webdriver.chrome.service.Service(ChromeDriverManager().install())
            return webdriver.Chrome(service=service, options=options)
        elif self.browser.lower() == 'firefox':
            options = webdriver.FirefoxOptions()
            if self.headless:
                options.add_argument('--headless')
            service = webdriver.firefox.service.Service(GeckoDriverManager().install())
            return webdriver.Firefox(service=service, options=options)
        else:
            raise ValueError(f"Unsupported browser: {self.browser}")
    
    @abstractmethod
    def find_element_ai(self, *args, **kwargs) -> AIElement:
        """Find element using AI-based identification"""
        pass
    
    @abstractmethod
    def find_elements_ai(self, *args, **kwargs) -> List[AIElement]:
        """Find multiple elements using AI-based identification"""
        pass
    
    def get(self, url: str) -> None:
        """Navigate to URL"""
        self.driver.get(url)
        self.interaction_log.append(('navigate', url))
    
    def quit(self) -> None:
        """Quit the driver"""
        self.driver.quit()
    
    def take_screenshot(self, filename: str) -> str:
        """Take screenshot"""
        self.driver.save_screenshot(filename)
        return filename


class ElementHandler(ABC):
    """Base class for element handling strategies"""
    
    @abstractmethod
    def find(self, driver: webdriver.Remote, selector: str, by: By = By.CSS_SELECTOR) -> Optional[WebElement]:
        """Find element using strategy"""
        pass
    
    @abstractmethod
    def click(self, element: WebElement) -> bool:
        """Click element"""
        pass
    
    @abstractmethod
    def set_text(self, element: WebElement, text: str) -> bool:
        """Set text in element"""
        pass
