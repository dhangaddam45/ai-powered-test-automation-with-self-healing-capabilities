"""
Visual Testing with AI-powered regression analysis
"""
import logging
from typing import Optional, Tuple, List
import cv2
import numpy as np
from PIL import Image
import hashlib
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class VisualDiff:
    """Represents visual differences between images"""
    similar: bool
    similarity_score: float
    difference_percentage: float
    changed_areas: List[Tuple[int, int, int, int]]  # List of bounding boxes
    diff_image_path: Optional[str] = None


class ScreenshotHandler:
    """Handles screenshot capture and storage"""
    
    def __init__(self, screenshot_dir: str = "./screenshots"):
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.baseline_dir = self.screenshot_dir / "baseline"
        self.current_dir = self.screenshot_dir / "current"
        self.diff_dir = self.screenshot_dir / "diffs"
        
        for d in [self.baseline_dir, self.current_dir, self.diff_dir]:
            d.mkdir(parents=True, exist_ok=True)
    
    def capture_screenshot(self, driver, name: str, is_baseline: bool = False) -> str:
        """Capture and save screenshot"""
        try:
            target_dir = self.baseline_dir if is_baseline else self.current_dir
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{name}_{timestamp}.png"
            filepath = target_dir / filename
            
            driver.save_screenshot(str(filepath))
            logger.info(f"Screenshot saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error capturing screenshot: {str(e)}")
            return ""
    
    def capture_element_screenshot(self, element, name: str) -> str:
        """Capture screenshot of specific element"""
        try:
            target_dir = self.current_dir
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"element_{name}_{timestamp}.png"
            filepath = target_dir / filename
            
            # Get element location and size
            location = element.location
            size = element.size
            
            # Capture full page
            driver = element._parent
            full_screenshot = driver.save_screenshot(str(filepath))
            
            return str(filepath)
        except Exception as e:
            logger.error(f"Error capturing element screenshot: {str(e)}")
            return ""


class VisualComparator:
    """Compares images for visual regression"""
    
    def __init__(self, threshold: float = 0.95):
        self.threshold = threshold
    
    def compare_screenshots(
        self,
        baseline_path: str,
        current_path: str,
        output_path: Optional[str] = None
    ) -> VisualDiff:
        """Compare baseline and current screenshots"""
        try:
            baseline_img = cv2.imread(baseline_path, cv2.IMREAD_COLOR)
            current_img = cv2.imread(current_path, cv2.IMREAD_COLOR)
            
            if baseline_img is None or current_img is None:
                logger.error("Could not read one or both images")
                return VisualDiff(False, 0.0, 100.0, [])
            
            # Ensure same size
            if baseline_img.shape != current_img.shape:
                current_img = cv2.resize(current_img, 
                    (baseline_img.shape[1], baseline_img.shape[0]))
            
            # Calculate difference
            diff = cv2.absdiff(baseline_img, current_img)
            similarity_score = 1.0 - (np.sum(diff) / (diff.shape[0] * diff.shape[1] * diff.shape[2] * 255))
            
            # Find changed areas
            changed_areas = self._find_changed_regions(diff)
            difference_percentage = (len(changed_areas) / (diff.shape[0] * diff.shape[1])) * 100
            
            # Create diff image if needed
            diff_image_path = None
            if output_path:
                diff_image_path = self._create_diff_image(
                    baseline_img, current_img, changed_areas, output_path)
            
            similar = similarity_score >= self.threshold
            
            return VisualDiff(
                similar=similar,
                similarity_score=similarity_score,
                difference_percentage=difference_percentage,
                changed_areas=changed_areas,
                diff_image_path=diff_image_path
            )
        except Exception as e:
            logger.error(f"Error comparing screenshots: {str(e)}")
            return VisualDiff(False, 0.0, 100.0, [])
    
    @staticmethod
    def _find_changed_regions(diff_img: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Find regions that changed"""
        # Convert to grayscale
        gray = cv2.cvtColor(diff_img, cv2.COLOR_BGR2GRAY)
        
        # Threshold to get binary image
        _, binary = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        changed_areas = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w > 5 and h > 5:  # Filter small changes
                changed_areas.append((x, y, w, h))
        
        return changed_areas
    
    @staticmethod
    def _create_diff_image(
        baseline: np.ndarray,
        current: np.ndarray,
        changed_areas: List[Tuple[int, int, int, int]],
        output_path: str
    ) -> str:
        """Create visualization of differences"""
        result = baseline.copy()
        
        for x, y, w, h in changed_areas:
            cv2.rectangle(result, (x, y), (x + w, y + h), (0, 0, 255), 2)
        
        cv2.imwrite(output_path, result)
        return output_path


class DiffAnalyzer:
    """Analyzes visual differences"""
    
    @staticmethod
    def categorize_change(diff: VisualDiff) -> str:
        """Categorize the type of visual change"""
        if diff.similarity_score > 0.99:
            return "no_change"
        elif diff.similarity_score > 0.95:
            return "minor_change"
        elif diff.similarity_score > 0.85:
            return "moderate_change"
        else:
            return "major_change"
    
    @staticmethod
    def generate_report(diff: VisualDiff) -> dict:
        """Generate visual regression report"""
        return {
            'status': 'PASS' if diff.similar else 'FAIL',
            'similarity_score': round(diff.similarity_score, 4),
            'difference_percentage': round(diff.difference_percentage, 2),
            'changed_areas_count': len(diff.changed_areas),
            'category': DiffAnalyzer.categorize_change(diff),
            'diff_image': diff.diff_image_path
        }
