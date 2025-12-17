"""
Application Manager Module
Handles encrypted storage and retrieval of locked application paths.
"""

import json
from pathlib import Path
from cryptography.fernet import Fernet


class AppManager:
    """Manages locked application data with encrypted storage."""
    
    def __init__(self, data_dir="face_data"):
        """
        Initialize the application manager.
        
        Args:
            data_dir (str): Directory to store encrypted app data
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.key_file = self.data_dir / "key.key"
        self.app_data_file = self.data_dir / "locked_apps.enc"
    
    def _get_or_create_key(self):
        """
        Get existing encryption key or create new one.
        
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
    
    def load_apps(self):
        """
        Load and decrypt locked application list.
        
        Returns:
            list: List of dictionaries with app info
                  [{"name": "App.exe", "path": "C:/path/to/app.exe", "locked": True}, ...]
        """
        if not self.app_data_file.exists():
            return []
        
        try:
            key = self._get_or_create_key()
            fernet = Fernet(key)
            
            with open(self.app_data_file, "rb") as f:
                encrypted_data = f.read()
            
            decrypted_data = fernet.decrypt(encrypted_data)
            apps = json.loads(decrypted_data.decode('utf-8'))
            
            return apps
        except Exception as e:
            print(f"Error loading apps: {e}")
            return []
    
    def save_apps(self, apps):
        """
        Encrypt and save locked application list.
        
        Args:
            apps (list): List of app dictionaries to save
        """
        try:
            key = self._get_or_create_key()
            fernet = Fernet(key)
            
            json_data = json.dumps(apps, indent=2)
            encrypted_data = fernet.encrypt(json_data.encode('utf-8'))
            
            with open(self.app_data_file, "wb") as f:
                f.write(encrypted_data)
            
            return True
        except Exception as e:
            print(f"Error saving apps: {e}")
            return False
    
    def add_app(self, app_path):
        """
        Add a new application to the locked list.
        
        Args:
            app_path (str): Full path to the application executable
            
        Returns:
            bool: True if added successfully, False if already exists or error
        """
        app_path = str(Path(app_path).resolve())
        apps = self.load_apps()
        
        # Check if already exists
        if any(app['path'] == app_path for app in apps):
            return False
        
        # Extract filename
        app_name = Path(app_path).name
        
        # Add new app
        apps.append({
            "name": app_name,
            "path": app_path,
            "locked": True
        })
        
        return self.save_apps(apps)
    
    def remove_app(self, app_path):
        """
        Remove an application from the locked list.
        
        Args:
            app_path (str): Full path to the application to remove
            
        Returns:
            bool: True if removed successfully, False otherwise
        """
        apps = self.load_apps()
        original_count = len(apps)
        
        # Filter out the app to remove
        apps = [app for app in apps if app['path'] != app_path]
        
        if len(apps) < original_count:
            return self.save_apps(apps)
        
        return False
    
    def toggle_lock_status(self, app_path):
        """
        Toggle the lock status of an application.
        
        Args:
            app_path (str): Full path to the application
            
        Returns:
            bool: New lock status (True/False) or None if not found
        """
        apps = self.load_apps()
        
        for app in apps:
            if app['path'] == app_path:
                app['locked'] = not app['locked']
                self.save_apps(apps)
                return app['locked']
        
        return None
    
    def get_app_status(self, app_path):
        """
        Get the lock status of an application.
        
        Args:
            app_path (str): Full path to the application
            
        Returns:
            bool: Lock status or None if not found
        """
        apps = self.load_apps()
        
        for app in apps:
            if app['path'] == app_path:
                return app['locked']
        
        return None
    
    def clear_all_apps(self):
        """
        Remove all applications from the locked list.
        
        Returns:
            bool: True if cleared successfully
        """
        return self.save_apps([])
