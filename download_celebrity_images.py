"""
Celebrity Image Downloader
Downloads high-quality images of Bollywood actors and sportspersons
"""

import os
import requests
from pathlib import Path
import time

# List of famous Bollywood actors and Indian sportspersons
CELEBRITIES = {
    # Bollywood Male Actors
    'Shah_Rukh_Khan': 'bollywood',
    'Salman_Khan': 'bollywood',
    'Aamir_Khan': 'bollywood',
    'Amitabh_Bachchan': 'bollywood',
    'Hrithik_Roshan': 'bollywood',
    'Akshay_Kumar': 'bollywood',
    'Ranbir_Kapoor': 'bollywood',
    'Ranveer_Singh': 'bollywood',
    'Ayushmann_Khurrana': 'bollywood',
    'Vicky_Kaushal': 'bollywood',
    'Rajkummar_Rao': 'bollywood',
    'Kartik_Aaryan': 'bollywood',
    'Sidharth_Malhotra': 'bollywood',
    'Varun_Dhawan': 'bollywood',
    'Tiger_Shroff': 'bollywood',
    'Shahid_Kapoor': 'bollywood',
    'Arjun_Kapoor': 'bollywood',
    'Anil_Kapoor': 'bollywood',
    'Saif_Ali_Khan': 'bollywood',
    'Ajay_Devgn': 'bollywood',
    
    # Bollywood Female Actors
    'Deepika_Padukone': 'bollywood',
    'Priyanka_Chopra': 'bollywood',
    'Kareena_Kapoor': 'bollywood',
    'Katrina_Kaif': 'bollywood',
    'Alia_Bhatt': 'bollywood',
    'Anushka_Sharma': 'bollywood',
    'Kangana_Ranaut': 'bollywood',
    'Vidya_Balan': 'bollywood',
    'Shraddha_Kapoor': 'bollywood',
    'Kiara_Advani': 'bollywood',
    'Sara_Ali_Khan': 'bollywood',
    'Janhvi_Kapoor': 'bollywood',
    'Kriti_Sanon': 'bollywood',
    'Disha_Patani': 'bollywood',
    'Taapsee_Pannu': 'bollywood',
    'Bhumi_Pednekar': 'bollywood',
    'Sonakshi_Sinha': 'bollywood',
    'Jacqueline_Fernandez': 'bollywood',
    'Sonam_Kapoor': 'bollywood',
    'Madhuri_Dixit': 'bollywood',
    
    # Indian Cricketers
    'Virat_Kohli': 'sports',
    'MS_Dhoni': 'sports',
    'Rohit_Sharma': 'sports',
    'Sachin_Tendulkar': 'sports',
    'Hardik_Pandya': 'sports',
    'KL_Rahul': 'sports',
    'Rishabh_Pant': 'sports',
    'Jasprit_Bumrah': 'sports',
    'Shikhar_Dhawan': 'sports',
    'Ravindra_Jadeja': 'sports',
    'Yuvraj_Singh': 'sports',
    'Kapil_Dev': 'sports',
    'Suresh_Raina': 'sports',
    'Smriti_Mandhana': 'sports',
    'Harmanpreet_Kaur': 'sports',
    
    # Other Sports
    'PV_Sindhu': 'sports',
    'Saina_Nehwal': 'sports',
    'Mary_Kom': 'sports',
    'Neeraj_Chopra': 'sports',
    'Sania_Mirza': 'sports',
    'Abhinav_Bindra': 'sports',
    'Sunil_Chhetri': 'sports',
    'Pullela_Gopichand': 'sports',
    'Mirabai_Chanu': 'sports',
    'Hima_Das': 'sports',
}

def create_directory_structure():
    """Create organized directory structure for celebrity images"""
    base_dir = Path('celebrity_images')
    base_dir.mkdir(exist_ok=True)
    
    for celebrity, category in CELEBRITIES.items():
        celeb_dir = base_dir / category / celebrity
        celeb_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Created directory structure for {len(CELEBRITIES)} celebrities")
    return base_dir

def download_images_kaggle():
    """
    Instructions to download celebrity images from Kaggle datasets
    """
    print("\n" + "="*70)
    print("MANUAL DOWNLOAD REQUIRED - High Quality Celebrity Images")
    print("="*70)
    print("\nTo get high-quality celebrity images, follow these steps:")
    print("\n1. BOLLYWOOD CELEBRITIES:")
    print("   - Visit: https://www.kaggle.com/datasets/sushilyadav1998/indian-actors-images")
    print("   - Or: https://www.kaggle.com/datasets/havingfun/100-bollywood-celebrity-faces")
    print("   - Download and extract to: celebrity_images/bollywood/")
    
    print("\n2. INDIAN SPORTS PERSONALITIES:")
    print("   - Visit: https://www.kaggle.com/datasets")
    print("   - Search: 'Indian sports personalities' or 'cricket players'")
    print("   - Download and extract to: celebrity_images/sports/")
    
    print("\n3. ALTERNATIVE - Google Images (Use with caution for copyright):")
    print("   - Use: google_images_download library")
    print("   - pip install google_images_download")
    
    print("\n4. RECOMMENDED APPROACH:")
    print("   - Manually collect 20-50 images per celebrity")
    print("   - Ensure high quality, clear face visibility")
    print("   - Various angles and expressions")
    print("   - Place in respective folders:")
    print("     celebrity_images/bollywood/Celebrity_Name/")
    print("     celebrity_images/sports/Celebrity_Name/")
    
    print("\n" + "="*70)

def create_download_script():
    """Create a helper script for downloading images"""
    script_content = '''
# Helper script to download images using bing-image-downloader
# Install: pip install bing-image-downloader

from bing_image_downloader import downloader
import os

celebrities = {
'''
    
    for celebrity, category in CELEBRITIES.items():
        name = celebrity.replace('_', ' ')
        script_content += f"    '{celebrity}': ('{name}', '{category}'),\n"
    
    script_content += '''}

for celeb_id, (celeb_name, category) in celebrities.items():
    print(f"Downloading images for {celeb_name}...")
    try:
        downloader.download(
            celeb_name,
            limit=50,
            output_dir=f'celebrity_images/{category}',
            adult_filter_off=True,
            force_replace=False,
            timeout=15
        )
        # Rename folder
        old_name = f'celebrity_images/{category}/{celeb_name}'
        new_name = f'celebrity_images/{category}/{celeb_id}'
        if os.path.exists(old_name):
            os.rename(old_name, new_name)
    except Exception as e:
        print(f"Error downloading {celeb_name}: {e}")
'''
    
    with open('auto_download_images.py', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("\n✓ Created auto_download_images.py")
    print("  Run: pip install bing-image-downloader")
    print("  Then: python auto_download_images.py")

if __name__ == '__main__':
    print("Celebrity Image Downloader")
    print("="*70)
    
    # Create directory structure
    base_dir = create_directory_structure()
    
    # Provide download instructions
    download_images_kaggle()
    
    # Create auto-download script
    create_download_script()
    
    print("\n✓ Setup complete!")
    print("\nNext steps:")
    print("1. Download images using the methods above")
    print("2. Organize images in the created folder structure")
    print("3. Run: python extract_features.py")
    print("4. Run: python generate_embeddings.py")
