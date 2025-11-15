"""Dataset loading and management for image prediction."""
import json
import os
import logging
from typing import List, Dict, Optional
from PIL import Image
import imagehash

logger = logging.getLogger(__name__)

DATASET_HASHES: List[Dict] = []
# Try multiple possible dataset locations
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
DATASET_JSON_BACKEND = os.path.join(BASE_DIR, 'tomato_dataset.json')
DATASET_JSON = os.path.join(DATASET_DIR, 'tomato_dataset.json')

# Use backend/tomato_dataset.json if dataset/tomato_dataset.json doesn't exist
if not os.path.exists(DATASET_JSON) and os.path.exists(DATASET_JSON_BACKEND):
    DATASET_JSON = DATASET_JSON_BACKEND


def compute_hash_from_image_path(path: str) -> Optional[str]:
    """Compute average hash from image file."""
    try:
        if not os.path.exists(path):
            return None
        img = Image.open(path).convert('RGB')
        return str(imagehash.average_hash(img))
    except Exception as e:
        logger.warning(f"Failed to compute hash for {path}: {e}")
        return None


def load_dataset_hashes() -> None:
    """Load dataset hashes from tomato_dataset.json into memory."""
    global DATASET_HASHES
    DATASET_HASHES = []
    
    if not os.path.exists(DATASET_JSON):
        logger.warning(f"Dataset JSON not found at {DATASET_JSON}")
        return
    
    try:
        with open(DATASET_JSON, 'r', encoding='utf-8') as f:
            ds = json.load(f)
        
        if not isinstance(ds, list):
            logger.error(f"Expected dataset to be a list, got {type(ds)}")
            return
        
        # Load more items for better matching (up to 500 for better coverage)
        for idx, item in enumerate(ds[:500]):
            if not isinstance(item, dict):
                continue
            
            label = item.get('label', 'Unknown')
            # Clean label (remove "Tomato___" prefix if present)
            if '___' in label:
                label = label.split('___')[-1].replace('_', ' ')
            
            image_path = item.get('image_path') or item.get('image')
            
            # Try to construct full image path
            hashv = None
            if image_path:
                # If absolute path (like /content/dataset/...), try to find relative
                if os.path.isabs(image_path):
                    # Extract just the filename and try to find it in dataset/images
                    filename = os.path.basename(image_path)
                    # Try common locations
                    possible_paths = [
                        os.path.join(DATASET_DIR, 'images', filename),
                        os.path.join(DATASET_DIR, filename),
                        os.path.join(BASE_DIR, 'dataset', 'images', filename),
                    ]
                    for possible_path in possible_paths:
                        if os.path.exists(possible_path):
                            hashv = compute_hash_from_image_path(possible_path)
                            break
                else:
                    # Relative path
                    full_path = os.path.join(DATASET_DIR, image_path)
                    if os.path.exists(full_path):
                        hashv = compute_hash_from_image_path(full_path)
            
            # Even if no hash (image not found), store the label for fallback matching
            DATASET_HASHES.append({
                'id': item.get('id', str(idx)),
                'label': label,
                'hash': hashv,
                'meta': item
            })
        
        logger.info(f"Loaded {len(DATASET_HASHES)} dataset items with hashes")
    except Exception as e:
        logger.error(f"Failed to load dataset: {e}")


def get_best_match(uploaded_hash: str) -> Optional[Dict]:
    """Find best matching dataset item by hash distance.
    Returns dict with 'item' and 'distance' keys, or None if no good match."""
    if not DATASET_HASHES:
        return None
    
    best = None
    best_dist = 999
    
    # First, try to find matches with hashes
    for item in DATASET_HASHES:
        if not item['hash']:
            continue
        
        try:
            # Compute hamming distance
            h1 = imagehash.hex_to_hash(uploaded_hash)
            h2 = imagehash.hex_to_hash(item['hash'])
            dist = h1 - h2  # Returns hamming distance
            
            if dist < best_dist:
                best_dist = dist
                best = item
        except Exception as e:
            logger.debug(f"Hash comparison error: {e}")
            continue
    
    # If no good match found (distance > 30), return None
    # Otherwise return dict with item and distance
    if best_dist > 30 or best is None:
        return None
    
    return {'item': best, 'distance': best_dist}


def get_dataset_size() -> int:
    """Get number of loaded dataset items."""
    return len(DATASET_HASHES)
