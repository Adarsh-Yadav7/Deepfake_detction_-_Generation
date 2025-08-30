import cv2
import numpy as np
import matplotlib.pyplot as plt
import os

def detect_deepfake_improved(image_path):
    """
    Improved deepfake detection with better analysis
    """
    
    # Image load karo
    original = cv2.imread(image_path)
    if original is None:
        print("Image load nahi ho payi!")
        return None, 0
    
    # Resize if too large
    height, width = original.shape[:2]
    if max(height, width) > 800:
        scale = 800 / max(height, width)
        new_w, new_h = int(width * scale), int(height * scale)
        original = cv2.resize(original, (new_w, new_h))
    
    # Convert to RGB
    original_rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
    
    # Temporary save karo aur phir wapas load karo
    temp_path = "temp_detect.jpg"
    cv2.imwrite(temp_path, original, [cv2.IMWRITE_JPEG_QUALITY, 90])
    compressed = cv2.imread(temp_path)
    
    if compressed is None:
        print("Compression failed!")
        return None, 0
        
    compressed_rgb = cv2.cvtColor(compressed, cv2.COLOR_BGR2RGB)
    
    # Error Level Analysis (ELA)
    ela_image = np.abs(original_rgb.astype(np.float32) - compressed_rgb.astype(np.float32))
    ela_image = ela_image.max(axis=2)
    ela_image = (ela_image / ela_image.max() * 255).astype(np.uint8) if ela_image.max() > 0 else ela_image
    
    # Analyze karo - BETTER THRESHOLDS
    mean_error = np.mean(ela_image)
    max_error = np.max(ela_image)
    error_std = np.std(ela_image)
    
    print(f"Mean Error: {mean_error:.2f}")
    print(f"Max Error: {max_error:.2f}")
    print(f"Error Standard Deviation: {error_std:.2f}")
    
    # BETTER DECISION MAKING
    # Real images usually have mean error < 15, fake ones > 20
    if mean_error > 25.0 and error_std > 20.0:
        result = "FAKE (Deepfake Detected)"
        confidence = min(95, mean_error)
    elif mean_error < 10.0:
        result = "REAL (No Deepfake)"
        confidence = 100 - mean_error
    else:
        result = "UNCERTAIN (Need more analysis)"
        confidence = 50
    
    print(f"\nResult: {result}")
    print(f"Confidence: {confidence:.2f}%")
    
    # Cleanup
    if os.path.exists(temp_path):
        os.remove(temp_path)
    
    return result, confidence, ela_image

def check_face_consistency_fixed(image_path):
    """
    Fixed face consistency check without symmetry error
    """
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    img = cv2.imread(image_path)
    if img is None:
        return "No image loaded", 0
        
    # Resize if too large
    height, width = img.shape[:2]
    if max(height, width) > 800:
        scale = 800 / max(height, width)
        new_w, new_h = int(width * scale), int(height * scale)
        img = cv2.resize(img, (new_w, new_h))
        
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Better face detection parameters
    faces = face_cascade.detectMultiScale(gray, 1.05, 6, minSize=(30, 30))
    
    if len(faces) == 0:
        return "No face detected", 50  # 50% confidence
    
    print(f"Faces detected: {len(faces)}")
    
    # Multiple faces check
    if len(faces) > 1:
        return "Multiple faces - might be normal", 60
    
    # Simple face quality check instead of symmetry
    x, y, w, h = faces[0]
    face_roi = gray[y:y+h, x:x+w]
    
    # Calculate face contrast and clarity
    face_contrast = np.std(face_roi)
    face_brightness = np.mean(face_roi)
    
    print(f"Face Contrast: {face_contrast:.2f}")
    print(f"Face Brightness: {face_brightness:.2f}")
    
    # Deepfaces often have unusual contrast or lighting
    if face_contrast < 20 or face_contrast > 80:
        return "Unusual face contrast - possible manipulation", 70
    elif face_brightness < 30 or face_brightness > 200:
        return "Unusual face lighting - possible manipulation", 65
    else:
        return "Normal face appearance", 80

def analyze_metadata(image_path):
    """
    Basic file analysis
    """
    try:
        file_size = os.path.getsize(image_path) / 1024  # KB
        print(f"File Size: {file_size:.2f} KB")
        
        img = cv2.imread(image_path)
        print(f"Image Dimensions: {img.shape[1]}x{img.shape[0]}")
        
        if file_size < 50:  # Very small file size
            return "Very small file - might be compressed", 60
        else:
            return "Normal file properties", 70
            
    except Exception as e:
        return f"Metadata error: {str(e)}", 50

# Main function
def main():
    print("=== IMPROVED DEEPFAKE DETECTION TOOL ===")
    print("Better analysis with improved algorithms")
    
    image_path = input("Enter image path to analyze: ")
    
    if not os.path.exists(image_path):
        print("Image file nahi mili!")
        return
    
    print("\n1. Improved Error Analysis...")
    result1, confidence1, ela_image = detect_deepfake_improved(image_path)
    
    print("\n2. Face Quality Analysis...")
    result2, confidence2 = check_face_consistency_fixed(image_path)
    
    print("\n3. File Metadata Analysis...")
    result3, confidence3 = analyze_metadata(image_path)
    
    print("\n" + "="*50)
    print("COMPREHENSIVE ANALYSIS:")
    print(f"Error Analysis: {result1} ({confidence1:.2f}%)")
    print(f"Face Quality: {result2} ({confidence2:.2f}%)")
    print(f"File Analysis: {result3} ({confidence3:.2f}%)")
    
    # Weighted final decision
    final_confidence = (confidence1 * 0.5 + confidence2 * 0.3 + confidence3 * 0.2)
    
    if "FAKE" in result1 and confidence1 > 70:
        print(f"\nFINAL RESULT: POTENTIAL DEEPFAKE DETECTED ({final_confidence:.2f}% confidence)")
    elif "REAL" in result1 and confidence1 > 70:
        print(f"\nFINAL RESULT: LIKELY REAL IMAGE ({final_confidence:.2f}% confidence)")
    else:
        print(f"\nFINAL RESULT: INCONCLUSIVE - NEEDS MANUAL REVIEW ({final_confidence:.2f}% confidence)")

if __name__ == "__main__":
    main()