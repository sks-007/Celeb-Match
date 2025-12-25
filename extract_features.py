"""
Feature Extraction Pipeline
Extracts facial features from celebrity images using MTCNN and VGGFace
"""

import os
import pickle
import cv2
import numpy as np
from PIL import Image
from tqdm import tqdm
from mtcnn import MTCNN
from keras_vggface.vggface import VGGFace
from keras_vggface.utils import preprocess_input

# Initialize face detector and feature extractor
print("Initializing models...")
detector = MTCNN()
model = VGGFace(model='resnet50', include_top=False, input_shape=(224, 224, 3), pooling='avg')

def scan_celebrity_images(base_dir='celebrity_images'):
    """Scan all celebrity image directories"""
    filenames = []
    
    if not os.path.exists(base_dir):
        print(f"❌ Directory {base_dir} not found!")
        print("Creating fallback directory structure...")
        # Fallback to old structure
        old_dirs = [
            'Bollywood_celeb_face_localized/bollywood_celeb_faces_0',
            'Bollywood_celeb_face_localized/bollywood_celeb_faces_1',
            'Bollywood_celeb_face_localized/bollywood_celeb_faces2'
        ]
        
        for celeb_dir in old_dirs:
            if os.path.exists(celeb_dir):
                actors = os.listdir(celeb_dir)
                for actor in actors:
                    actor_path = os.path.join(celeb_dir, actor)
                    if os.path.isdir(actor_path):
                        for file in os.listdir(actor_path):
                            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                                filenames.append(os.path.join(actor_path, file))
    else:
        # New structure: celebrity_images/category/celebrity_name/
        for category in os.listdir(base_dir):
            category_path = os.path.join(base_dir, category)
            if os.path.isdir(category_path):
                for celebrity in os.listdir(category_path):
                    celeb_path = os.path.join(category_path, celebrity)
                    if os.path.isdir(celeb_path):
                        for file in os.listdir(celeb_path):
                            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                                filenames.append(os.path.join(celeb_path, file))
    
    print(f"✓ Found {len(filenames)} celebrity images")
    return filenames

def extract_face_features(img_path, model, detector):
    """Extract features from a face in an image using MTCNN and VGGFace"""
    try:
        # Read image
        img = cv2.imread(img_path)
        if img is None:
            return None
        
        # Convert BGR to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        results = detector.detect_faces(img_rgb)
        
        if len(results) == 0:
            return None
        
        # Get the face with highest confidence
        best_face = max(results, key=lambda x: x['confidence'])
        x, y, width, height = best_face['box']
        
        # Add some padding
        padding = 20
        x = max(0, x - padding)
        y = max(0, y - padding)
        width = width + 2 * padding
        height = height + 2 * padding
        
        # Extract face
        face = img_rgb[y:y + height, x:x + width]
        
        # Resize to 224x224 for VGGFace
        face_image = Image.fromarray(face)
        face_image = face_image.resize((224, 224))
        
        # Convert to array and preprocess
        face_array = np.asarray(face_image, dtype='float32')
        face_array = np.expand_dims(face_array, axis=0)
        preprocessed = preprocess_input(face_array)
        
        # Extract features
        features = model.predict(preprocessed, verbose=0).flatten()
        return features
        
    except Exception as e:
        print(f"Error processing {img_path}: {e}")
        return None

def main():
    """Main execution function"""
    print("="*70)
    print("Celebrity Face Feature Extraction")
    print("="*70)
    
    # Scan for images
    filenames = scan_celebrity_images()
    
    if len(filenames) == 0:
        print("❌ No images found! Please download celebrity images first.")
        print("Run: python download_celebrity_images.py")
        return
    
    # Save filenames
    pickle.dump(filenames, open('filenames.pkl', 'wb'))
    print("✓ Saved filenames to filenames.pkl")
    
    # Extract features
    print(f"\nExtracting features from {len(filenames)} images...")
    features = []
    valid_filenames = []
    failed_count = 0
    
    for img_path in tqdm(filenames):
        feat = extract_face_features(img_path, model, detector)
        if feat is not None:
            features.append(feat)
            valid_filenames.append(img_path)
        else:
            failed_count += 1
    
    # Save features and valid filenames
    pickle.dump(features, open('embedding.pkl', 'wb'))
    pickle.dump(valid_filenames, open('filenames.pkl', 'wb'))
    
    print(f"\n{'='*70}")
    print(f"✓ Successfully extracted features from {len(features)} images")
    print(f"❌ Failed to process {failed_count} images")
    print(f"✓ Saved embeddings to embedding.pkl")
    print(f"{'='*70}")

if __name__ == '__main__':
    main()
