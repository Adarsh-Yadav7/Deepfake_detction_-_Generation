from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import dlib
import os
from werkzeug.utils import secure_filename
import uuid
import traceback

app = Flask(__name__)
CORS(app)

app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Initialize dlib - FULL PATH DO
landmark_file = r"C:\Users\vishw\OneDrive\Desktop\Projectgenai\shape_predictor_68_face_landmarks.dat"
try:
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(landmark_file)
    dlib_available = True
    print("✅ Dlib loaded successfully!")
except Exception as e:
    dlib_available = False
    print(f"❌ Dlib failed: {e}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ['jpg', 'jpeg', 'png', 'jfif']

def get_landmarks(img):
    try:
        if not dlib_available:
            # Fallback to OpenCV
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            if len(faces) == 0:
                return None
            x, y, w, h = faces[0]
            points = [[x, y], [x + w, y], [x, y + h], [x + w, y + h]]
            return np.array(points)
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = detector(gray, 1)
        if len(faces) == 0:
            return None
        landmarks = predictor(gray, faces[0])
        return np.array([[p.x, p.y] for p in landmarks.parts()])
    except Exception as e:
        print(f"Landmark error: {e}")
        return None

def simple_face_swap(source_img, target_img):
    try:
        src_points = get_landmarks(source_img)
        dst_points = get_landmarks(target_img)
        
        if src_points is None or dst_points is None:
            return target_img

        hull = cv2.convexHull(src_points)
        rect = cv2.boundingRect(hull)
        
        mask = np.zeros(source_img.shape[:2], dtype=np.uint8)
        cv2.fillConvexPoly(mask, hull, 255)
        
        x, y, w, h = rect
        source_face = source_img[y:y+h, x:x+w].copy()
        mask_face = mask[y:y+h, x:x+w].copy()
        
        target_hull = cv2.convexHull(dst_points)
        target_rect = cv2.boundingRect(target_hull)
        tx, ty, tw, th = target_rect
        
        resized_face = cv2.resize(source_face, (tw, th))
        resized_mask = cv2.resize(mask_face, (tw, th))
        
        face_on_target = np.zeros_like(target_img)
        face_on_target[ty:ty+th, tx:tx+tw] = resized_face
        
        final_mask = np.zeros_like(target_img[:,:,0])
        final_mask[ty:ty+th, tx:tx+tw] = resized_mask
        
        center = (tx + tw//2, ty + th//2)
        result = cv2.seamlessClone(face_on_target, target_img, final_mask, center, cv2.NORMAL_CLONE)
        
        return result
    except Exception as e:
        print(f"Face swap error: {e}")
        return target_img

def detect_deepfake_improved(image_path):
    try:
        original = cv2.imread(image_path)
        if original is None:
            return "Error: Image not loaded", 0, None
        
        height, width = original.shape[:2]
        if max(height, width) > 800:
            scale = 800 / max(height, width)
            new_w, new_h = int(width * scale), int(height * scale)
            original = cv2.resize(original, (new_w, new_h))
        
        original_rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
        
        temp_path = "temp_detect.jpg"
        cv2.imwrite(temp_path, original, [cv2.IMWRITE_JPEG_QUALITY, 90])
        compressed = cv2.imread(temp_path)
        
        if compressed is None:
            return "Error: Compression failed", 0, None
            
        compressed_rgb = cv2.cvtColor(compressed, cv2.COLOR_BGR2RGB)
        
        ela_image = np.abs(original_rgb.astype(np.float32) - compressed_rgb.astype(np.float32))
        ela_image = ela_image.max(axis=2)
        if ela_image.max() > 0:
            ela_image = (ela_image / ela_image.max() * 255).astype(np.uint8)
        else:
            ela_image = ela_image.ast(np.uint8)
        
        mean_error = np.mean(ela_image)
        max_error = np.max(ela_image)
        error_std = np.std(ela_image)
        
        if mean_error > 25.0 and error_std > 20.0:
            result = "FAKE (Deepfake Detected)"
            confidence = min(95, mean_error)
        elif mean_error < 10.0:
            result = "REAL (No Deepfake)"
            confidence = 100 - mean_error
        else:
            result = "UNCERTAIN (Need more analysis)"
            confidence = 50
        
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return result, confidence, ela_image
        
    except Exception as e:
        return f"Error: {str(e)}", 0, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_deepfake():
    try:
        print("Generate request received")
        
        if 'source' not in request.files or 'target' not in request.files:
            return jsonify({'error': 'Source and target images required'}), 400
        
        source_file = request.files['source']
        target_file = request.files['target']
        
        if source_file.filename == '' or target_file.filename == '':
            return jsonify({'error': 'No selected files'}), 400
        
        if not (allowed_file(source_file.filename) and allowed_file(target_file.filename)):
            return jsonify({'error': 'Invalid file type'}), 400
        
        source_filename = str(uuid.uuid4()) + '_' + secure_filename(source_file.filename)
        target_filename = str(uuid.uuid4()) + '_' + secure_filename(target_file.filename)
        
        source_path = os.path.join(app.config['UPLOAD_FOLDER'], source_filename)
        target_path = os.path.join(app.config['UPLOAD_FOLDER'], target_filename)
        
        source_file.save(source_path)
        target_file.save(target_path)
        
        source = cv2.imread(source_path)
        target = cv2.imread(target_path)
        
        if source is None or target is None:
            return jsonify({'error': 'Failed to load images'}), 400
        
        print("Generating deepfake...")
        result = simple_face_swap(source, target)
        
        result_filename = f'result_{uuid.uuid4().hex}.jpg'
        result_path = os.path.join(app.config['UPLOAD_FOLDER'], result_filename)
        cv2.imwrite(result_path, result)
        
        print("Deepfake generated successfully!")
        return jsonify({
            'success': True,
            'result_url': f'/uploads/{result_filename}',
            'message': 'Deepfake generated successfully'
        })
        
    except Exception as e:
        print(f"Generate error: {traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

@app.route('/detect', methods=['POST'])
def detect_deepfake():
    try:
        print("Detect request received")
        
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(image_file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        filename = str(uuid.uuid4()) + '_' + secure_filename(image_file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image_file.save(filepath)
        
        print("Analyzing image...")
        result, confidence, _ = detect_deepfake_improved(filepath)
        
        print(f"Detection result: {result}, Confidence: {confidence}")
        return jsonify({
            'success': True,
            'result': result,
            'confidence': float(confidence),
            'image_url': f'/uploads/{filename}'
        })
        
    except Exception as e:
        print(f"Detect error: {traceback.format_exc()}")
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
    print("🚀 Server starting at http://localhost:5000")
    app.run(debug=True, port=5000, threaded=True)