"""
Example usage of Facelock face registration and authentication system.
"""

from Biometrics.face_registration import FaceRegistration
from Biometrics.face_authentication import FaceAuthentication, QuickAuth


def example_registration():
    """Example: Register owner's face."""
    print("EXAMPLE 1: Face Registration")
    print("-" * 40)
    
    registrar = FaceRegistration(data_dir="face_data")
    success = registrar.register()
    
    return success


def example_authentication():
    """Example: Authenticate user against registered face."""
    print("\nEXAMPLE 2: Face Authentication")
    print("-" * 40)
    
    authenticator = FaceAuthentication(
        data_dir="face_data",
        intrusion_dir="intrusions",
        app_name="MySecureApp"
    )
    
    authenticated = authenticator.authenticate()
    
    return authenticated


def example_quick_auth():
    """Example: Quick authentication using static method."""
    print("\nEXAMPLE 3: Quick Authentication")
    print("-" * 40)
    
    authenticated = QuickAuth.verify(app_name="QuickTest")
    
    return authenticated


def example_custom_threshold():
    """Example: Authentication with custom threshold."""
    print("\nEXAMPLE 4: Custom Threshold")
    print("-" * 40)
    
    authenticator = FaceAuthentication()
    authenticator.distance_threshold = 0.40  # Stricter threshold
    authenticator.max_attempts = 5  # More attempts
    
    authenticated = authenticator.authenticate()
    
    return authenticated


if __name__ == "__main__":
    # Run examples
    print("=" * 60)
    print("FACELOCK USAGE EXAMPLES")
    print("=" * 60)
    
    # Uncomment the example you want to run:
    
    # 1. First time setup - register your face
    # example_registration()
    
    # 2. Authenticate against registered face
    # example_authentication()
    
    # 3. Quick authentication (one-liner)
    # example_quick_auth()
    
    # 4. Custom configuration
    # example_custom_threshold()
    
    print("\nUncomment the desired example in example_usage.py to run it.")
