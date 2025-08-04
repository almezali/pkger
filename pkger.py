#!/usr/bin/env python3
"""
PKGER - Professional Package Manager
Version: v0.1.38-7
Developer: almezali
Date: 2025

A comprehensive package manager application that rivals pamac & octopi
with multiple integrated functions, beautiful modern UI, and all contained
in a single Python file. Optimized for 800x600 resolution.
Now includes local package installation support for .pkg.tar.zst files.
"""

import os
import sys
import subprocess
import json
import threading
import time
import re
from datetime import datetime
from pathlib import Path
import getpass

try:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
except ImportError:
    print("PyQt5 is required. Install it with: pip install PyQt5")
    sys.exit(1)

# Application metadata
APP_NAME = "PKGER"
APP_VERSION = "v0.1.38-7"
APP_DEVELOPER = "almezali"
APP_YEAR = "2025"

# Color scheme - Modern dark theme with purple for Browse PKG
COLORS = {
    'primary': '#2563eb',      # Blue
    'primary_dark': '#1d4ed8',
    'secondary': '#64748b',    # Slate
    'success': '#10b981',      # Green
    'warning': '#f59e0b',      # Amber
    'danger': '#ef4444',       # Red
    'purple': '#8b5cf6',       # Purple for Browse PKG
    'purple_dark': '#7c3aed',  # Darker purple for hover
    'background': '#0f172a',   # Dark slate
    'surface': '#1e293b',      # Slate 800
    'surface_light': '#334155', # Slate 700
    'text': '#f8fafc',         # Slate 50
    'text_muted': '#94a3b8',   # Slate 400
    'border': '#475569'        # Slate 600
}

class SudoDialog(QDialog):
    """Dialog for requesting sudo privileges"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.password = None
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Authentication Required")
        self.setFixedSize(400, 200)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.CustomizeWindowHint)
        
        # Set dark theme
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            QLabel {{
                color: {COLORS['text']};
                font-size: 14px;
            }}
            QLineEdit {{
                background-color: {COLORS['surface']};
                border: 2px solid {COLORS['border']};
                border-radius: 8px;
                color: {COLORS['text']};
                font-size: 14px;
                padding: 10px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary']};
            }}
            QPushButton {{
                background-color: {COLORS['primary']};
                color: {COLORS['text']};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
                font-size: 14px;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['primary_dark']};
            }}
            QPushButton:pressed {{
                background-color: {COLORS['primary_dark']};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Icon and message
        icon_label = QLabel()
        icon_pixmap = QPixmap(48, 48)
        icon_pixmap.fill(QColor(COLORS['warning']))
        painter = QPainter(icon_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(COLORS['text']), 3))
        painter.setFont(QFont("Arial", 24, QFont.Bold))
        painter.drawText(icon_pixmap.rect(), Qt.AlignCenter, "!")
        painter.end()
        icon_label.setPixmap(icon_pixmap)
        icon_label.setAlignment(Qt.AlignCenter)
        
        message_label = QLabel("PKGER requires administrator privileges to manage packages.\nPlease enter your password:")
        message_label.setAlignment(Qt.AlignCenter)
        message_label.setWordWrap(True)
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter your password...")
        self.password_input.returnPressed.connect(self.accept)
        
        # Buttons
        button_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        ok_btn.setDefault(True)
        
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(ok_btn)
        
        layout.addWidget(icon_label)
        layout.addWidget(message_label)
        layout.addWidget(self.password_input)
        layout.addLayout(button_layout)
        
        # Focus on password input
        self.password_input.setFocus()
        
    def accept(self):
        self.password = self.password_input.text()
        super().accept()
        
    def get_password(self):
        return self.password

class ModernButton(QPushButton):
    """Custom modern button with hover effects"""
    def __init__(self, text, color='primary', size='normal', parent=None):
        super().__init__(text, parent)
        self.color = color
        self.size = size
        
        if size == 'small':
            self.setMinimumHeight(30)
        elif size == 'large':
            self.setMinimumHeight(45)
        else:
            self.setMinimumHeight(35)
            
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(self._get_style())
        
    def _get_style(self):
        bg_color = COLORS.get(self.color, COLORS['primary'])
        hover_color = COLORS.get(f'{self.color}_dark', bg_color)
        
        font_size = '12px' if self.size == 'small' else '14px'
        padding = '8px 15px' if self.size == 'small' else '10px 20px'
        
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: {COLORS['text']};
                border: none;
                border-radius: 6px;
                padding: {padding};
                font-weight: 600;
                font-size: {font_size};
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {hover_color};
                transform: translateY(1px);
            }}
            QPushButton:disabled {{
                background-color: {COLORS['secondary']};
                color: {COLORS['text_muted']};
            }}
        """

class ModernCard(QFrame):
    """Modern card widget with shadow effect"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.NoFrame)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['surface']};
                border-radius: 8px;
                border: 1px solid {COLORS['border']};
            }}
        """)

class AnimatedProgressBar(QProgressBar):
    """Advanced progress bar with animations and effects"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(25)
        self.animation = QPropertyAnimation(self, b"value")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        
        # Gradient effect
        self.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COLORS['border']};
                border-radius: 12px;
                text-align: center;
                color: {COLORS['text']};
                background-color: {COLORS['surface']};
                font-weight: bold;
                font-size: 12px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {COLORS['primary']}, 
                    stop: 0.5 {COLORS['primary_dark']}, 
                    stop: 1 {COLORS['primary']});
                border-radius: 10px;
                margin: 2px;
            }}
        """)
        
        # Pulse animation timer
        self.pulse_timer = QTimer()
        self.pulse_timer.timeout.connect(self.pulse_effect)
        self.pulse_state = 0
        
    def setAnimatedValue(self, value):
        """Set value with smooth animation"""
        self.animation.setStartValue(self.value())
        self.animation.setEndValue(value)
        self.animation.start()
        
    def start_pulse(self):
        """Start pulsing effect for indeterminate progress"""
        self.pulse_timer.start(100)
        
    def stop_pulse(self):
        """Stop pulsing effect"""
        self.pulse_timer.stop()
        
    def pulse_effect(self):
        """Create pulsing effect"""
        self.pulse_state = (self.pulse_state + 1) % 20
        opacity = 0.5 + 0.5 * abs(10 - self.pulse_state) / 10
        
        self.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COLORS['border']};
                border-radius: 12px;
                text-align: center;
                color: {COLORS['text']};
                background-color: {COLORS['surface']};
                font-weight: bold;
                font-size: 12px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 rgba(37, 99, 235, {opacity}), 
                    stop: 0.5 rgba(29, 78, 216, {opacity}), 
                    stop: 1 rgba(37, 99, 235, {opacity}));
                border-radius: 10px;
                margin: 2px;
            }}
        """)

class PackageWorker(QThread):
    """Worker thread for package operations"""
    progress = pyqtSignal(str)
    progress_value = pyqtSignal(int)
    finished = pyqtSignal(bool, str)
    output = pyqtSignal(str)
    
    def __init__(self, command, operation_type="install", password=None):
        super().__init__()
        self.command = command
        self.operation_type = operation_type
        self.password = password
        self.process = None
        
    def run(self):
        try:
            self.progress.emit(f"Starting {self.operation_type}...")
            self.progress_value.emit(10)
            
            # Prepare command with sudo if password is provided
            if self.password and not self.command[0] == 'sudo':
                # Use echo to pipe password to sudo
                full_command = f"echo '{self.password}' | sudo -S " + " ".join(self.command)
                self.process = subprocess.Popen(
                    full_command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
            else:
                self.process = subprocess.Popen(
                    self.command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )
            
            self.progress_value.emit(25)
            
            output_lines = []
            while True:
                output = self.process.stdout.readline()
                if output == '' and self.process.poll() is not None:
                    break
                if output:
                    output_lines.append(output.strip())
                    self.output.emit(output.strip())
                    
                    # Update progress based on output patterns
                    if "downloading" in output.lower():
                        self.progress_value.emit(50)
                    elif "installing" in output.lower():
                        self.progress_value.emit(75)
                    elif "removing" in output.lower():
                        self.progress_value.emit(60)
                    elif "loading" in output.lower():
                        self.progress_value.emit(40)
                    
            returncode = self.process.wait()
            self.progress_value.emit(100)
            
            if returncode == 0:
                self.finished.emit(True, f"{self.operation_type.capitalize()} completed successfully!")
            else:
                self.finished.emit(False, f"{self.operation_type.capitalize()} failed with code {returncode}")
                
        except Exception as e:
            self.finished.emit(False, f"Error during {self.operation_type}: {str(e)}")
    
    def stop(self):
        if self.process:
            self.process.terminate()

class PackageSearchWorker(QThread):
    """Worker thread for package searching"""
    results_ready = pyqtSignal(list)
    
    def __init__(self, query, search_type="official"):
        super().__init__()
        self.query = query
        self.search_type = search_type
        
    def run(self):
        try:
            if self.search_type == "official":
                result = subprocess.run(
                    ["pacman", "-Ss", self.query],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                packages = self._parse_pacman_search(result.stdout)
            elif self.search_type == "aur":
                result = subprocess.run(
                    ["yay", "-Ss", self.query],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                packages = self._parse_aur_search(result.stdout)
            else:
                packages = []
                
            self.results_ready.emit(packages)
            
        except subprocess.TimeoutExpired:
            self.results_ready.emit([])
        except Exception:
            self.results_ready.emit([])
    
    def _parse_pacman_search(self, output):
        packages = []
        lines = output.split('\n')
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line and not line.startswith(' '):
                parts = line.split(' ', 1)
                if len(parts) >= 2:
                    name = parts[0]
                    version = parts[1] if len(parts) > 1 else ""
                    
                    description = ""
                    if i + 1 < len(lines) and lines[i + 1].startswith('    '):
                        description = lines[i + 1].strip()
                        i += 1
                    
                    packages.append({
                        'name': name,
                        'version': version,
                        'description': description,
                        'repository': name.split('/')[0] if '/' in name else 'unknown',
                        'installed': self._is_package_installed(name.split('/')[-1])
                    })
            i += 1
        return packages
    
    def _parse_aur_search(self, output):
        packages = []
        lines = output.split('\n')
        for line in lines:
            if line.strip() and not line.startswith(' '):
                parts = line.split(' ', 2)
                if len(parts) >= 2:
                    name = parts[1] if parts[0] == 'aur/' else parts[0]
                    version = parts[1] if parts[0] == 'aur/' else ""
                    description = parts[2] if len(parts) > 2 else ""
                    
                    packages.append({
                        'name': name,
                        'version': version,
                        'description': description,
                        'repository': 'aur',
                        'installed': self._is_package_installed(name)
                    })
        return packages
    
    def _is_package_installed(self, package_name):
        try:
            result = subprocess.run(
                ["pacman", "-Q", package_name],
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False

class PackageListWidget(QListWidget):
    """Custom package list widget with modern styling"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QListWidget {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                color: {COLORS['text']};
                font-size: 13px;
                padding: 6px;
            }}
            QListWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {COLORS['border']};
                border-radius: 4px;
                margin: 1px 0;
            }}
            QListWidget::item:selected {{
                background-color: {COLORS['primary']};
                color: {COLORS['text']};
            }}
            QListWidget::item:hover {{
                background-color: {COLORS['surface_light']};
            }}
        """)

class TerminalWidget(QTextEdit):
    """Terminal output widget"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setMaximumHeight(150)
        self.setStyleSheet(f"""
            QTextEdit {{
                background-color: #000000;
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                color: #00ff00;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 10px;
                padding: 8px;
            }}
        """)
        
    def append_output(self, text):
        """Append text with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.append(f"[{timestamp}] {text}")
        self.ensureCursorVisible()

class PKGER(QMainWindow):
    """Main PKGER application window - Optimized for 800x600"""
    
    def __init__(self):
        super().__init__()
        self.current_worker = None
        self.search_worker = None
        self.packages_cache = []
        self.sudo_password = None
        self.init_ui()
        self.check_dependencies()
        
    def init_ui(self):
        """Initialize the user interface - Optimized for 800x600"""
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION} - by {APP_DEVELOPER}")
        self.setGeometry(100, 100, 800, 600)
        self.setMinimumSize(800, 600)
        self.setMaximumSize(800, 600)
        
        # Set application icon
        self.setWindowIcon(self.create_app_icon())
        
        # Set dark theme
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            QMenuBar {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border-bottom: 1px solid {COLORS['border']};
                padding: 2px;
                font-size: 12px;
            }}
            QMenuBar::item {{
                padding: 6px 10px;
                border-radius: 4px;
            }}
            QMenuBar::item:selected {{
                background-color: {COLORS['primary']};
            }}
            QStatusBar {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border-top: 1px solid {COLORS['border']};
                font-size: 11px;
            }}
        """)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(8, 8, 8, 8)
        
        # Create compact header
        header = self.create_compact_header()
        main_layout.addWidget(header)
        
        # Create search section
        search_section = self.create_search_section()
        main_layout.addWidget(search_section)
        
        # Create main content area
        content_area = self.create_content_area()
        main_layout.addLayout(content_area)
        
        # Create progress section
        progress_section = self.create_progress_section()
        main_layout.addWidget(progress_section)
        
        # Create status bar
        self.create_status_bar()
        
        # Load initial package list
        self.load_installed_packages()
        
    def create_app_icon(self):
        """Create application icon"""
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(COLORS['primary']))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(COLORS['text']), 2))
        painter.setFont(QFont("Arial", 16, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "P")
        painter.end()
        
        return QIcon(pixmap)
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        refresh_action = QAction('Refresh Package List', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.refresh_packages)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        browse_pkg_action = QAction('Browse Local Package...', self)
        browse_pkg_action.setShortcut('Ctrl+O')
        browse_pkg_action.triggered.connect(self.browse_local_package)
        file_menu.addAction(browse_pkg_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu('Tools')
        
        update_system_action = QAction('Update System', self)
        update_system_action.triggered.connect(self.update_system)
        tools_menu.addAction(update_system_action)
        
        clean_cache_action = QAction('Clean Package Cache', self)
        clean_cache_action.triggered.connect(self.clean_cache)
        tools_menu.addAction(clean_cache_action)
        
        fix_broken_action = QAction('Fix Broken Dependencies', self)
        fix_broken_action.triggered.connect(self.fix_broken_dependencies)
        tools_menu.addAction(fix_broken_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_compact_header(self):
        """Create compact application header with Browse PKG button"""
        header_card = ModernCard()
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(12, 8, 12, 8)
        
        # App title
        title_label = QLabel(f"{APP_NAME} {APP_VERSION}")
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text']};
                font-size: 18px;
                font-weight: bold;
            }}
        """)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Quick action buttons
        self.update_btn = ModernButton("Update", "success", "small")
        self.update_btn.clicked.connect(self.update_system)
        
        self.clean_btn = ModernButton("Clean", "warning", "small")
        self.clean_btn.clicked.connect(self.clean_cache)
        
        # NEW: Browse PKG button with purple color
        self.browse_pkg_btn = ModernButton("Browse PKG", "purple", "small")
        self.browse_pkg_btn.clicked.connect(self.browse_local_package)
        self.browse_pkg_btn.setToolTip("Install local .pkg.tar.zst package files")
        
        header_layout.addWidget(self.update_btn)
        header_layout.addWidget(self.clean_btn)
        header_layout.addWidget(self.browse_pkg_btn)
        
        return header_card
    
    def create_search_section(self):
        """Create search section"""
        search_card = ModernCard()
        search_layout = QVBoxLayout(search_card)
        search_layout.setContentsMargins(12, 8, 12, 8)
        
        # Search controls
        search_controls = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search packages...")
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['surface_light']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                color: {COLORS['text']};
                font-size: 13px;
                padding: 8px;
                min-height: 16px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary']};
            }}
        """)
        self.search_input.returnPressed.connect(self.search_packages)
        
        self.search_type = QComboBox()
        self.search_type.addItems(["Official", "AUR", "Installed"])
        self.search_type.setStyleSheet(f"""
            QComboBox {{
                background-color: {COLORS['surface_light']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                color: {COLORS['text']};
                font-size: 13px;
                padding: 8px;
                min-width: 80px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid {COLORS['text']};
            }}
        """)
        
        self.search_btn = ModernButton("Search", "primary", "small")
        self.search_btn.clicked.connect(self.search_packages)
        
        search_controls.addWidget(self.search_input, 1)
        search_controls.addWidget(self.search_type)
        search_controls.addWidget(self.search_btn)
        
        search_layout.addLayout(search_controls)
        
        return search_card
    
    def create_content_area(self):
        """Create main content area"""
        content_layout = QHBoxLayout()
        content_layout.setSpacing(8)
        
        # Left panel - Package list
        left_panel = self.create_left_panel()
        content_layout.addWidget(left_panel, 2)
        
        # Right panel - Actions and terminal
        right_panel = self.create_right_panel()
        content_layout.addWidget(right_panel, 1)
        
        return content_layout
    
    def create_left_panel(self):
        """Create left panel with package list"""
        left_card = ModernCard()
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(12, 8, 12, 8)
        
        # Package list title
        list_title = QLabel("Packages")
        list_title.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text']};
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 4px;
            }}
        """)
        left_layout.addWidget(list_title)
        
        # Package list
        self.package_list = PackageListWidget()
        self.package_list.itemClicked.connect(self.on_package_selected)
        left_layout.addWidget(self.package_list)
        
        # Package count label
        self.package_count_label = QLabel("0 packages")
        self.package_count_label.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text_muted']};
                font-size: 11px;
                margin-top: 4px;
            }}
        """)
        left_layout.addWidget(self.package_count_label)
        
        return left_card
    
    def create_right_panel(self):
        """Create right panel with actions and terminal"""
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(8)
        
        # Action buttons
        actions_card = ModernCard()
        actions_layout = QVBoxLayout(actions_card)
        actions_layout.setContentsMargins(12, 8, 12, 8)
        
        actions_title = QLabel("Actions")
        actions_title.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text']};
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 4px;
            }}
        """)
        actions_layout.addWidget(actions_title)
        
        self.install_btn = ModernButton("Install", "success", "small")
        self.install_btn.clicked.connect(self.install_package)
        self.install_btn.setEnabled(False)
        
        self.remove_btn = ModernButton("Remove", "danger", "small")
        self.remove_btn.clicked.connect(self.remove_package)
        self.remove_btn.setEnabled(False)
        
        self.reinstall_btn = ModernButton("Reinstall", "warning", "small")
        self.reinstall_btn.clicked.connect(self.reinstall_package)
        self.reinstall_btn.setEnabled(False)
        
        actions_layout.addWidget(self.install_btn)
        actions_layout.addWidget(self.remove_btn)
        actions_layout.addWidget(self.reinstall_btn)
        actions_layout.addStretch()
        
        right_layout.addWidget(actions_card)
        
        # Terminal output
        terminal_card = ModernCard()
        terminal_layout = QVBoxLayout(terminal_card)
        terminal_layout.setContentsMargins(12, 8, 12, 8)
        
        terminal_title = QLabel("Output")
        terminal_title.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text']};
                font-size: 14px;
                font-weight: 600;
                margin-bottom: 4px;
            }}
        """)
        terminal_layout.addWidget(terminal_title)
        
        self.terminal = TerminalWidget()
        terminal_layout.addWidget(self.terminal)
        
        right_layout.addWidget(terminal_card)
        
        return right_widget
    
    def create_progress_section(self):
        """Create progress section with advanced progress bar"""
        progress_card = ModernCard()
        progress_layout = QVBoxLayout(progress_card)
        progress_layout.setContentsMargins(12, 8, 12, 8)
        
        # Progress bar
        self.progress_bar = AnimatedProgressBar()
        self.progress_bar.setVisible(False)
        
        # Progress label
        self.progress_label = QLabel("Ready")
        self.progress_label.setStyleSheet(f"""
            QLabel {{
                color: {COLORS['text_muted']};
                font-size: 12px;
                margin-bottom: 4px;
            }}
        """)
        
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        
        return progress_card
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready")
    
    def browse_local_package(self):
        """Browse and select a local .pkg.tar.zst package file"""
        file_dialog = QFileDialog(self)
        file_dialog.setWindowTitle("Select Local Package File")
        file_dialog.setFileMode(QFileDialog.ExistingFile)
        file_dialog.setNameFilter("Arch Package Files (*.pkg.tar.zst *.pkg.tar.xz)")
        file_dialog.setDirectory(os.path.expanduser("~"))
        
        # Set dark theme for file dialog
        file_dialog.setStyleSheet(f"""
            QFileDialog {{
                background-color: {COLORS['background']};
                color: {COLORS['text']};
            }}
            QListView {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['border']};
            }}
            QTreeView {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['border']};
            }}
        """)
        
        if file_dialog.exec_() == QFileDialog.Accepted:
            selected_files = file_dialog.selectedFiles()
            if selected_files:
                package_file = selected_files[0]
                self.install_local_package(package_file)
    
    def install_local_package(self, package_file):
        """Install a local package file"""
        if not os.path.exists(package_file):
            QMessageBox.critical(self, "File Not Found", 
                               f"The selected package file does not exist:\n{package_file}")
            return
        
        # Validate file extension
        if not (package_file.endswith('.pkg.tar.zst') or package_file.endswith('.pkg.tar.xz')):
            QMessageBox.critical(self, "Invalid File", 
                               "Please select a valid Arch package file (.pkg.tar.zst or .pkg.tar.xz)")
            return
        
        if not self.request_sudo_privileges():
            return
        
        package_name = os.path.basename(package_file)
        reply = QMessageBox.question(
            self,
            "Confirm Local Installation",
            f"Are you sure you want to install the local package:\n\n{package_name}\n\nFrom: {package_file}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Use pacman -U for local package installation
            command = ["pacman", "-U", package_file, "--noconfirm"]
            self.terminal.append_output(f"Installing local package: {package_name}")
            self.run_package_operation(command, f"local package installation ({package_name})")
    
    def request_sudo_privileges(self):
        """Request sudo privileges from user"""
        if os.geteuid() == 0:
            return True
            
        dialog = SudoDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            password = dialog.get_password()
            if password:
                # Test the password
                test_command = f"echo '{password}' | sudo -S echo 'test'"
                try:
                    result = subprocess.run(
                        test_command,
                        shell=True,
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        self.sudo_password = password
                        return True
                    else:
                        QMessageBox.critical(self, "Authentication Failed", 
                                           "Incorrect password. Please try again.")
                        return False
                except:
                    QMessageBox.critical(self, "Authentication Failed", 
                                       "Failed to authenticate. Please try again.")
                    return False
        return False
    
    def check_dependencies(self):
        """Check for required dependencies"""
        dependencies = ['pacman']
        missing = []
        
        for dep in dependencies:
            if not self.command_exists(dep):
                missing.append(dep)
        
        if missing:
            msg = f"Missing dependencies: {', '.join(missing)}\n"
            msg += "Some features may not work properly."
            QMessageBox.warning(self, "Missing Dependencies", msg)
    
    def command_exists(self, command):
        """Check if a command exists in PATH"""
        try:
            subprocess.run([command, '--version'], 
                         capture_output=True, 
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def load_installed_packages(self):
        """Load list of installed packages"""
        self.terminal.append_output("Loading installed packages...")
        self.status_bar.showMessage("Loading packages...")
        
        try:
            result = subprocess.run(
                ["pacman", "-Q"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            packages = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split(' ', 1)
                    if len(parts) >= 2:
                        packages.append({
                            'name': parts[0],
                            'version': parts[1],
                            'description': '',
                            'repository': 'installed',
                            'installed': True
                        })
            
            self.update_package_list(packages)
            self.terminal.append_output(f"Loaded {len(packages)} installed packages")
            self.status_bar.showMessage("Ready")
            
        except subprocess.TimeoutExpired:
            self.terminal.append_output("Timeout loading packages")
            self.status_bar.showMessage("Timeout")
        except Exception as e:
            self.terminal.append_output(f"Error loading packages: {str(e)}")
            self.status_bar.showMessage("Error")
    
    def search_packages(self):
        """Search for packages"""
        query = self.search_input.text().strip()
        if not query:
            return
        
        search_type_map = {
            "Official": "official",
            "AUR": "aur",
            "Installed": "installed"
        }
        
        search_type = search_type_map[self.search_type.currentText()]
        
        if search_type == "installed":
            self.search_installed_packages(query)
        else:
            self.terminal.append_output(f"Searching {search_type} packages for: {query}")
            self.status_bar.showMessage(f"Searching {search_type} packages...")
            
            if self.search_worker:
                self.search_worker.quit()
                self.search_worker.wait()
            
            self.search_worker = PackageSearchWorker(query, search_type)
            self.search_worker.results_ready.connect(self.on_search_results)
            self.search_worker.start()
    
    def search_installed_packages(self, query):
        """Search installed packages"""
        try:
            result = subprocess.run(
                ["pacman", "-Qs", query],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            packages = []
            lines = result.stdout.split('\n')
            i = 0
            while i < len(lines):
                line = lines[i].strip()
                if line and not line.startswith(' '):
                    parts = line.split(' ', 1)
                    if len(parts) >= 2:
                        name = parts[1]
                        version = ""
                        
                        try:
                            ver_result = subprocess.run(
                                ["pacman", "-Q", name],
                                capture_output=True,
                                text=True
                            )
                            if ver_result.returncode == 0:
                                version = ver_result.stdout.split(' ', 1)[1].strip()
                        except:
                            pass
                        
                        description = ""
                        if i + 1 < len(lines) and lines[i + 1].startswith('    '):
                            description = lines[i + 1].strip()
                            i += 1
                        
                        packages.append({
                            'name': name,
                            'version': version,
                            'description': description,
                            'repository': 'installed',
                            'installed': True
                        })
                i += 1
            
            self.update_package_list(packages)
            self.terminal.append_output(f"Found {len(packages)} installed packages matching '{query}'")
            
        except Exception as e:
            self.terminal.append_output(f"Error searching installed packages: {str(e)}")
    
    def on_search_results(self, packages):
        """Handle search results"""
        self.update_package_list(packages)
        self.terminal.append_output(f"Found {len(packages)} packages")
        self.status_bar.showMessage("Search completed")
    
    def update_package_list(self, packages):
        """Update the package list widget"""
        self.packages_cache = packages
        self.package_list.clear()
        
        for pkg in packages:
            item_text = f"{pkg['name']} ({pkg['version']})"
            if pkg['installed']:
                item_text += " [INSTALLED]"
            
            if pkg['description']:
                item_text += f"\n{pkg['description'][:80]}..."
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, pkg)
            
            # Color coding
            if pkg['installed']:
                item.setForeground(QColor(COLORS['success']))
            elif pkg['repository'] == 'aur':
                item.setForeground(QColor(COLORS['warning']))
            else:
                item.setForeground(QColor(COLORS['text']))
            
            self.package_list.addItem(item)
        
        self.package_count_label.setText(f"{len(packages)} packages")
    
    def on_package_selected(self, item):
        """Handle package selection"""
        package = item.data(Qt.UserRole)
        if not package:
            return
        
        self.update_action_buttons(package)
        self.terminal.append_output(f"Selected: {package['name']} ({package['version']})")
    
    def update_action_buttons(self, package):
        """Update action button states"""
        is_installed = package['installed']
        
        self.install_btn.setEnabled(not is_installed)
        self.remove_btn.setEnabled(is_installed)
        self.reinstall_btn.setEnabled(is_installed)
    
    def install_package(self):
        """Install selected package"""
        current_item = self.package_list.currentItem()
        if not current_item:
            return
        
        package = current_item.data(Qt.UserRole)
        if not package:
            return
        
        if not self.request_sudo_privileges():
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Installation",
            f"Are you sure you want to install '{package['name']}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if package['repository'] == 'aur':
                command = ["yay", "-S", package['name'], "--noconfirm"]
            else:
                command = ["pacman", "-S", package['name'], "--noconfirm"]
            
            self.run_package_operation(command, "install")
    
    def remove_package(self):
        """Remove selected package"""
        current_item = self.package_list.currentItem()
        if not current_item:
            return
        
        package = current_item.data(Qt.UserRole)
        if not package:
            return
        
        if not self.request_sudo_privileges():
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Removal",
            f"Are you sure you want to remove '{package['name']}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            command = ["pacman", "-R", package['name'], "--noconfirm"]
            self.run_package_operation(command, "remove")
    
    def reinstall_package(self):
        """Reinstall selected package"""
        current_item = self.package_list.currentItem()
        if not current_item:
            return
        
        package = current_item.data(Qt.UserRole)
        if not package:
            return
        
        if not self.request_sudo_privileges():
            return
        
        reply = QMessageBox.question(
            self,
            "Confirm Reinstallation",
            f"Are you sure you want to reinstall '{package['name']}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if package['repository'] == 'aur':
                command = ["yay", "-S", package['name'], "--noconfirm"]
            else:
                command = ["pacman", "-S", package['name'], "--noconfirm"]
            
            self.run_package_operation(command, "reinstall")
    
    def update_system(self):
        """Update the entire system"""
        if not self.request_sudo_privileges():
            return
            
        reply = QMessageBox.question(
            self,
            "Confirm System Update",
            "Are you sure you want to update the entire system?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            command = ["pacman", "-Syu", "--noconfirm"]
            self.run_package_operation(command, "system update")
    
    def clean_cache(self):
        """Clean package cache"""
        if not self.request_sudo_privileges():
            return
            
        reply = QMessageBox.question(
            self,
            "Confirm Cache Cleaning",
            "Are you sure you want to clean the package cache?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            command = ["pacman", "-Sc", "--noconfirm"]
            self.run_package_operation(command, "cache cleaning")
    
    def fix_broken_dependencies(self):
        """Fix broken dependencies"""
        if not self.request_sudo_privileges():
            return
            
        reply = QMessageBox.question(
            self,
            "Fix Broken Dependencies",
            "This will attempt to fix broken dependencies. Continue?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Remove pacman lock file if it exists
            lock_file = "/var/lib/pacman/db.lck"
            if os.path.exists(lock_file):
                try:
                    os.remove(lock_file)
                    self.terminal.append_output("Removed pacman lock file")
                except:
                    pass
            
            command = ["pacman", "-Syy"]
            self.run_package_operation(command, "dependency fix")
    
    def run_package_operation(self, command, operation_type):
        """Run a package operation in a worker thread"""
        if self.current_worker and self.current_worker.isRunning():
            QMessageBox.warning(self, "Operation in Progress", 
                              "Another operation is already running. Please wait.")
            return
        
        self.terminal.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.start_pulse()
        self.progress_label.setText(f"Starting {operation_type}...")
        
        # Disable action buttons
        self.install_btn.setEnabled(False)
        self.remove_btn.setEnabled(False)
        self.reinstall_btn.setEnabled(False)
        self.update_btn.setEnabled(False)
        self.clean_btn.setEnabled(False)
        self.browse_pkg_btn.setEnabled(False)
        
        self.current_worker = PackageWorker(command, operation_type, self.sudo_password)
        self.current_worker.progress.connect(self.on_operation_progress)
        self.current_worker.progress_value.connect(self.on_operation_progress_value)
        self.current_worker.output.connect(self.terminal.append_output)
        self.current_worker.finished.connect(self.on_operation_finished)
        self.current_worker.start()
    
    def on_operation_progress(self, message):
        """Handle operation progress updates"""
        self.progress_label.setText(message)
        self.status_bar.showMessage(message)
    
    def on_operation_progress_value(self, value):
        """Handle operation progress value updates"""
        self.progress_bar.stop_pulse()
        self.progress_bar.setAnimatedValue(value)
    
    def on_operation_finished(self, success, message):
        """Handle operation completion"""
        self.progress_bar.stop_pulse()
        self.progress_bar.setVisible(False)
        self.progress_label.setText("Ready")
        self.status_bar.showMessage(message)
        
        # Re-enable action buttons
        current_item = self.package_list.currentItem()
        if current_item:
            package = current_item.data(Qt.UserRole)
            if package:
                self.update_action_buttons(package)
        
        self.update_btn.setEnabled(True)
        self.clean_btn.setEnabled(True)
        self.browse_pkg_btn.setEnabled(True)
        
        if success:
            QMessageBox.information(self, "Success", message)
            # Refresh package list if needed
            if self.search_type.currentText() == "Installed":
                self.load_installed_packages()
        else:
            QMessageBox.critical(self, "Error", message)
    
    def refresh_packages(self):
        """Refresh package list"""
        current_search = self.search_input.text().strip()
        if current_search:
            self.search_packages()
        else:
            self.load_installed_packages()
    
    def show_about(self):
        """Show about dialog"""
        about_text = f"""
        <h2>{APP_NAME} {APP_VERSION}</h2>
        <p><b>Professional Package Manager</b></p>
        <p>Developer: {APP_DEVELOPER}</p>
        <p>Year: {APP_YEAR}</p>
        <br>
        <p>A comprehensive package manager application that rivals pamac & octopi 
        with multiple integrated functions and beautiful modern UI.</p>
        <br>
        <p><b>Features:</b></p>
        <ul>
        <li>Search official repositories and AUR</li>
        <li>Install, remove, and reinstall packages</li>
        <li>Install local .pkg.tar.zst packages</li>
        <li>System updates and cache management</li>
        <li>Modern dark theme interface</li>
        <li>Advanced progress tracking</li>
        <li>Secure sudo authentication</li>
        <li>Optimized for 800x600 resolution</li>
        </ul>
        """
        
        QMessageBox.about(self, f"About {APP_NAME}", about_text)
    
    def closeEvent(self, event):
        """Handle application close event"""
        if self.current_worker and self.current_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Operation in Progress",
                "An operation is currently running. Do you want to stop it and exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.current_worker.stop()
                self.current_worker.wait(3000)
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_DEVELOPER)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = PKGER()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()

