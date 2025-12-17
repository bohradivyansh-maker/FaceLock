"""
Face Authentication Module
Verifies user identity against stored owner face embedding with intrusion detection.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import cv2
import face_recognition
import numpy as np
from datetime import datetime
from Biometrics.face_registration import FaceRegistration

try:
    from Alerts.telegram_alert import send_intruder_alert
    ALERTS_AVAILABLE = True
except ImportError:
    ALERTS_AVAILABLE = False


class FaceAuthentication:
    """Handles face authentication with intrusion detection."""
    
    def __init__(self, data_dir="face_data", intrusion_dir="intrusions", app_name="Facelock"):
        """
        Initialize the face authentication system.
        
        Args:
            data_dir (str): Directory containing encrypted face data
            intrusion_dir (str): Directory to store intruder images
            app_name (str): Application name for intrusion image naming
        """
        self.data_dir = Path(data_dir)
        self.intrusion_dir = Path(intrusion_dir)
        self.intrusion_dir.mkdir(exist_ok=True)
        self.app_name = app_name
        self.distance_threshold = 0.45
        self.max_attempts = 3
        self.registrar = FaceRegistration(data_dir=data_dir)
        
    def load_owner_embedding(self):
        """
        Load and decrypt the owner's face embedding.
        
        Returns:
            numpy.ndarray: Owner's face embedding (128-dimensional vector)
            
        Raises:
            FileNotFoundError: If no registered face data exists
        """
        try:
            owner_encoding = self.registrar.load_and_decrypt()
            print("✓ Owner face embedding loaded successfully")
            return owner_encoding
        except FileNotFoundError as e:
            raise FileNotFoundError(
                "No registered owner face found. Please run registration first."
            ) from e
    
    def capture_and_encode_face(self, cap, timeout_frames=100):
        """
        Capture a frame and extract face encoding.
        
        Args:
            cap: OpenCV VideoCapture object
            timeout_frames (int): Maximum frames to try before giving up
            
        Returns:
            tuple: (face_encoding, frame) or (None, frame) if no face detected
        """
        attempts = 0
        
        while attempts < timeout_frames:
            ret, frame = cap.read()
            
            if not ret:
                attempts += 1
                continue
            
            # Convert BGR to RGB for face_recognition
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces and get encodings
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            # Display feedback
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            if len(face_encodings) == 1:
                # Exactly one face detected - return it
                return face_encodings[0], frame
            elif len(face_encodings) > 1:
                # Multiple faces detected
                cv2.putText(frame, "Multiple faces detected!", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                # No face detected
                cv2.putText(frame, "No face detected - please position your face", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Face Authentication", frame)
            cv2.waitKey(1)
            
            attempts += 1
        
        # Timeout reached - return last frame without encoding
        return None, frame
    
    def save_intruder_image(self, frame, attempt_number):
        """
        Save intruder image with timestamp and application name.
        
        Args:
            frame: OpenCV frame (BGR format)
            attempt_number (int): Current attempt number
            
        Returns:
            Path: Path to saved image file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.app_name}_intrusion_{timestamp}_attempt{attempt_number}.jpg"
        filepath = self.intrusion_dir / filename
        
        cv2.imwrite(str(filepath), frame)
        print(f"⚠ Intrusion image saved: {filepath}")
        
        # Send alert notification on every failed attempt
        if ALERTS_AVAILABLE:
            try:
                send_intruder_alert(
                    app_name=self.app_name,
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    image_path=str(filepath)
                )
                print(f"📧 Telegram alert sent successfully")
            except Exception as e:
                print(f"Alert notification failed: {e}")
        
        return filepath
    
    def compare_faces(self, unknown_encoding, owner_encoding):
        """
        Compare unknown face encoding with owner's encoding.
        
        Args:
            unknown_encoding: Face encoding to verify
            owner_encoding: Owner's registered face encoding
            
        Returns:
            tuple: (is_match: bool, distance: float)
        """
        # Compute face distance (lower is more similar)
        distance = face_recognition.face_distance([owner_encoding], unknown_encoding)[0]
        is_match = distance <= self.distance_threshold
        
        return is_match, distance
    
    def authenticate(self):
        """
        Main authentication flow with intrusion detection.
        
        Returns:
            bool: True if authenticated, False otherwise
        """
        cap = None
        
        try:
            # Load owner's face embedding
            print("=" * 60)
            print("FACE AUTHENTICATION SYSTEM")
            print("=" * 60)
            print("\nLoading owner face data...")
            
            owner_encoding = self.load_owner_embedding()
            
            # Open webcam
            print("Opening webcam...")
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                raise RuntimeError("Could not access webcam")
            
            print(f"\n📹 Webcam activated. Max attempts: {self.max_attempts}")
            print(f"Distance threshold: {self.distance_threshold}")
            print("\nPlease position your face in front of the camera...")
            
            # Authentication loop
            for attempt in range(1, self.max_attempts + 1):
                print(f"\n[Attempt {attempt}/{self.max_attempts}]")
                
                # Capture and encode face
                face_encoding, frame = self.capture_and_encode_face(cap)
                
                if face_encoding is None:
                    print(f"❌ No valid face detected in attempt {attempt}")
                    self.save_intruder_image(frame, attempt)
                    continue
                
                # Compare with owner's face
                is_match, distance = self.compare_faces(face_encoding, owner_encoding)
                
                print(f"   Face distance: {distance:.4f} (threshold: {self.distance_threshold})")
                
                if is_match:
                    print("\n" + "=" * 60)
                    print("✅ AUTHENTICATION SUCCESSFUL")
                    print("=" * 60)
                    print(f"   Identity verified with distance: {distance:.4f}")
                    return True
                else:
                    print(f"❌ Authentication failed - face does not match owner")
                    self.save_intruder_image(frame, attempt)
            
            # All attempts exhausted
            print("\n" + "=" * 60)
            print("🚫 AUTHENTICATION FAILED")
            print("=" * 60)
            print(f"Maximum attempts ({self.max_attempts}) reached.")
            print(f"Intruder images saved to: {self.intrusion_dir.absolute()}")
            
            return False
            
        except FileNotFoundError as e:
            print(f"\n❌ Error: {str(e)}")
            return False
            
        except Exception as e:
            print(f"\n❌ Authentication error: {str(e)}")
            return False
            
        finally:
            # Ensure camera is always released
            if cap is not None:
                cap.release()
            cv2.destroyAllWindows()
            print("\n📷 Camera released")


class QuickAuth:
    """Simplified authentication interface for quick verification."""
    
    @staticmethod
    def verify(data_dir="face_data", intrusion_dir="intrusions", app_name="Facelock"):
        """
        Quick authentication method.
        
        Args:
            data_dir (str): Directory containing encrypted face data
            intrusion_dir (str): Directory to store intruder images
            app_name (str): Application name for intrusion image naming
            
        Returns:
            bool: True if authenticated, False otherwise
        """
        authenticator = FaceAuthentication(
            data_dir=data_dir,
            intrusion_dir=intrusion_dir,
            app_name=app_name
        )
        return authenticator.authenticate()


def main():
    """Main entry point for face authentication."""
    authenticator = FaceAuthentication()
    authenticated = authenticator.authenticate()
    
    if authenticated:
        print("\n🔓 Access granted")
    else:
        print("\n🔒 Access denied")
    
    return authenticated


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
