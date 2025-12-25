"""
Project Verification and Testing Script
Verifies the project setup and tests the model
"""

import os
import pickle
import sys

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def check_file(filepath, description):
    """Check if a file exists"""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "❌"
    print(f"{status} {description}: {filepath}")
    return exists

def check_directory(dirpath, description):
    """Check if a directory exists and count contents"""
    if os.path.exists(dirpath):
        count = len(os.listdir(dirpath))
        print(f"✓ {description}: {dirpath} ({count} items)")
        return True
    else:
        print(f"❌ {description}: {dirpath} (not found)")
        return False

def main():
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║   🎬 Celebrity Look-Alike Finder Verification 🎬     ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    all_ok = True
    
    # Check Python files
    print_header("Checking Core Files")
    all_ok &= check_file('celebrity_finder.py', 'Main application')
    all_ok &= check_file('extract_features.py', 'Feature extractor')
    all_ok &= check_file('download_celebrity_images.py', 'Image downloader')
    all_ok &= check_file('requirements.txt', 'Dependencies')
    all_ok &= check_file('README.md', 'Documentation')
    
    # Check data files
    print_header("Checking Data Files")
    embedding_ok = check_file('embedding.pkl', 'Celebrity embeddings')
    filenames_ok = check_file('filenames.pkl', 'Celebrity filenames')
    
    # Check directories
    print_header("Checking Directories")
    images_ok = False
    
    if check_directory('celebrity_images', 'Celebrity images (new structure)'):
        images_ok = True
    elif check_directory('Bollywood_celeb_face_localized', 'Celebrity images (old structure)'):
        images_ok = True
    
    check_directory('uploads', 'Upload directory')
    
    # Verify embeddings
    if embedding_ok and filenames_ok:
        print_header("Verifying Embeddings")
        try:
            features = pickle.load(open('embedding.pkl', 'rb'))
            filenames = pickle.load(open('filenames.pkl', 'rb'))
            
            print(f"✓ Loaded {len(features)} feature vectors")
            print(f"✓ Loaded {len(filenames)} filenames")
            
            if len(features) == len(filenames):
                print("✓ Feature count matches filename count")
            else:
                print("⚠️  Warning: Feature count doesn't match filename count!")
                all_ok = False
            
            # Check feature dimensions
            if len(features) > 0:
                feature_dim = len(features[0])
                print(f"✓ Feature dimension: {feature_dim}")
                if feature_dim != 2048:
                    print("⚠️  Warning: Expected 2048-dimensional features!")
            
            # Sample celebrities
            print("\nSample celebrities in database:")
            unique_celebs = set()
            for fname in filenames[:50]:  # Check first 50
                parts = fname.replace('\\', '/').split('/')
                for part in reversed(parts):
                    if part and not part.lower().endswith(('.jpg', '.jpeg', '.png')):
                        unique_celebs.add(part.replace('_', ' '))
                        break
            
            for i, celeb in enumerate(sorted(list(unique_celebs))[:10], 1):
                print(f"  {i}. {celeb}")
            
            if len(unique_celebs) > 10:
                print(f"  ... and {len(unique_celebs) - 10} more")
                
        except Exception as e:
            print(f"❌ Error loading embeddings: {e}")
            all_ok = False
    
    # Check dependencies
    print_header("Checking Dependencies")
    required_packages = [
        'streamlit', 'cv2', 'numpy', 'PIL', 
        'mtcnn', 'keras_vggface', 'sklearn'
    ]
    
    for package in required_packages:
        try:
            if package == 'cv2':
                __import__('cv2')
            elif package == 'PIL':
                __import__('PIL')
            else:
                __import__(package)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            all_ok = False
    
    # Final summary
    print_header("Summary")
    
    if all_ok and embedding_ok and filenames_ok and images_ok:
        print("\n✅ All checks passed! Your project is ready to use.")
        print("\nTo run the application:")
        print("   streamlit run celebrity_finder.py")
    else:
        print("\n⚠️  Some issues detected. Please review the checks above.")
        
        if not images_ok:
            print("\n📥 Download celebrity images:")
            print("   python download_celebrity_images.py")
        
        if not embedding_ok or not filenames_ok:
            print("\n🔧 Generate embeddings:")
            print("   python extract_features.py")
        
        if not all_ok:
            print("\n📦 Install dependencies:")
            print("   pip install -r requirements.txt")
    
    print("\n" + "="*70)

if __name__ == '__main__':
    main()
