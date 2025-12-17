"""
Application Lock GUI Module
PyQt5 interface for managing locked applications.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QFileDialog,
    QLabel, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont
from Core.app_manager import AppManager


class AppLockGUI(QMainWindow):
    """Main GUI window for managing locked applications."""
    
    def __init__(self):
        super().__init__()
        self.app_manager = AppManager()
        self.init_ui()
        self.load_apps()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Facelock - Application Manager")
        self.setGeometry(100, 100, 700, 500)
        self.setMinimumSize(600, 400)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Header
        header_layout = self.create_header()
        main_layout.addLayout(header_layout)
        
        # List widget
        self.app_list = QListWidget()
        self.app_list.setStyleSheet("""
            QListWidget {
                border: 2px solid #cccccc;
                border-radius: 5px;
                background-color: #ffffff;
                font-size: 12px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #eeeeee;
            }
            QListWidget::item:selected {
                background-color: #e3f2fd;
                color: #000000;
            }
            QListWidget::item:hover {
                background-color: #f5f5f5;
            }
        """)
        main_layout.addWidget(self.app_list)
        
        # Button layout
        button_layout = self.create_button_layout()
        main_layout.addLayout(button_layout)
        
        # Status bar
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 11px;
                padding: 5px;
            }
        """)
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
        
        # Apply modern styling
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
    
    def create_header(self):
        """Create header section with title and info."""
        header_layout = QVBoxLayout()
        
        title = QLabel("🔒 Locked Applications")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #333333; margin-bottom: 5px;")
        
        subtitle = QLabel("Manage applications that require face authentication")
        subtitle.setStyleSheet("color: #666666; font-size: 11px; margin-bottom: 10px;")
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        
        return header_layout
    
    def create_button_layout(self):
        """Create button layout for actions."""
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # Add button
        self.add_btn = QPushButton("➕ Add Application")
        self.add_btn.clicked.connect(self.add_app)
        self.add_btn.setMinimumHeight(40)
        
        # Remove button
        self.remove_btn = QPushButton("🗑️ Remove Selected")
        self.remove_btn.clicked.connect(self.remove_app)
        self.remove_btn.setEnabled(False)
        self.remove_btn.setMinimumHeight(40)
        self.remove_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        
        # Toggle lock button
        self.toggle_btn = QPushButton("🔓 Toggle Lock")
        self.toggle_btn.clicked.connect(self.toggle_lock)
        self.toggle_btn.setEnabled(False)
        self.toggle_btn.setMinimumHeight(40)
        self.toggle_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        
        # Refresh button
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.clicked.connect(self.load_apps)
        self.refresh_btn.setMinimumHeight(40)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
            QPushButton:pressed {
                background-color: #1B5E20;
            }
        """)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.remove_btn)
        button_layout.addWidget(self.toggle_btn)
        button_layout.addWidget(self.refresh_btn)
        
        # Enable/disable buttons based on selection
        self.app_list.itemSelectionChanged.connect(self.on_selection_changed)
        
        return button_layout
    
    def on_selection_changed(self):
        """Handle list selection changes."""
        has_selection = len(self.app_list.selectedItems()) > 0
        self.remove_btn.setEnabled(has_selection)
        self.toggle_btn.setEnabled(has_selection)
    
    def load_apps(self):
        """Load and display locked applications."""
        self.app_list.clear()
        apps = self.app_manager.load_apps()
        
        if not apps:
            self.status_label.setText("No locked applications. Click 'Add Application' to get started.")
        else:
            self.status_label.setText(f"Loaded {len(apps)} application(s)")
        
        for app in apps:
            self.add_app_to_list(app)
    
    def add_app_to_list(self, app):
        """
        Add an application to the list widget.
        
        Args:
            app (dict): App dictionary with name, path, and locked status
        """
        lock_icon = "🔒" if app['locked'] else "🔓"
        status_text = "LOCKED" if app['locked'] else "UNLOCKED"
        
        item_text = f"{lock_icon} {app['name']}\n    {app['path']}\n    Status: {status_text}"
        
        item = QListWidgetItem(item_text)
        item.setData(Qt.UserRole, app['path'])  # Store path in item data
        
        # Color coding based on lock status
        if app['locked']:
            item.setForeground(Qt.black)
        else:
            item.setForeground(Qt.gray)
        
        self.app_list.addItem(item)
    
    def add_app(self):
        """Open file dialog to add a new application."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Application to Lock",
            "",
            "Executable Files (*.exe);;All Files (*.*)"
        )
        
        if file_path:
            success = self.app_manager.add_app(file_path)
            
            if success:
                self.load_apps()
                self.status_label.setText(f"✓ Added: {Path(file_path).name}")
                QMessageBox.information(
                    self,
                    "Success",
                    f"Application added successfully:\n{Path(file_path).name}"
                )
            else:
                self.status_label.setText(f"✗ Failed to add: {Path(file_path).name} (already exists)")
                QMessageBox.warning(
                    self,
                    "Already Exists",
                    "This application is already in the locked list."
                )
    
    def remove_app(self):
        """Remove selected application from the list."""
        selected_items = self.app_list.selectedItems()
        
        if not selected_items:
            return
        
        selected_item = selected_items[0]
        app_path = selected_item.data(Qt.UserRole)
        app_name = Path(app_path).name
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self,
            "Confirm Removal",
            f"Remove '{app_name}' from locked applications?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success = self.app_manager.remove_app(app_path)
            
            if success:
                self.load_apps()
                self.status_label.setText(f"✓ Removed: {app_name}")
            else:
                self.status_label.setText(f"✗ Failed to remove: {app_name}")
                QMessageBox.warning(self, "Error", "Failed to remove application.")
    
    def toggle_lock(self):
        """Toggle lock status of selected application."""
        selected_items = self.app_list.selectedItems()
        
        if not selected_items:
            return
        
        selected_item = selected_items[0]
        app_path = selected_item.data(Qt.UserRole)
        app_name = Path(app_path).name
        
        new_status = self.app_manager.toggle_lock_status(app_path)
        
        if new_status is not None:
            self.load_apps()
            status_text = "LOCKED" if new_status else "UNLOCKED"
            self.status_label.setText(f"✓ {app_name} is now {status_text}")
            
            # Reselect the item
            for i in range(self.app_list.count()):
                item = self.app_list.item(i)
                if item.data(Qt.UserRole) == app_path:
                    self.app_list.setCurrentItem(item)
                    break
        else:
            self.status_label.setText(f"✗ Failed to toggle lock status")


def main():
    """Main entry point for the GUI application."""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    window = AppLockGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
