"""
Webcam Snapshot Module
Captures intruder images when authentication fails.
Security-critical: Must always release camera resources.
"""

import cv2
from pathlib import Path
from datetime import datetime


def capture_intruder_snapshot(app_name, intrusion_dir="intrusions"):
    """
    Capture a single webcam frame and save as intruder evidence.
    
    Args:
        app_name (str): Name of the application being accessed
        intrusion_dir (str): Directory to store intruder images
        
    Returns:
        str: Absolute path to saved image, or None if capture failed
    """
    cap = None
    
    try:
        # Ensure intrusion directory exists
        intrusion_path = Path(intrusion_dir)
        intrusion_path.mkdir(exist_ok=True)
        
        # Generate timestamped filename
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"{app_name}_{timestamp}.jpg"
        filepath = intrusion_path / filename
        
        # Open webcam
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return None
        
        # Capture frame
        ret, frame = cap.read()
        
        if not ret or frame is None:
            return None
        
        # Save image
        success = cv2.imwrite(str(filepath), frame)
        
        if not success:
            return None
        
        # Return absolute path
        return str(filepath.resolve())
        
    except Exception:
        # Fail silently - return None
        return None
        
    finally:
        # ALWAYS release camera
        if cap is not None:
            cap.release()


def capture_multiple_snapshots(app_name, count=3, intrusion_dir="intrusions"):
    """
    Capture multiple snapshots with slight delays between captures.
    
    Args:
        app_name (str): Name of the application being accessed
        count (int): Number of snapshots to capture
        intrusion_dir (str): Directory to store intruder images
        
    Returns:
        list: List of absolute paths to saved images (empty list on failure)
    """
    cap = None
    saved_images = []
    
    try:
        # Ensure intrusion directory exists
        intrusion_path = Path(intrusion_dir)
        intrusion_path.mkdir(exist_ok=True)
        
        # Open webcam once
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            return []
        
        # Allow camera to warm up
        for _ in range(5):
            cap.read()
        
        # Capture multiple frames
        for i in range(count):
            ret, frame = cap.read()
            
            if not ret or frame is None:
                continue
            
            # Generate timestamped filename
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"{app_name}_{timestamp}_{i+1}.jpg"
            filepath = intrusion_path / filename
            
            # Save image
            success = cv2.imwrite(str(filepath), frame)
            
            if success:
                saved_images.append(str(filepath.resolve()))
            
            # Small delay between captures
            cv2.waitKey(100)
        
        return saved_images
        
    except Exception:
        # Fail silently - return what we captured so far
        return saved_images
        
    finally:
        # ALWAYS release camera
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
