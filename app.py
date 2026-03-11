import os
import numpy as np
import cv2
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from PIL import Image
import io
import colorsys
import json
from datetime import datetime
import base64

# Import the enhanced AI model
try:
    from ai_color_model import EnhancedColorAI
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("Warning: ai_color_model not found")

app = Flask(__name__, static_folder='.', template_folder='.')
CORS(app)

# Initialize Enhanced AI Model
ENHANCED_AI = None
MODEL_PATH = 'enhanced_ai_model.pkl'

# Store user history and favorites
user_history = {}
user_favorites = {}

def load_enhanced_ai():
    """Load the task-specific AI model"""
    global ENHANCED_AI
    if not AI_AVAILABLE:
        print(">>> Enhanced AI Model not available")
        return
    
    if os.path.exists(MODEL_PATH):
        try:
            ENHANCED_AI = EnhancedColorAI()
            ENHANCED_AI.load(MODEL_PATH)
            print("\n" + "="*70)
            print(">>> TASK-SPECIFIC AI SYSTEM LOADED!")
            print("="*70)
            print(">>> Specialized Tasks:")
            print(">>>   1. KNN → Skin Tone Classification")
            print(">>>   2. Decision Tree → Garment Categorization")
            print(">>>   3. Random Forest → Primary Palette Generation")
            print(">>>   4. CNN → Color Harmony Scoring & Refinement")
            print("="*70 + "\n")
        except Exception as e:
            print(f">>> Failed to load AI model: {e}")
            ENHANCED_AI = None
    else:
        print(f">>> AI model not found at {MODEL_PATH}")
        print(">>> Please run: python train_enhanced_model.py")

def hex_to_rgb(hex_code):
    """Convert hex to RGB"""
    hex_code = hex_code.lstrip('#')
    if len(hex_code) == 3:
        hex_code = ''.join([c * 2 for c in hex_code])
    return np.array([int(hex_code[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float32)

def rgb_to_hex(rgb):
    """Convert RGB to hex"""
    rgb = np.clip(np.round(rgb), 0, 255).astype(int)
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}".upper()

def get_dominant_colors(image_bytes, k=3):
    """Extract dominant colors from image using K-means clustering"""
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        img_array = np.array(image)
        
        # Resize for faster processing
        height, width = img_array.shape[:2]
        if width * height > 1000000:
            scale = (1000000 / (width * height)) ** 0.5
            new_width = int(width * scale)
            new_height = int(height * scale)
            img_array = cv2.resize(img_array, (new_width, new_height))
        
        pixels = img_array.reshape(-1, 3).astype(np.float32)

        # K-means clustering
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

        counts = np.bincount(labels.flatten(), minlength=k)
        sorted_indices = np.argsort(-counts)
        dominant_colors = centers[sorted_indices].astype(int)

        return [rgb_to_hex(color) for color in dominant_colors]
    except Exception as e:
        print(f"Color extraction error: {e}")
        return ["#999999"] * k

def analyze_skin_tone_from_image(image_bytes):
    """
    Advanced skin tone detection using:
    1. Computer vision for initial detection
    2. KNN AI model for classification
    """
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        img_array = np.array(image)
        
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Skin detection
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        skin = cv2.bitwise_and(img_array, img_array, mask=mask)
        
        skin_pixels = skin[mask > 0]
        if len(skin_pixels) > 0:
            avg_color = skin_pixels.mean(axis=0)
        else:
            # Fallback to center region
            h, w = img_array.shape[:2]
            center_y, center_x = h // 2, w // 2
            roi_size = min(h, w) // 4
            roi = img_array[
                max(0, center_y - roi_size):min(h, center_y + roi_size),
                max(0, center_x - roi_size):min(w, center_x + roi_size)
            ]
            avg_color = roi.reshape(-1, 3).mean(axis=0)
        
        # Use KNN AI to classify skin tone
        if ENHANCED_AI and AI_AVAILABLE:
            try:
                category = ENHANCED_AI.classify_skin_tone(avg_color)
                print(f"AI classified skin tone as: {category}")
            except Exception as e:
                print(f"AI classification failed: {e}, using fallback")
                category = classify_skin_tone_fallback(avg_color)
        else:
            category = classify_skin_tone_fallback(avg_color)
        
        hex_color = rgb_to_hex(avg_color)
        
        descriptions = {
            'Warm': 'Golden/peachy undertones',
            'Cool': 'Pink/rosy undertones',
            'Neutral': 'Balanced undertones'
        }
        
        return category, hex_color, descriptions.get(category, 'Balanced')
        
    except Exception as e:
        print(f"Skin tone detection error: {e}")
        return "Neutral", "#F4C2A0", "Balanced undertones"

def classify_skin_tone_fallback(avg_color):
    """Fallback skin tone classification"""
    r, g, b = avg_color / 255.0
    
    red_green_ratio = r / (g + 0.001)
    blue_ratio = b / (r + g + b + 0.001)
    
    if red_green_ratio > 1.2 and blue_ratio < 0.3:
        return "Warm"
    elif red_green_ratio < 0.8 and blue_ratio > 0.35:
        return "Cool"
    else:
        return "Neutral"

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/camera_capture', methods=['POST'])
def camera_capture():
    """Capture image from webcam"""
    try:
        data = request.json
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({"error": "No image data provided"}), 400
        
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        dominant_colors = get_dominant_colors(image_bytes, k=3)
        
        return jsonify({
            "status": "success",
            "colors": dominant_colors,
            "message": "Image captured and analyzed successfully"
        })
        
    except Exception as e:
        print(f"Camera capture error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/advanced_skin_tone_analysis', methods=['POST'])
def advanced_skin_tone_analysis():
    """Advanced skin tone analysis using KNN AI"""
    if 'face_image' not in request.files:
        return jsonify({"error": "No face image uploaded"}), 400
    
    try:
        file = request.files['face_image']
        image_bytes = file.read()
        
        category, hex_color, description = analyze_skin_tone_from_image(image_bytes)
        
        # Generate palette for skin tone
        base_palette = generate_fallback_palette(hex_to_rgb(hex_color), category)
        
        # Best colors by skin tone
        best_colors = {
            'Warm': ["#D2691E", "#8B4513", "#CD853F", "#A0522D", "#8B7355"],
            'Cool': ["#87CEEB", "#9370DB", "#6495ED", "#AFEEEE", "#DDA0DD"],
            'Neutral': ["#FF6B6B", "#4ECDC4", "#FFD166", "#06D6A0", "#118AB2"]
        }
        
        avoid_colors = []
        if category == "Warm":
            avoid_colors = ["#0000FF", "#8A2BE2", "#00CED1", "#4682B4"]
        elif category == "Cool":
            avoid_colors = ["#FF4500", "#FF8C00", "#DAA520", "#B8860B"]
        
        return jsonify({
            "status": "success",
            "skin_tone": {
                "category": category,
                "color": hex_color,
                "description": description,
                "ai_classified": ENHANCED_AI is not None
            },
            "recommendations": {
                "palette": base_palette,
                "best_colors": best_colors.get(category, []),
                "avoid_colors": avoid_colors
            },
            "personalized_tips": f"{category} skin tones look best with colors that complement their undertones."
        })
        
    except Exception as e:
        print(f"Advanced skin tone analysis error: {e}")
        return jsonify({
            "status": "success",
            "skin_tone": {
                "category": "Neutral",
                "color": "#F4C2A0",
                "description": "Balanced undertones",
                "ai_classified": False
            },
            "recommendations": {
                "palette": generate_fallback_palette(hex_to_rgb("#F4C2A0"), "Neutral"),
                "best_colors": ["#FF6B6B", "#4ECDC4", "#FFD166", "#06D6A0", "#118AB2"],
                "avoid_colors": []
            },
            "personalized_tips": "Neutral skin tones work well with most colors."
        })

@app.route('/predict_outfit', methods=['POST'])
def predict_outfit():
    """
    AI-powered color palette prediction using task-specific models:
    - Random Forest for palette generation
    - CNN for harmony refinement
    """
    if 'outfit_image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    try:
        file = request.files['outfit_image']
        skin_tone = request.form.get('skin_tone_category', 'Neutral')
        selected_color = request.form.get('selected_color')
        gender = request.form.get('gender', 'Male')
        garment_type = request.form.get('garment_type', 'shirt_m')

        image_bytes = file.read()
        dominant_colors = get_dominant_colors(image_bytes, k=3)

        base_hex = selected_color if selected_color and selected_color in dominant_colors else dominant_colors[0]
        base_rgb = hex_to_rgb(base_hex)

        print(f"\n{'='*70}")
        print(f"AI COLOR RECOMMENDATION - TASK-SPECIFIC APPROACH")
        print(f"{'='*70}")
        print(f"Base Color: {base_hex}")
        print(f"Skin Tone: {skin_tone}")
        print(f"Garment: {garment_type}")
        
        # Use task-specific AI models
        if ENHANCED_AI and AI_AVAILABLE:
            try:
                print("\n[Random Forest] Generating primary palette...")
                predicted_palette = ENHANCED_AI.generate_palette(
                    base_rgb, 
                    skin_tone=skin_tone
                )
                
                print("[CNN] Scoring and refining harmony...")
                refined_palette = ENHANCED_AI.score_and_refine_palette(
                    base_rgb,
                    predicted_palette
                )
                
                suggestions = [rgb_to_hex(color) for color in refined_palette]
                ai_status = "Task-Specific AI Active"
                print(f"✓ Palette generated and refined!")
                print(f"Suggestions: {suggestions}")
                
            except Exception as e:
                print(f"AI prediction failed: {e}")
                print("Using fallback method...")
                suggestions = generate_fallback_palette(base_rgb, skin_tone)
                ai_status = "Fallback Mode"
        else:
            print("AI not available, using color theory...")
            suggestions = generate_fallback_palette(base_rgb, skin_tone)
            ai_status = "Color Theory Mode"
        
        print(f"{'='*70}\n")

        garment_names = {
            'shirt_m': 'Shirt',
            'jacket_m': 'Jacket/Hoodie',
            'pants_m': 'Pants/Jeans',
            'shirt_f': 'Shirt/Top',
            'jacket_f': 'Jacket/Hoodie',
            'pants_f': 'Jeans/Pants',
            'skirt_f': 'Skirt',
            'abaya_f': 'Abaya'
        }

        garment_suggestions = {
            'shirt_m': 'Pants Color',
            'jacket_m': 'Pants Color',
            'pants_m': 'Shirt Color',
            'shirt_f': 'Pants Color',
            'jacket_f': 'Pants Color',
            'pants_f': 'Shirt Color',
            'skirt_f': 'Top Color',
            'abaya_f': 'Scarf Color'
        }

        return jsonify({
            "status": "success",
            "top_colors": dominant_colors,
            "selected_color": base_hex,
            "suggestions": suggestions,
            "skin_tone_category": skin_tone,
            "gender": gender,
            "garment_type": garment_type,
            "garment_name": garment_names.get(garment_type, 'Garment'),
            "suggestion_for": garment_suggestions.get(garment_type, 'Matching Colors'),
            "personalized_tips": f"Perfect palette for {skin_tone} skin tone.",
            "ai_info": {
                "model": "Task-Specific AI System",
                "tasks": {
                    "knn": "Skin Tone Classification",
                    "decision_tree": "Garment Categorization",
                    "random_forest": "Palette Generation",
                    "cnn": "Harmony Refinement"
                },
                "status": ai_status
            }
        })

    except Exception as e:
        print(f"Error in prediction: {e}")
        return jsonify({"error": str(e)}), 500

def generate_fallback_palette(base_rgb, skin_tone='Neutral'):
    """Enhanced fallback palette using color theory (NO SEASON)"""
    r, g, b = base_rgb / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    
    # Black/White handling
    if v < 0.2:
        return ["#2C2C2C", "#666666", "#CCCCCC", "#FFFFFF"]
    if v > 0.9 and s < 0.1:
        return ["#F5F5F5", "#E0E0E0", "#A0A0A0", "#FFB6C1"]
    
    palette = []
    
    # Generate harmonious colors
    # Light tint
    palette.append(create_color(h, max(0.15, s * 0.5), min(0.92, v * 1.15)))
    
    # Base adjusted
    palette.append(create_color(h, min(0.80, s * 1.05), min(0.85, v)))
    
    # Darker shade
    palette.append(create_color(h, min(0.85, s * 1.1), max(0.35, v * 0.75)))
    
    # Complementary
    comp_h = (h + 0.5) % 1.0
    palette.append(create_color(comp_h, min(0.65, s * 0.75), min(0.78, v * 1.05)))
    
    # Adjust for skin tone
    if skin_tone == 'Warm':
        palette = [adjust_warm(c) for c in palette]
    elif skin_tone == 'Cool':
        palette = [adjust_cool(c) for c in palette]
    
    return [rgb_to_hex(color) for color in palette]

def create_color(h, s, v):
    """Create RGB color from HSV"""
    s = max(0.1, min(0.85, s))
    v = max(0.30, min(0.90, v))
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return np.array([r*255, g*255, b*255])

def adjust_warm(rgb):
    """Adjust color for warm skin tone"""
    r, g, b = rgb / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h - 0.02) % 1.0
    s = min(0.85, s * 1.08)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return np.array([r*255, g*255, b*255])

def adjust_cool(rgb):
    """Adjust color for cool skin tone"""
    r, g, b = rgb / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + 0.02) % 1.0
    s = min(0.80, s * 1.05)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return np.array([r*255, g*255, b*255])

@app.route('/save_history', methods=['POST'])
def save_history():
    """Save user's palette history"""
    try:
        data = request.json
        user_id = data.get('user_id', 'default_user')
        
        if user_id not in user_history:
            user_history[user_id] = []
        
        history_entry = {
            'timestamp': datetime.now().isoformat(),
            'base_color': data.get('base_color'),
            'suggestions': data.get('suggestions'),
            'skin_tone': data.get('skin_tone'),
            'garment_type': data.get('garment_type')
        }
        
        user_history[user_id].append(history_entry)
        
        if len(user_history[user_id]) > 50:
            user_history[user_id] = user_history[user_id][-50:]
        
        return jsonify({
            "status": "success",
            "message": "History saved",
            "total_entries": len(user_history[user_id])
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_history', methods=['GET'])
def get_history():
    """Get user's palette history"""
    user_id = request.args.get('user_id', 'default_user')
    history = user_history.get(user_id, [])
    
    return jsonify({
        "status": "success",
        "history": history
    })

@app.route('/save_favorite', methods=['POST'])
def save_favorite():
    """Save palette to favorites"""
    try:
        data = request.json
        user_id = data.get('user_id', 'default_user')
        
        if user_id not in user_favorites:
            user_favorites[user_id] = []
        
        favorite_entry = {
            'id': len(user_favorites[user_id]) + 1,
            'timestamp': datetime.now().isoformat(),
            'base_color': data.get('base_color'),
            'suggestions': data.get('suggestions'),
            'skin_tone': data.get('skin_tone'),
            'garment_type': data.get('garment_type'),
            'name': data.get('name', f"Palette {len(user_favorites[user_id]) + 1}")
        }
        
        user_favorites[user_id].append(favorite_entry)
        
        return jsonify({
            "status": "success",
            "message": "Favorite saved",
            "favorite_id": favorite_entry['id']
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_favorites', methods=['GET'])
def get_favorites():
    """Get user's favorite palettes"""
    user_id = request.args.get('user_id', 'default_user')
    favorites = user_favorites.get(user_id, [])
    
    return jsonify({
        "status": "success",
        "favorites": favorites
    })

@app.route('/delete_favorite', methods=['POST'])
def delete_favorite():
    """Delete a favorite palette"""
    try:
        data = request.json
        user_id = data.get('user_id', 'default_user')
        favorite_id = data.get('favorite_id')
        
        if user_id in user_favorites:
            user_favorites[user_id] = [
                f for f in user_favorites[user_id] 
                if f['id'] != favorite_id
            ]
        
        return jsonify({
            "status": "success",
            "message": "Favorite deleted"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    load_enhanced_ai()
    print()
    print("="*70)
    print(">>> MATCHMUSE - TASK-SPECIFIC AI FASHION SYSTEM")
    print("="*70)
    print(">>> Specialized AI Tasks:")
    print(">>>   1. KNN → Skin Tone Classification")
    print(">>>   2. Decision Tree → Garment Categorization")
    print(">>>   3. Random Forest → Primary Palette Generation")
    print(">>>   4. CNN → Color Harmony Scoring & Refinement")
    print(">>> Features:")
    print(">>>   • Each algorithm handles its specialized task")
    print(">>>   • Improved accuracy through task specialization")
    print(">>>   • Better color harmonies and combinations")
    print(">>>   • Real-time camera integration")
    print(">>>   • History and favorites tracking")
    print(">>> Open http://localhost:5000 in your browser")
    print("="*70)
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)