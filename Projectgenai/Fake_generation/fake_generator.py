import cv2
import numpy as np
import dlib
import os

# Check if landmark file exists
landmark_file = r"C:\Users\vishw\OneDrive\Desktop\Projectgenai\shape_predictor_68_face_landmarks.dat"
if not os.path.exists(landmark_file):
    print(f"ERROR: {landmark_file} nahi mili!")
    print("Please download from: https://github.com/italojs/facial-landmarks-recognition/raw/master/shape_predictor_68_face_landmarks.dat")
    exit()

# Initialize face detector and shape predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(landmark_file)

def get_landmarks(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = detector(gray, 1)
    
    if len(faces) == 0:
        return None
    
    landmarks = predictor(gray, faces[0])
    points = np.array([[p.x, p.y] for p in landmarks.parts()])
    return points

def simple_face_swap(source_img, target_img):
    # Get landmarks for both faces
    src_points = get_landmarks(source_img)
    dst_points = get_landmarks(target_img)
    
    if src_points is None or dst_points is None:
        print("Dono images mein clear faces honi chahiye!")
        return target_img

    # Get the convex hull for source face
    hull = cv2.convexHull(src_points)
    
    # Find the bounding rectangle of the convex hull
    rect = cv2.boundingRect(hull)
    
    # Create mask for the convex hull
    mask = np.zeros(source_img.shape[:2], dtype=np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)
    
    # Extract the face region from source image
    x, y, w, h = rect
    source_face = source_img[y:y+h, x:x+w].copy()
    mask_face = mask[y:y+h, x:x+w].copy()
    
    # Get landmarks for the target face and find its convex hull
    target_hull = cv2.convexHull(dst_points)
    target_rect = cv2.boundingRect(target_hull)
    tx, ty, tw, th = target_rect
    
    # Resize the source face to match target face size
    resized_face = cv2.resize(source_face, (tw, th))
    resized_mask = cv2.resize(mask_face, (tw, th))
    
    # Create a blank image of target size
    face_on_target = np.zeros_like(target_img)
    
    # Place the resized face on the target image at the correct position
    face_on_target[ty:ty+th, tx:tx+tw] = resized_face
    
    # Create the final mask
    final_mask = np.zeros_like(target_img[:,:,0])
    final_mask[ty:ty+th, tx:tx+tw] = resized_mask
    
    # Use seamless cloning for better blending
    center = (tx + tw//2, ty + th//2)
    result = cv2.seamlessClone(face_on_target, target_img, final_mask, center, cv2.NORMAL_CLONE)
    
    return result

# Load images
source = cv2.imread(r"C:\Users\vishw\Downloads\img_fake.jpg")
target = cv2.imread(r"C:\Users\vishw\OneDrive\Pictures\adarsh_photo.jpg")

if source is None:
    print("Error: source image load nahi hui. Check karo file exists")
elif target is None:
    print("Error: target image load nahi hui. Check karo file exists")
else:
    print("Images successfully loaded...")
    print("Face swap shuru...")
    
    # Perform face swap
    result = simple_face_swap(source, target)
    
    # Save result
    cv2.imwrite("result.jpg", result)
    print("Face swap complete! Check result.jpg")
    
    # Show results
    cv2.imshow('Source', source)
    cv2.imshow('Target', target)
    cv2.imshow('Result', result)
    cv2.waitKey(0)
    cv2.destroyAllWindows()