#!/usr/bin/env python3
"""
Dataset setup and verification script.
Place tomato_dataset.json in backend/dataset/ directory.
"""
import os
import json
import sys

def setup_dataset():
    """Verify and setup dataset directory."""
    # Get the path relative to this script
    backend_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dataset_dir = os.path.join(backend_path, '..', 'dataset')
    dataset_dir = os.path.normpath(dataset_dir)
    
    # Create directory if it doesn't exist
    os.makedirs(dataset_dir, exist_ok=True)
    
    dataset_json_path = os.path.join(dataset_dir, 'tomato_dataset.json')
    
    print(f"Dataset directory: {dataset_dir}")
    print(f"Expected dataset file: {dataset_json_path}")
    
    if os.path.exists(dataset_json_path):
        try:
            with open(dataset_json_path, 'r') as f:
                data = json.load(f)
            print(f"✓ Dataset file found with {len(data)} entries")
            return True
        except json.JSONDecodeError as e:
            print(f"✗ Dataset file is invalid JSON: {e}")
            return False
        except Exception as e:
            print(f"✗ Error reading dataset: {e}")
            return False
    else:
        print(f"⚠ Dataset file not found. Expected at: {dataset_json_path}")
        print(f"Please copy tomato_dataset.json to {dataset_dir}/")
        return False

if __name__ == "__main__":
    success = setup_dataset()
    sys.exit(0 if success else 1)
