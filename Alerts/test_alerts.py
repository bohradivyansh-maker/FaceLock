"""
Test script for alert notification system.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from Alerts.telegram_alert import send_intruder_alert
from datetime import datetime
import os
from dotenv import load_dotenv


def test_telegram():
    """Test Telegram notification."""
    print("\n" + "=" * 60)
    print("TESTING TELEGRAM NOTIFICATIONS")
    print("=" * 60)
    
    load_dotenv()
    bot_token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    
    if not bot_token or not chat_id:
        print("\n⚠ Telegram not configured")
        print("Please set BOT_TOKEN and CHAT_ID in .env")
        return
    
    # Find an intrusion image if available
    intrusion_dir = Path("intrusions")
    image_path = None
    
    if intrusion_dir.exists():
        images = list(intrusion_dir.glob("*.jpg"))
        if images:
            image_path = str(images[0])
            print(f"\nUsing sample image: {image_path}")
    
    # Send test alert
    success = send_intruder_alert(
        app_name="TestApp.exe",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        image_path=image_path
    )
    
    if success:
        print("\n✅ Telegram test PASSED")
    else:
        print("\n❌ Telegram test FAILED")


def test_email():
    """Test Email notification - Not implemented."""
    print("\n" + "=" * 60)
    print("TESTING EMAIL NOTIFICATIONS")
    print("=" * 60)
    print("\n⚠ Email notifications not yet implemented")
    print("Only Telegram alerts are currently available")


def test_full_alert():
    """Test complete alert system."""
    print("\n" + "=" * 60)
    print("TESTING COMPLETE ALERT SYSTEM")
    print("=" * 60)
    
    load_dotenv()
    bot_token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    
    print("\nConfiguration:")
    print(f"  Telegram: {'✓ Configured' if (bot_token and chat_id) else '✗ Not configured'}")
    print(f"  Email:    ✗ Not implemented")
    
    if not (bot_token and chat_id):
        print("\n⚠ Telegram not configured")
        print("Please set BOT_TOKEN and CHAT_ID in .env file")
        return
    
    # Find an intrusion image if available
    intrusion_dir = Path("intrusions")
    image_path = None
    
    if intrusion_dir.exists():
        images = list(intrusion_dir.glob("*.jpg"))
        if images:
            image_path = str(images[0])
            print(f"\nUsing sample image: {Path(image_path).name}")
    
    # Send test alert
    success = send_intruder_alert(
        app_name="TestApp.exe",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        image_path=image_path
    )
    
    print("\nResults:")
    print(f"  Telegram: {'✅ PASSED' if success else '❌ FAILED'}")
    print(f"  Email:    ⏭️  SKIPPED (not implemented)")


def main():
    """Main test runner."""
    print("=" * 60)
    print("ALERT NOTIFICATION TEST SUITE")
    print("=" * 60)
    
    print("\nAvailable Tests:")
    print("  1. Test Telegram only")
    print("  2. Test Email only")
    print("  3. Test complete system (recommended)")
    print("  4. Exit")
    
    choice = input("\nSelect test (1-4): ").strip()
    
    if choice == "1":
        test_telegram()
    elif choice == "2":
        test_email()
    elif choice == "3":
        test_full_alert()
    elif choice == "4":
        print("Exiting...")
        return
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
