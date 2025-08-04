# PKGER - Professional Package Manager

A modern, comprehensive package manager for Arch Linux with beautiful UI and local package support

## 🚀 Features

### Core Package Management
- **🔍 Advanced Search**: Search through official repositories, AUR, and installed packages
- **📦 Package Installation**: Install packages from official repos and AUR with real-time progress tracking
- **🗂️ Local Package Support**: Install local `.pkg.tar.zst` and `.pkg.tar.xz` files with dedicated Browse PKG button
- **🗑️ Safe Removal**: Remove packages with confirmation dialogs
- **🔄 System Updates**: Full system update functionality with detailed progress
- **🧹 Cache Management**: Clean package cache to free disk space
- **🔧 Reinstall Packages**: Reinstall packages when needed

### Modern User Interface
- **🎨 Dark Theme**: Professional dark theme with modern styling
- **💜 Color-coded Actions**: Distinctive colors for different operations 
- **⚡ Animated Progress**: Smooth progress bars with pulse effects
- **🎯 Intuitive Navigation**: Easy-to-use interface with clear visual hierarchy
- **⌨️ Keyboard Shortcuts**: Quick access to common functions
- **🔒 Secure Authentication**: Graphical sudo password prompt

### Advanced Features
- **📟 Real-time Output**: Live terminal output with timestamps
- **🏪 Multi-Repository Support**: Official Arch repositories and AUR
- **🎛️ Search Filtering**: Filter by installation status and repository
- **🛡️ Error Handling**: Robust error handling and user feedback
- **🔐 Session Authentication**: Secure password management for operations

## 📋 Requirements

### System Requirements
- **OS**: Arch Linux or Arch-based distributions
- **Python**: 3.7 or higher
- **Display**: Minimum 800x600 resolution

### Dependencies
```bash
# Required
pip install PyQt5
OR
sudo pacman -S python-pyqt5

# Optional (for AUR support)
yay -S yay
```

## 📥 Installation

### From AUR (Recommended)
```bash
yay -S pkger-v
```

### Manual Installation
```bash
# Download and install
git clone https://github.com/almezali/pkger.git
cd pkger
chmod +x pkger.py
sudo cp pkger.py /usr/local/bin/pkger

# Run
pkger
```

### Direct Run
```bash
python3 pkger.py
```

## 🎯 Usage

### Starting PKGER
```bash
# If installed via AUR or manually
pkger

# Or run directly
python3 pkger.py
```

### Basic Operations

#### 🔍 Searching Packages
1. Enter package name in the search field
2. Select search type (Official, AUR, Installed)
3. Click "Search" or press Enter
4. Browse results in the package list

#### 📦 Installing Packages
1. Search for the desired package
2. Select it from the list
3. Click "Install" button
4. Enter password when prompted
5. Monitor progress with animated progress bar

#### 🗂️ Installing Local Packages 
1. Click the **purple "Browse PKG"** button in the header
2. Navigate to your local package file
3. Select a `.pkg.tar.zst` or `.pkg.tar.xz` file
4. Confirm installation
5. Enter password when prompted
6. Monitor installation progress

#### 🗑️ Removing Packages
1. Search for installed packages
2. Select the package to remove
3. Click "Remove" button
4. Confirm removal
5. Monitor progress in terminal output

#### 🔄 System Maintenance
- **Update System**: Click green "Update" button
- **Clean Cache**: Click amber "Clean" button
- **Install Local Package**: Click purple "Browse PKG" button

### ⌨️ Keyboard Shortcuts
- **F5**: Refresh package list
- **Ctrl+Q**: Exit application
- **Ctrl+O**: Browse local package
- **Enter**: Search (when in search field)

## 🖼️ Screenshots

### Main Interface
*A clean, modern interface with intuitive package management*

![Screenshot](https://github.com/almezali/pkger/blob/main/01-Screenshot.png)

## 🎨 Color Scheme

PKGER uses a modern dark theme with distinctive color coding:

- **🔵 Blue**: Primary actions (Install, Search)
- **🟢 Green**: System updates and installed packages
- **🟡 Amber**: AUR packages and cache cleaning
- **🔴 Red**: Package removal
- **🟣 Purple**: Local package operations (NEW)
- **⚫ Dark**: Background and surfaces

## ⚙️ Configuration

### Supported File Formats
- `.pkg.tar.zst` (recommended, modern format)
- `.pkg.tar.xz` (legacy format, still supported)

### Customization
The application can be customized by modifying the color scheme and UI elements in the source code.

## 🔧 Troubleshooting

### Common Issues

#### PyQt5 not found
```bash
pip install PyQt5
```

#### pacman not found
Ensure you're running on an Arch-based system with pacman installed.

#### Local package installation fails
- Verify the package file is valid
- Check file permissions
- Ensure sufficient disk space
- Verify sudo privileges

#### Authentication issues
- Check sudo configuration
- Ensure user is in wheel group
- Try running with: `sudo pkger`


## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or create issues for bugs and feature requests.

## 📄 License

This project is open source. Feel free to use, modify, and distribute according to your needs.

## 👨‍💻 Developer

**almezali** - 2025

## 🆘 Support

For support, issues, or feature requests:
- Create an issue in the GitHub repository
- Contact the developer
- Check the AUR package comments

---

  Made with ❤️ for the Arch Linux community

