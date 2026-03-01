"""
AI-Powered Test Automation Framework with Self-Healing Capabilities
"""

__version__ = "1.0.0"
__author__ = "AI Test Automation Team"

from .base import AIElement, AITestDriver, ElementHandler
from .element_recoverer import ElementRecoverer, LocatorGenerator, RecoveryStrategy
from .ai_locator import AILocator, VisualElementMatcher, SemanticAnalyzer
from .test_generator import BehaviorRecorder, TestGenerator, InteractionAnalyzer
from .visual_testing import ScreenshotHandler, VisualComparator, DiffAnalyzer
from .test_maintenance import TestOptimizer, TestDeduplicator, TestMaintainer

__all__ = [
    'AIElement',
    'AITestDriver',
    'ElementHandler',
    'ElementRecoverer',
    'LocatorGenerator',
    'RecoveryStrategy',
    'AILocator',
    'VisualElementMatcher',
    'SemanticAnalyzer',
    'BehaviorRecorder',
    'TestGenerator',
    'InteractionAnalyzer',
    'ScreenshotHandler',
    'VisualComparator',
    'DiffAnalyzer',
    'TestOptimizer',
    'TestDeduplicator',
    'TestMaintainer',
]
