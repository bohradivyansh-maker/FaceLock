"""
Test script for snapshot module.
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Intrusion.snapshot import capture_intruder_snapshot, capture_multiple_snapshots


def test_single_snapshot():
    """Test single snapshot capture."""
    print("=" * 60)
    print("TESTING SINGLE SNAPSHOT")
    print("=" * 60)
    
    print("\n📸 Capturing single frame...")
    filepath = capture_intruder_snapshot(app_name="TestApp.exe")
    
    if filepath:
        print(f"✅ Snapshot saved: {filepath}")
        print(f"   File exists: {Path(filepath).exists()}")
    else:
        print("❌ Snapshot capture failed")


def test_multiple_snapshots():
    """Test multiple snapshot capture."""
    print("\n" + "=" * 60)
    print("TESTING MULTIPLE SNAPSHOTS")
    print("=" * 60)
    
    print("\n📸 Capturing 3 frames...")
    filepaths = capture_multiple_snapshots(app_name="TestApp.exe", count=3)
    
    if filepaths:
        print(f"✅ Captured {len(filepaths)} snapshot(s):")
        for path in filepaths:
            print(f"   - {Path(path).name}")
    else:
        print("❌ No snapshots captured")


def main():
    """Main test runner."""
    print("=" * 60)
    print("SNAPSHOT MODULE TEST")
    print("=" * 60)
    print("\nThis will use your webcam to capture test images.")
    
    response = input("\nContinue? (y/n): ")
    
    if response.lower() != 'y':
        print("Test cancelled.")
        return
    
    test_single_snapshot()
    test_multiple_snapshots()
    
    print("\n" + "=" * 60)
    print("Check the 'intrusions/' folder for saved images.")
    print("=" * 60)


if __name__ == "__main__":
    main()
