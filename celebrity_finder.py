""" 
Celebrity Look-Alike Finder
Find which celebrity you look like using facial recognition
"""

import os
import pickle
import cv2
import numpy as np
import streamlit as st
from PIL import Image
from mtcnn import MTCNN
from keras_vggface.vggface import VGGFace
from keras_vggface.utils import preprocess_input
from sklearn.metrics.pairwise import cosine_similarity

# Set Streamlit page config
st.set_page_config(
    page_title="Celebrity Look-Alike Finder",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="auto"
)

# Initialize models with caching
@st.cache_resource
def load_models():
    """Load face detector and feature extractor models"""
    try:
        detector = MTCNN()
        model = VGGFace(model='resnet50', include_top=False, 
                        input_shape=(224, 224, 3), pooling='avg')
        return detector, model
    except Exception as e:
        st.error(f"❌ Error loading models: {e}")
        st.info("This application requires TensorFlow and Keras. Please check the logs.")
        st.stop()

@st.cache_data
def load_embeddings():
    """Load pre-computed celebrity embeddings"""
    try:
        if not os.path.exists('embedding.pkl') or not os.path.exists('filenames.pkl'):
            st.error("❌ Embedding files not found!")
            st.info("Please ensure embedding.pkl and filenames.pkl exist in the application directory.")
            st.stop()
            
        with open('embedding.pkl', 'rb') as f:
            feature_list = pickle.load(f)
        with open('filenames.pkl', 'rb') as f:
            filenames = pickle.load(f)
            
        return feature_list, filenames
    except Exception as e:
        st.error(f"❌ Error loading embeddings: {e}")
        st.stop()

# Load models and embeddings
try:
    detector, model = load_models()
    feature_list, filenames = load_embeddings()
except Exception as e:
    st.error(f"Failed to load application: {e}")
    st.stop()

def save_uploaded_image(uploaded_image):
    """Save uploaded image to uploads directory"""
    try:
        os.makedirs('uploads', exist_ok=True)
        filepath = os.path.join('uploads', uploaded_image.name)
        with open(filepath, 'wb') as f:
            f.write(uploaded_image.getbuffer())
        return filepath
    except Exception as e:
        st.error(f"Error saving image: {e}")
        return None

def extract_celebrity_name(filepath):
    """Extract celebrity name from filepath"""
    try:
        # Handle both forward and backward slashes
        parts = filepath.replace('\\', '/').split('/')
        # Get the celebrity folder name (usually second-to-last part)
        for part in reversed(parts):
            if part and not part.lower().endswith(('.jpg', '.jpeg', '.png')):
                # Convert underscore to space
                return part.replace('_', ' ')
        return "Unknown Celebrity"
    except Exception:
        return "Unknown Celebrity"

def extract_features(img_path, model, detector):
    """Extract facial features from an image using MTCNN and VGGFace"""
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
        
        # Get face with highest confidence
        best_face = max(results, key=lambda x: x['confidence'])
        x, y, width, height = best_face['box']
        
        # Add padding for better face extraction
        padding = 20
        x = max(0, x - padding)
        y = max(0, y - padding)
        width = min(img_rgb.shape[1] - x, width + 2 * padding)
        height = min(img_rgb.shape[0] - y, height + 2 * padding)
        
        # Extract face
        face = img_rgb[y:y + height, x:x + width]
        
        if face.size == 0:
            return None
        
        # Resize and preprocess
        face_image = Image.fromarray(face)
        face_image = face_image.resize((224, 224))
        face_array = np.asarray(face_image, dtype='float32')
        face_array = np.expand_dims(face_array, axis=0)
        preprocessed = preprocess_input(face_array)
        
        # Extract features
        result = model.predict(preprocessed, verbose=0).flatten()
        return result
        
    except Exception as e:
        st.error(f"Error extracting features: {e}")
        return None

def find_celebrity_match(feature_list, features, top_n=5):
    """Find the most similar celebrity based on facial features"""
    try:
        similarities = []
        for i in range(len(feature_list)):
            sim = cosine_similarity(features.reshape(1, -1), 
                                  feature_list[i].reshape(1, -1))[0][0]
            similarities.append(sim)
        
        # Get top N matches
        top_indices = sorted(enumerate(similarities), 
                            reverse=True, key=lambda x: x[1])[:top_n]
        return top_indices
    except Exception as e:
        st.error(f"Error finding matches: {e}")
        return []

# Streamlit UI
st.title('🎬 Which Celebrity Are You? 🌟')
st.markdown("""
Upload your photo and find out which Bollywood actor or sports personality you resemble the most!
""")

# File uploader
uploaded_image = st.file_uploader('📸 Choose a clear photo with your face', 
                                  type=['jpg', 'jpeg', 'png'])

if uploaded_image is not None:
    # Save the image
    img_path = save_uploaded_image(uploaded_image)
    
    if img_path:
        # Load and display the uploaded image
        display_image = Image.open(uploaded_image)
        
        with st.spinner('🔍 Analyzing your face...'):
            # Extract features
            features = extract_features(img_path, model, detector)
            
            if features is None:
                st.error('❌ No face detected! Please upload a clear photo with a visible face.')
            else:
                # Find matches
                top_matches = find_celebrity_match(feature_list, features, top_n=5)
                
                if not top_matches:
                    st.error('❌ Error finding matches. Please try again.')
                else:
                    # Display results
                    st.success('✅ Analysis complete!')
                    
                    # Best match
                    best_index, best_score = top_matches[0]
                    celebrity_name = extract_celebrity_name(filenames[best_index])
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.header('Your Photo')
                        st.image(display_image, use_container_width=True)
                    
                    with col2:
                        st.header(f'You look like {celebrity_name}! 🌟')
                        st.metric("Match Confidence", f"{best_score*100:.1f}%")
                        try:
                            celeb_image = Image.open(filenames[best_index])
                            st.image(celeb_image, use_container_width=True)
                        except Exception:
                            st.info("Celebrity image not available")
                    
                    # Show other matches
                    if len(top_matches) > 1:
                        st.markdown("---")
                        st.subheader("Other Similar Celebrities:")
                        
                        cols = st.columns(4)
                        for i, (idx, score) in enumerate(top_matches[1:], 1):
                            if i <= 4:
                                celeb_name = extract_celebrity_name(filenames[idx])
                                with cols[i-1]:
                                    try:
                                        celeb_img = Image.open(filenames[idx])
                                        st.image(celeb_img, caption=f"{celeb_name}\n{score*100:.1f}%")
                                    except Exception:
                                        st.text(f"{celeb_name}\n{score*100:.1f}%")
else:
    st.info('👆 Upload a photo to get started!')
    st.divider()
    
    with st.expander("ℹ️ How it works"):
        st.markdown("""
        1. **Upload a photo** - Take a clear selfie or upload an existing photo
        2. **Face Detection** - We detect your face using advanced AI
        3. **Feature Extraction** - Your facial features are analyzed
        4. **Matching** - Your features are compared with celebrity database
        5. **Results** - See which celebrities you look like most!
        
        **Tips for best results:**
        - Use a clear, well-lit photo
        - Face the camera directly
        - Avoid sunglasses or face coverings
        - High resolution photos work best
        """)

