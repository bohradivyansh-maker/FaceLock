# 🔒 FACELOCK - Biometric Application Security System

A Python-based face authentication system that protects your Windows applications with facial recognition. Lock any application behind face authentication and receive Telegram alerts when unauthorized access attempts occur.

## 🌟 Features

- **Face Registration**: Capture and encrypt your facial biometric data
- **Live Face Authentication**: Real-time face recognition before app launch
- **Intrusion Detection**: Automatic snapshots and alerts on failed attempts
- **Telegram Notifications**: Instant alerts with intruder photos
- **Application Manager**: PyQt5 GUI to manage locked applications
- **Secure Launchers**: Generate batch file shortcuts for easy access
- **End-to-End Encryption**: All biometric data encrypted with Fernet

## 📋 Requirements

- Python 3.10.x (recommended: 3.10.11)
- Windows OS
- Webcam
- Telegram Bot (for alerts)

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/facelock.git
cd facelock
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

**Important**: Install dlib first with pre-compiled wheel:
```bash
# Download the wheel file
curl -L -o dlib-19.22.99-cp310-cp310-win_amd64.whl https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp310-cp310-win_amd64.whl

# Install dlib
pip install dlib-19.22.99-cp310-cp310-win_amd64.whl

# Install remaining dependencies
pip install -r requirements.txt
```

### 4. Configure Telegram Bot

**Step 4.1: Create Your Bot**
1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow prompts to name your bot (e.g., "MyFacelockBot")
4. Copy the **Bot Token** (looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

**Step 4.2: Get Your Chat ID**
1. Search for [@userinfobot](https://t.me/userinfobot) on Telegram
2. Send any message to the bot
3. Copy your **Chat ID** (looks like: `123456789`)

**Step 4.3: Configure Environment**
```bash
copy .env.example .env
```

Edit `.env` file and replace with your values:
```
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
CHAT_ID=123456789
```

**Step 4.4: Test Telegram Connection**
Send a test message to your bot first, then verify:
```bash
venv\Scripts\python.exe -c "from Alerts.telegram_alert import send_intruder_alert; from datetime import datetime; send_intruder_alert('Test', 'test', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))"
```

You should receive an alert in your Telegram!

### 5. Register Your Face
```bash
venv\Scripts\python.exe Biometrics\face_registration.py
```
Follow the on-screen instructions to capture 5 face samples.

## 💻 Usage

### Method 1: Using the GUI

1. Launch the application manager:
   ```bash
   venv\Scripts\python.exe Core\app_lock_gui.py
   ```

2. Click "Add Application" and select the .exe file you want to protect

3. Generate secure launchers:
   ```bash
   venv\Scripts\python.exe Launcher\launcher_generator.py
   ```

4. Double-click the generated `.bat` files in the `launchers/` folder to launch apps with face authentication

### Method 2: Command Line

Add an application:
```bash
venv\Scripts\python.exe -c "from Core.app_manager import AppManager; AppManager().add_app('C:\\path\\to\\app.exe')"
```

Launch with authentication:
```bash
venv\Scripts\python.exe Launcher\secure_launcher.py "C:\path\to\app.exe"
```

## 📁 Project Structure

```
Facelock/
├── Biometrics/
│   ├── face_registration.py    # Face enrollment module
│   └── face_authentication.py  # Authentication engine
├── Alerts/
│   └── telegram_alert.py       # Telegram notification system
├── Intrusion/
│   └── snapshot.py             # Webcam snapshot capture
├── Core/
│   ├── app_manager.py          # Application database manager
│   └── app_lock_gui.py         # PyQt5 GUI interface
├── Launcher/
│   ├── secure_launcher.py      # Authentication launcher
│   └── launcher_generator.py   # Batch file generator
├── .env                        # Credentials (DO NOT COMMIT)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔧 Configuration

Edit these settings in the respective files:

**Authentication Threshold** (`face_authentication.py`):
```python
self.distance_threshold = 0.45  # Lower = stricter (0.0-1.0)
```

**Max Failed Attempts** (`face_authentication.py`):
```python
max_attempts = 3  # Number of tries before blocking
```

## 🛡️ Security Features

- ✅ Biometric data encrypted with Fernet symmetric encryption
- ✅ Face embeddings stored as 128-dimensional vectors
- ✅ Application list encrypted in secure storage
- ✅ Automatic intruder photo capture on failed attempts
- ✅ Telegram alerts with timestamp and photo evidence
- ✅ Access logging with timestamps

## ⚠️ Important Notes

1. **Never commit `.env` file** - Contains sensitive credentials
2. **Backup `face_data/`** - Losing this means re-registration
3. **Python 3.10 required** - Newer versions have numpy compatibility issues
4. **Webcam required** - Both for registration and authentication
5. **Keep encryption key safe** - Stored in `face_data/encryption.key`

## 🐛 Troubleshooting

**"No registered owner face found"**
- Run `face_registration.py` first to register your face
- Ensure `face_data/owner_face.enc` exists

**"Unsupported image type" error**
- Downgrade numpy: `pip install numpy==1.24.3 --force-reinstall`

**dlib installation fails**
- Use pre-compiled wheel (see installation step 3)
- Ensure Python 3.10.x is installed

**Face not detected**
- Ensure good lighting conditions
- Face the camera directly
- Remove glasses/masks if needed

**Telegram alerts not working**
- Verify BOT_TOKEN and CHAT_ID in `.env`
- Send a message to your bot first (must initiate conversation)
- Test with the command in Step 4.4

## 📝 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## ⚠️ Disclaimer

This software is for personal security enhancement. Use responsibly and in compliance with local laws. The developers are not responsible for misuse or security breaches.

---

**Made with 🔒 for your privacy and security**
