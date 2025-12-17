"""
Secure Application Launcher
Launches applications only after successful face authentication.
"""

import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Biometrics.face_authentication import FaceAuthentication


class SecureLauncher:
    """Secure launcher with face authentication."""
    
    def __init__(self, log_dir="logs"):
        """
        Initialize the secure launcher.
        
        Args:
            log_dir (str): Directory to store access logs
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.log_file = self.log_dir / "access_log.txt"
        self.setup_logging()
    
    def setup_logging(self):
        """Configure logging for access attempts."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def validate_exe_path(self, exe_path):
        """
        Validate that the provided path is a valid executable.
        
        Args:
            exe_path (str): Path to the executable
            
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        if not exe_path:
            return False, "No executable path provided"
        
        path = Path(exe_path)
        
        if not path.exists():
            return False, f"Executable not found: {exe_path}"
        
        if not path.is_file():
            return False, f"Path is not a file: {exe_path}"
        
        if path.suffix.lower() not in ['.exe', '.bat', '.cmd', '.com']:
            return False, f"Not a valid executable type: {path.suffix}"
        
        return True, None
    
    def log_access_attempt(self, exe_path, success, reason=None):
        """
        Log access attempt to file.
        
        Args:
            exe_path (str): Path to the executable
            success (bool): Whether access was granted
            reason (str): Reason for denial (if applicable)
        """
        status = "GRANTED" if success else "DENIED"
        app_name = Path(exe_path).name
        
        log_entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'application': app_name,
            'path': str(exe_path),
            'status': status,
            'reason': reason or 'Authentication successful' if success else 'Authentication failed'
        }
        
        if success:
            self.logger.info(
                f"ACCESS {status} | App: {app_name} | Path: {exe_path}"
            )
        else:
            self.logger.warning(
                f"ACCESS {status} | App: {app_name} | Reason: {log_entry['reason']}"
            )
    
    def launch_application(self, exe_path, args=None):
        """
        Launch application using subprocess.
        
        Args:
            exe_path (str): Path to the executable
            args (list): Additional command-line arguments
            
        Returns:
            bool: True if launched successfully, False otherwise
        """
        try:
            command = [str(exe_path)]
            
            if args:
                command.extend(args)
            
            self.logger.info(f"Launching: {' '.join(command)}")
            
            # Launch the process without waiting for it to complete
            if sys.platform == 'win32':
                # For Windows - use startfile for GUI apps or Popen without special flags
                try:
                    # Try using os.startfile for .exe files (simplest method)
                    import os
                    os.startfile(str(exe_path))
                except:
                    # Fallback to subprocess without problematic flags
                    subprocess.Popen(
                        command,
                        shell=False,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
            else:
                # For other platforms
                subprocess.Popen(
                    command,
                    start_new_session=True
                )
            
            self.logger.info(f"Application launched successfully: {Path(exe_path).name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to launch application: {e}")
            return False
    
    def launch_with_authentication(self, exe_path, args=None):
        """
        Main launcher flow with face authentication.
        
        Args:
            exe_path (str): Path to the executable to launch
            args (list): Additional command-line arguments
            
        Returns:
            bool: True if authenticated and launched, False otherwise
        """
        print("=" * 60)
        print("SECURE APPLICATION LAUNCHER")
        print("=" * 60)
        
        # Step 1: Validate executable path
        is_valid, error_msg = self.validate_exe_path(exe_path)
        
        if not is_valid:
            self.log_access_attempt(exe_path, False, error_msg)
            print(f"\n❌ {error_msg}")
            return False
        
        app_name = Path(exe_path).name
        print(f"\n📱 Application: {app_name}")
        print(f"📂 Path: {exe_path}")
        
        # Step 2: Perform face authentication
        print("\n🔐 Face authentication required...")
        print("-" * 60)
        
        try:
            authenticator = FaceAuthentication(app_name=app_name)
            authenticated = authenticator.authenticate()
            
            if authenticated:
                # Step 3: Launch application
                self.log_access_attempt(exe_path, True)
                
                print("\n" + "=" * 60)
                print("✅ ACCESS GRANTED")
                print("=" * 60)
                
                launch_success = self.launch_application(exe_path, args)
                
                if launch_success:
                    print(f"\n🚀 {app_name} is now running")
                    return True
                else:
                    self.logger.error(f"Launch failed for: {app_name}")
                    print(f"\n❌ Failed to launch {app_name}")
                    return False
            else:
                # Authentication failed
                self.log_access_attempt(exe_path, False, "Face authentication failed")
                
                print("\n" + "=" * 60)
                print("🚫 ACCESS DENIED")
                print("=" * 60)
                print(f"\n🔒 {app_name} execution blocked")
                print(f"📝 Access attempt logged to: {self.log_file}")
                
                return False
                
        except FileNotFoundError:
            error_msg = "No registered owner face found. Please run registration first."
            self.log_access_attempt(exe_path, False, error_msg)
            print(f"\n❌ {error_msg}")
            return False
            
        except Exception as e:
            error_msg = f"Authentication error: {str(e)}"
            self.log_access_attempt(exe_path, False, error_msg)
            print(f"\n❌ {error_msg}")
            return False


def main():
    """Main entry point for the secure launcher."""
    if len(sys.argv) < 2:
        print("=" * 60)
        print("SECURE APPLICATION LAUNCHER")
        print("=" * 60)
        print("\nUsage:")
        print(f"  python {Path(__file__).name} <path_to_exe> [args...]")
        print("\nExamples:")
        print(f"  python {Path(__file__).name} C:\\Windows\\System32\\notepad.exe")
        print(f"  python {Path(__file__).name} \"C:\\Program Files\\MyApp\\app.exe\"")
        print(f"  python {Path(__file__).name} calc.exe")
        print("\nNote: Applications require face authentication before launching.")
        sys.exit(1)
    
    exe_path = sys.argv[1]
    additional_args = sys.argv[2:] if len(sys.argv) > 2 else None
    
    launcher = SecureLauncher()
    success = launcher.launch_with_authentication(exe_path, additional_args)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
