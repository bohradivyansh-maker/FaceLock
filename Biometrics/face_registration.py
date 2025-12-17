"""
Face Registration Module
Captures face samples, computes embeddings, and securely stores owner's face data.
"""

import cv2
import face_recognition
import numpy as np
import pickle
import time
from pathlib import Path
from cryptography.fernet import Fernet


class FaceRegistration:
    """Handles face registration process for the owner."""
    
    def __init__(self, data_dir="face_data"):
        """
        Initialize the face registration system.
        
        Args:
            data_dir (str): Directory to store face data and encryption key
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.key_file = self.data_dir / "key.key"
        self.face_data_file = self.data_dir / "owner_face.enc"
        self.num_samples = 5
        
    def generate_or_load_key(self):
        """
        Generate a new encryption key or load existing one.
        
        Returns:
            bytes: Encryption key
        """
        if self.key_file.exists():
            with open(self.key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            return key
    
    def capture_face_samples(self):
        """
        Capture face samples from webcam.
        
        Returns:
            list: List of face encodings (128-dimensional vectors)
        """
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            raise RuntimeError("Could not access webcam")
        
        encodings = []
        print(f"\n📸 Starting face capture. Please look at the camera.")
        print(f"Capturing {self.num_samples} samples...\n")
        
        attempts = 0
        max_attempts_per_sample = 50  # Max frames to try per sample
        
        while len(encodings) < self.num_samples:
            ret, frame = cap.read()
            
            if not ret:
                print("Failed to grab frame")
                break
            
            # Convert BGR to RGB for face_recognition
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detect faces and get encodings
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            # Draw rectangle around detected faces
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Display frame with detection info
            cv2.putText(frame, f"Samples: {len(encodings)}/{self.num_samples}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            if face_encodings:
                cv2.putText(frame, "Face detected! Hold still...", 
                           (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(frame, "No face detected", 
                           (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Face Registration", frame)
            
            # If exactly one face is detected, save the encoding
            if len(face_encodings) == 1:
                encodings.append(face_encodings[0])
                print(f"✓ Sample {len(encodings)}/{self.num_samples} captured")
                time.sleep(0.5)  # Brief pause between captures
                attempts = 0
            elif len(face_encodings) > 1:
                print("⚠ Multiple faces detected. Please ensure only one person is visible.")
                attempts += 1
            else:
                attempts += 1
                if attempts % 10 == 0:
                    print(f"⏳ No face detected. Please position your face clearly in view.")
            
            # Check for max attempts
            if attempts >= max_attempts_per_sample * self.num_samples:
                print("\n❌ Too many failed attempts. Please try again later.")
                break
            
            # Press 'q' to quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n⏹ Registration cancelled by user.")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if len(encodings) < self.num_samples:
            raise ValueError(f"Only captured {len(encodings)} samples. Need {self.num_samples}.")
        
        return encodings
    
    def compute_average_embedding(self, encodings):
        """
        Compute the average of multiple face encodings.
        
        Args:
            encodings (list): List of face encodings
            
        Returns:
            numpy.ndarray: Average face encoding (128-dimensional vector)
        """
        if not encodings:
            raise ValueError("No encodings provided")
        
        # Stack encodings and compute mean along axis 0
        encodings_array = np.array(encodings)
        average_encoding = np.mean(encodings_array, axis=0)
        
        print(f"\n✓ Averaged {len(encodings)} face samples into single embedding")
        print(f"  Embedding shape: {average_encoding.shape}")
        
        return average_encoding
    
    def encrypt_and_save(self, face_encoding):
        """
        Encrypt face encoding and save to disk.
        
        Args:
            face_encoding (numpy.ndarray): Face encoding to save
        """
        # Generate or load encryption key
        key = self.generate_or_load_key()
        fernet = Fernet(key)
        
        # Serialize the face encoding
        serialized_data = pickle.dumps(face_encoding)
        
        # Encrypt the data
        encrypted_data = fernet.encrypt(serialized_data)
        
        # Save to file
        with open(self.face_data_file, "wb") as f:
            f.write(encrypted_data)
        
        print(f"\n🔒 Face data encrypted and saved to: {self.face_data_file}")
        print(f"🔑 Encryption key saved to: {self.key_file}")
    
    def load_and_decrypt(self):
        """
        Load and decrypt face encoding from disk.
        
        Returns:
            numpy.ndarray: Decrypted face encoding
        """
        if not self.face_data_file.exists():
            raise FileNotFoundError("No registered face data found")
        
        if not self.key_file.exists():
            raise FileNotFoundError("Encryption key not found")
        
        # Load key
        with open(self.key_file, "rb") as f:
            key = f.read()
        
        fernet = Fernet(key)
        
        # Load encrypted data
        with open(self.face_data_file, "rb") as f:
            encrypted_data = f.read()
        
        # Decrypt and deserialize
        decrypted_data = fernet.decrypt(encrypted_data)
        face_encoding = pickle.loads(decrypted_data)
        
        return face_encoding
    
    def register(self):
        """
        Main registration flow: capture, compute, encrypt, and save.
        
        Returns:
            bool: True if registration successful, False otherwise
        """
        try:
            print("=" * 60)
            print("FACE REGISTRATION SYSTEM")
            print("=" * 60)
            
            # Step 1: Capture face samples
            print("\n[1/3] Capturing face samples...")
            encodings = self.capture_face_samples()
            
            # Step 2: Compute average embedding
            print("\n[2/3] Computing average embedding...")
            average_encoding = self.compute_average_embedding(encodings)
            
            # Step 3: Encrypt and save
            print("\n[3/3] Encrypting and saving...")
            self.encrypt_and_save(average_encoding)
            
            print("\n" + "=" * 60)
            print("✅ REGISTRATION SUCCESSFUL")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Registration failed: {str(e)}")
            return False


def main():
    """Main entry point for face registration."""
    registrar = FaceRegistration()
    success = registrar.register()
    
    if success:
        print("\nYou can now use this registered face for authentication.")
    else:
        print("\nPlease try registering again.")


if __name__ == "__main__":
    main()
