#!/usr/bin/env python3
"""
CropGenius Backend Installation & Verification Script
Run this to verify all dependencies are installed correctly
"""
import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and report results."""
    print(f"\n{'='*60}")
    print(f"🔍 {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ SUCCESS")
            if result.stdout:
                print(result.stdout[:200])  # Limit output
            return True
        else:
            print(f"❌ FAILED")
            print(result.stderr[:300])
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("🌾 CropGenius Backend Verification")
    print("="*60)
    
    checks = [
        ("python --version", "Python version"),
        ("pip --version", "pip version"),
        ("python -c \"import fastapi; print('FastAPI OK')\"", "FastAPI installed"),
        ("python -c \"import uvicorn; print('Uvicorn OK')\"", "Uvicorn installed"),
        ("python -c \"import PIL; print('Pillow OK')\"", "Pillow (PIL) installed"),
        ("python -c \"import imagehash; print('imagehash OK')\"", "imagehash installed"),
        ("python -c \"import motor; print('Motor OK')\"", "Motor (async MongoDB) installed"),
        ("python -c \"import pydantic; print('Pydantic OK')\"", "Pydantic installed"),
        ("python -c \"import numpy; print('NumPy OK')\"", "NumPy installed"),
    ]
    
    results = []
    for cmd, desc in checks:
        results.append((desc, run_command(cmd, desc)))
    
    # Check dataset
    print(f"\n{'='*60}")
    print("📊 Dataset Verification")
    print(f"{'='*60}")
    dataset_path = os.path.join(os.path.dirname(__file__), '..', 'dataset', 'tomato_dataset.json')
    if os.path.exists(dataset_path):
        print(f"✅ Dataset found at: {dataset_path}")
        results.append(("Dataset file", True))
    else:
        print(f"⚠️  Dataset NOT found at: {dataset_path}")
        print(f"   Please copy tomato_dataset.json to dataset/ directory")
        results.append(("Dataset file", False))
    
    # Summary
    print(f"\n{'='*60}")
    print("📋 SUMMARY")
    print(f"{'='*60}")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\n{passed}/{total} checks passed")
    
    if passed == total:
        print("\n✅ All systems ready! You can start the backend with:")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return 0
    else:
        print("\n⚠️  Some checks failed. Missing packages?")
        print("   Run: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
