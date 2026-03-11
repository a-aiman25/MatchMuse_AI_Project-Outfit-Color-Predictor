import numpy as np
import colorsys
import random
import joblib
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
import pandas as pd
import csv

# For CNN
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    CNN_AVAILABLE = True
except ImportError:
    CNN_AVAILABLE = False
    print("Warning: TensorFlow not available. CNN will be disabled.")

class EnhancedColorAI:
    """
    Task-Specific AI Color Recommendation System:
    1. KNN → Skin tone classification
    2. Decision Tree → Garment type categorization
    3. Random Forest → Primary color palette generation
    4. CNN → Color harmony scoring and refinement
    """
    
    def __init__(self):
        # Task 1: KNN for skin tone classification
        self.knn_skin_classifier = KNeighborsClassifier(n_neighbors=7, weights='distance')
        
        # Task 2: Decision Tree for garment categorization
        self.dt_garment_classifier = DecisionTreeClassifier(max_depth=10, random_state=42)
        
        # Task 3: Random Forest for palette generation (MAIN TASK)
        self.rf_palette_generator = RandomForestClassifier(
            n_estimators=200, 
            max_depth=20, 
            random_state=42,
            n_jobs=-1
        )
        
        # Task 4: CNN for harmony scoring
        self.cnn_harmony_scorer = None
        
        self.scaler = StandardScaler()
        self.skin_label_encoder = LabelEncoder()
        self.garment_label_encoder = LabelEncoder()
        self.palette_label_encoder = LabelEncoder()
        
        self.is_trained = False
        
        # Color theory rules for palette generation
        self.color_schemes = {
            'complementary': lambda h: [(h, 1.0), ((h + 0.5) % 1.0, 0.9)],
            'analogous': lambda h: [(h, 1.0), ((h + 0.083) % 1.0, 0.9), ((h - 0.083) % 1.0, 0.9)],
            'triadic': lambda h: [(h, 1.0), ((h + 0.333) % 1.0, 0.9), ((h - 0.333) % 1.0, 0.9)],
            'monochromatic': lambda h: [(h, 1.0), (h, 0.7), (h, 0.5), (h, 0.3)]
        }
        
    def extract_color_features(self, rgb):
        """Extract 15 comprehensive color features"""
        r, g, b = rgb / 255.0
        
        # HSV color space
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        
        # HSL color space
        h_hsl, l, s_hsl = colorsys.rgb_to_hls(r, g, b)
        
        # Color characteristics
        warmth = (r - b)
        brightness = 0.299*r + 0.587*g + 0.114*b
        chroma = max(r, g, b) - min(r, g, b)
        
        # Color dominance
        total = r + g + b + 0.001
        red_dominance = r / total
        green_dominance = g / total
        blue_dominance = b / total
        
        # Color relationships
        rg_diff = abs(r - g)
        rb_diff = abs(r - b)
        gb_diff = abs(g - b)
        
        return np.array([
            r, g, b, h, s, v, l, s_hsl,
            warmth, brightness, chroma,
            red_dominance, green_dominance, blue_dominance
        ])
    
    def extract_skin_features(self, rgb):
        """Extract skin-specific features for KNN"""
        r, g, b = rgb / 255.0
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        
        # Skin tone specific metrics
        red_green_ratio = r / (g + 0.001)
        blue_ratio = b / (r + g + b + 0.001)
        
        return np.array([
            r, g, b, h, s, v,
            red_green_ratio, blue_ratio,
            r * v, g * v, b * v  # Weighted by brightness
        ])
    
    def generate_training_data(self, n_samples=20000):
        """Generate comprehensive training data for all tasks"""
        print(f"Generating {n_samples} training samples for all tasks...")
        
        # Data for CSV export
        csv_data = []
        
        # Data for skin tone classification (KNN)
        X_skin = []
        y_skin = []
        
        # Data for garment categorization (Decision Tree)
        X_garment = []
        y_garment = []
        
        # Data for palette generation (Random Forest)
        X_palette = []
        y_palette_labels = []
        
        # Data for harmony scoring (CNN)
        X_harmony = []
        y_harmony = []
        
        # Define realistic color schemes with better harmony
        schemes = {
            'neutral_classic': {
                'base_colors': [(0.0, 0.0, 0.95), (0.08, 0.15, 0.85), (0.0, 0.0, 0.2)],
                'palettes': [
                    # White base
                    [(255, 255, 255), (220, 220, 220), (100, 100, 100), (50, 50, 50)],
                    # Beige base
                    [(245, 235, 220), (200, 180, 160), (140, 120, 100), (80, 70, 60)],
                    # Gray base
                    [(200, 200, 200), (150, 150, 150), (100, 100, 100), (50, 50, 50)]
                ]
            },
            'complementary_warm': {
                'base_colors': [(0.03, 0.7, 0.8), (0.08, 0.6, 0.75), (0.0, 0.65, 0.7)],
                'palettes': [
                    # Orange base
                    [(230, 120, 50), (50, 150, 180), (240, 200, 150), (40, 60, 80)],
                    # Coral base
                    [(255, 127, 80), (80, 180, 200), (255, 200, 180), (60, 80, 100)],
                    # Red-orange base
                    [(220, 80, 40), (40, 160, 180), (240, 180, 150), (30, 70, 90)]
                ]
            },
            'analogous_cool': {
                'base_colors': [(0.58, 0.6, 0.7), (0.50, 0.55, 0.65), (0.67, 0.5, 0.75)],
                'palettes': [
                    # Blue base
                    [(70, 130, 180), (90, 160, 200), (50, 100, 150), (200, 210, 220)],
                    # Teal base
                    [(0, 128, 128), (64, 164, 164), (32, 96, 96), (220, 235, 235)],
                    # Navy base
                    [(25, 25, 112), (65, 105, 225), (15, 15, 70), (200, 210, 230)]
                ]
            },
            'earth_tones': {
                'base_colors': [(0.08, 0.6, 0.6), (0.12, 0.55, 0.65), (0.05, 0.5, 0.55)],
                'palettes': [
                    # Brown base
                    [(139, 90, 60), (180, 140, 100), (100, 70, 50), (220, 200, 180)],
                    # Olive base
                    [(107, 142, 35), (85, 107, 47), (128, 128, 0), (220, 230, 200)],
                    # Terracotta base
                    [(204, 78, 42), (160, 82, 45), (139, 69, 19), (245, 220, 200)]
                ]
            },
            'vibrant_modern': {
                'base_colors': [(0.83, 0.7, 0.7), (0.50, 0.8, 0.75), (0.33, 0.75, 0.7)],
                'palettes': [
                    # Magenta base
                    [(199, 21, 133), (255, 105, 180), (139, 0, 139), (240, 220, 235)],
                    # Cyan base
                    [(0, 206, 209), (64, 224, 208), (0, 139, 139), (220, 245, 245)],
                    # Lime base
                    [(50, 205, 50), (124, 252, 0), (34, 139, 34), (230, 245, 220)]
                ]
            }
        }
        
        # Skin tones for classification
        skin_tones = {
            'Warm': [(0.08, 0.4, 0.75), (0.08, 0.45, 0.70), (0.10, 0.5, 0.65)],
            'Cool': [(0.0, 0.3, 0.85), (0.96, 0.25, 0.80), (0.94, 0.35, 0.75)],
            'Neutral': [(0.08, 0.2, 0.80), (0.06, 0.25, 0.75), (0.08, 0.3, 0.70)]
        }
        
        # Garment types
        garment_types = ['shirt', 'jacket', 'pants', 'skirt', 'dress', 'abaya']
        
        # Add CSV header
        csv_data.append([
            'sample_id', 'r', 'g', 'b', 'h', 's', 'v', 'l', 's_hsl',
            'warmth', 'brightness', 'chroma',
            'red_dominance', 'green_dominance', 'blue_dominance',
            'skin_tone', 'garment_type', 'color_scheme',
            'palette_color_1_r', 'palette_color_1_g', 'palette_color_1_b',
            'palette_color_2_r', 'palette_color_2_g', 'palette_color_2_b',
            'palette_color_3_r', 'palette_color_3_g', 'palette_color_3_b',
            'palette_color_4_r', 'palette_color_4_g', 'palette_color_4_b',
            'harmony_score'
        ])
        
        sample_id = 0
        samples_per_scheme = n_samples // len(schemes)
        
        for scheme_name, scheme_data in schemes.items():
            for _ in range(samples_per_scheme):
                sample_id += 1
                
                # Generate base color
                base_hsv = random.choice(scheme_data['base_colors'])
                base_h = (base_hsv[0] + random.uniform(-0.05, 0.05)) % 1.0
                base_s = max(0.2, min(0.9, base_hsv[1] * random.uniform(0.9, 1.1)))
                base_v = max(0.3, min(0.95, base_hsv[2] * random.uniform(0.9, 1.1)))
                
                r, g, b = colorsys.hsv_to_rgb(base_h, base_s, base_v)
                base_rgb = np.array([r*255, g*255, b*255])
                
                # Select palette with slight variation
                palette = random.choice(scheme_data['palettes'])
                varied_palette = []
                for color in palette:
                    varied = np.array([
                        max(0, min(255, color[0] + random.randint(-10, 10))),
                        max(0, min(255, color[1] + random.randint(-10, 10))),
                        max(0, min(255, color[2] + random.randint(-10, 10)))
                    ])
                    varied_palette.append(varied)
                
                # Extract features
                color_features = self.extract_color_features(base_rgb)
                
                # CSV data collection
                csv_row = [sample_id]
                csv_row.extend([r, g, b, base_h, base_s, base_v, color_features[6], color_features[7]])
                csv_row.extend([color_features[8], color_features[9], color_features[10]])
                csv_row.extend([color_features[11], color_features[12], color_features[13]])
                
                # Task 1: Skin tone classification data
                skin_tone = "N/A"
                if random.random() < 0.3:  # 30% skin tone samples
                    skin_tone = random.choice(list(skin_tones.keys()))
                    skin_hsv = random.choice(skin_tones[skin_tone])
                    sr, sg, sb = colorsys.hsv_to_rgb(*skin_hsv)
                    skin_rgb = np.array([sr*255, sg*255, sb*255])
                    X_skin.append(self.extract_skin_features(skin_rgb))
                    y_skin.append(skin_tone)
                
                csv_row.append(skin_tone)
                
                # Task 2: Garment categorization data
                garment = random.choice(garment_types)
                X_garment.append(color_features)
                y_garment.append(garment)
                csv_row.append(garment)
                
                # Task 3: Palette generation data
                X_palette.append(color_features)
                y_palette_labels.append(scheme_name)
                csv_row.append(scheme_name)
                
                # Add palette colors to CSV
                for i in range(4):
                    if i < len(varied_palette):
                        csv_row.extend(varied_palette[i])
                    else:
                        csv_row.extend([0, 0, 0])  # Fill with zeros if fewer than 4 colors
                
                # Task 4: Harmony scoring data
                harmony_score = 0.0
                if CNN_AVAILABLE and random.random() < 0.5:
                    # Create input: base color + palette
                    harmony_input = np.concatenate([
                        base_rgb / 255.0,
                        np.array(varied_palette).flatten() / 255.0
                    ])
                    
                    # Score harmony (0-1) based on color theory
                    harmony_score = self.calculate_harmony_score(base_rgb, varied_palette)
                    
                    X_harmony.append(harmony_input)
                    y_harmony.append(harmony_score)
                
                csv_row.append(harmony_score)
                csv_data.append(csv_row)
        
        # Save CSV file
        self.save_dataset_to_csv(csv_data, "color_dataset.csv")
        
        return (np.array(X_skin), np.array(y_skin),
                np.array(X_garment), np.array(y_garment),
                np.array(X_palette), np.array(y_palette_labels),
                np.array(X_harmony), np.array(y_harmony))
    
    def save_dataset_to_csv(self, data, filename="color_dataset.csv"):
        """Save generated dataset to CSV file"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(data)
            
            # Create a summary statistics CSV
            self.create_summary_csv(data, "color_dataset_summary.csv")
            
            print(f"✓ Dataset saved to {filename}")
            print(f"✓ Summary saved to color_dataset_summary.csv")
            
            # Print dataset statistics
            if len(data) > 1:  # Excluding header
                print(f"  • Total samples: {len(data)-1}")
                print(f"  • Features per sample: {len(data[0])-1}")
                
                # Count samples by scheme
                schemes_count = {}
                for row in data[1:]:  # Skip header
                    scheme = row[15]  # color_scheme column (index 15)
                    if scheme in schemes_count:
                        schemes_count[scheme] += 1
                    else:
                        schemes_count[scheme] = 1
                
                print(f"  • Distribution by color scheme:")
                for scheme, count in schemes_count.items():
                    print(f"    - {scheme}: {count} samples")
        
        except Exception as e:
            print(f"⚠ Could not save CSV file: {e}")
    
    def create_summary_csv(self, data, filename="color_dataset_summary.csv"):
        """Create a summary CSV with statistics"""
        if len(data) <= 1:  # Only header or empty
            return
        
        summary_data = []
        
        # Header for summary
        summary_data.append([
            'metric', 'value', 'description'
        ])
        
        # Basic statistics
        summary_data.append(['total_samples', len(data)-1, 'Total number of color samples'])
        summary_data.append(['features_per_sample', len(data[0])-1, 'Number of features per sample'])
        
        # Count by color scheme
        schemes_count = {}
        for row in data[1:]:
            scheme = row[15]  # color_scheme column (index 15)
            if scheme in schemes_count:
                schemes_count[scheme] += 1
            else:
                schemes_count[scheme] = 1
        
        for scheme, count in schemes_count.items():
            summary_data.append([f'scheme_{scheme}', count, f'Samples in {scheme} color scheme'])
        
        # Color statistics (average RGB values)
        r_values = [row[1] for row in data[1:] if len(row) > 1]
        g_values = [row[2] for row in data[1:] if len(row) > 2]
        b_values = [row[3] for row in data[1:] if len(row) > 3]
        
        if r_values:
            avg_r = sum(r_values) / len(r_values)
            avg_g = sum(g_values) / len(g_values)
            avg_b = sum(b_values) / len(b_values)
            
            summary_data.append(['average_r', avg_r, 'Average red component (0-255)'])
            summary_data.append(['average_g', avg_g, 'Average green component (0-255)'])
            summary_data.append(['average_b', avg_b, 'Average blue component (0-255)'])
        
        # Skin tone distribution
        skin_tones = [row[14] for row in data[1:] if len(row) > 14 and row[14] != "N/A"]
        if skin_tones:
            warm_count = skin_tones.count('Warm')
            cool_count = skin_tones.count('Cool')
            neutral_count = skin_tones.count('Neutral')
            
            summary_data.append(['skin_tone_warm', warm_count, 'Warm skin tone samples'])
            summary_data.append(['skin_tone_cool', cool_count, 'Cool skin tone samples'])
            summary_data.append(['skin_tone_neutral', neutral_count, 'Neutral skin tone samples'])
        
        # Save summary CSV
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(summary_data)
        except Exception as e:
            print(f"⚠ Could not save summary CSV: {e}")
    
    def calculate_harmony_score(self, base_rgb, palette):
        """Calculate color harmony score (0-1)"""
        base_h, base_s, base_v = colorsys.rgb_to_hsv(*base_rgb / 255.0)
        
        harmony_score = 0.0
        count = 0
        
        for color in palette:
            h, s, v = colorsys.rgb_to_hsv(*color / 255.0)
            
            # Hue harmony (complementary, analogous, triadic)
            hue_diff = abs(h - base_h)
            if hue_diff > 0.5:
                hue_diff = 1.0 - hue_diff
            
            # Good harmony at specific intervals
            if hue_diff < 0.05 or abs(hue_diff - 0.083) < 0.05 or abs(hue_diff - 0.5) < 0.05:
                harmony_score += 1.0
            else:
                harmony_score += 0.5
            
            # Saturation harmony
            if abs(s - base_s) < 0.3:
                harmony_score += 0.5
            
            # Value contrast
            if abs(v - base_v) > 0.2:
                harmony_score += 0.5
            
            count += 1
        
        return min(1.0, harmony_score / (count * 2.0))
    
    def create_cnn_harmony_model(self, input_size):
        """Create CNN for harmony scoring"""
        if not CNN_AVAILABLE:
            return None
        
        model = keras.Sequential([
            layers.Input(shape=(input_size,)),
            
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.2),
            
            # Output: harmony score (0-1)
            layers.Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self):
        """Train all four models on their specific tasks"""
        print("="*70)
        print("TRAINING TASK-SPECIFIC AI COLOR SYSTEM")
        print("="*70)
        
        # Generate training data
        (X_skin, y_skin, X_garment, y_garment, 
         X_palette, y_palette_labels, X_harmony, y_harmony) = self.generate_training_data(20000)
        
        print(f"\nGenerated training data:")
        print(f"  • Skin tone samples: {len(X_skin)}")
        print(f"  • Garment samples: {len(X_garment)}")
        print(f"  • Palette samples: {len(X_palette)}")
        print(f"  • Harmony samples: {len(X_harmony)}")
        
        # ===== TASK 1: Train KNN for Skin Tone Classification =====
        print("\n[1/4] Training KNN for Skin Tone Classification...")
        if len(X_skin) > 0:
            y_skin_encoded = self.skin_label_encoder.fit_transform(y_skin)
            X_train, X_test, y_train, y_test = train_test_split(
                X_skin, y_skin_encoded, test_size=0.2, random_state=42
            )
            
            self.knn_skin_classifier.fit(X_train, y_train)
            knn_score = self.knn_skin_classifier.score(X_test, y_test)
            print(f"      ✓ KNN Skin Classifier trained! Accuracy: {knn_score:.2%}")
        
        # ===== TASK 2: Train Decision Tree for Garment Categorization =====
        print("\n[2/4] Training Decision Tree for Garment Categorization...")
        y_garment_encoded = self.garment_label_encoder.fit_transform(y_garment)
        
        X_garment_scaled = self.scaler.fit_transform(X_garment)
        X_train, X_test, y_train, y_test = train_test_split(
            X_garment_scaled, y_garment_encoded, test_size=0.2, random_state=42
        )
        
        self.dt_garment_classifier.fit(X_train, y_train)
        dt_score = self.dt_garment_classifier.score(X_test, y_test)
        print(f"      ✓ Decision Tree trained! Accuracy: {dt_score:.2%}")
        
        # ===== TASK 3: Train Random Forest for Palette Generation =====
        print("\n[3/4] Training Random Forest for Palette Generation...")
        y_palette_encoded = self.palette_label_encoder.fit_transform(y_palette_labels)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_garment_scaled, y_palette_encoded, test_size=0.2, random_state=42
        )
        
        self.rf_palette_generator.fit(X_train, y_train)
        rf_score = self.rf_palette_generator.score(X_test, y_test)
        print(f"      ✓ Random Forest trained! Accuracy: {rf_score:.2%}")
        
        # ===== TASK 4: Train CNN for Harmony Scoring =====
        print("\n[4/4] Training CNN for Color Harmony Scoring...")
        if CNN_AVAILABLE and len(X_harmony) > 0:
            X_train, X_test, y_train, y_test = train_test_split(
                X_harmony, y_harmony, test_size=0.2, random_state=42
            )
            
            self.cnn_harmony_scorer = self.create_cnn_harmony_model(X_harmony.shape[1])
            
            history = self.cnn_harmony_scorer.fit(
                X_train, y_train,
                validation_data=(X_test, y_test),
                epochs=30,
                batch_size=32,
                verbose=0
            )
            
            final_loss = history.history['val_loss'][-1]
            print(f"      ✓ CNN Harmony Scorer trained! Validation loss: {final_loss:.4f}")
        else:
            print("      ⚠ TensorFlow not available or no harmony data")
        
        self.is_trained = True
        
        print("\n" + "="*70)
        print("TRAINING COMPLETE!")
        print("="*70)
        print("\nTask-Specific Model Performance:")
        print(f"  • KNN (Skin Tone):        {knn_score:.2%}" if len(X_skin) > 0 else "  • KNN: No data")
        print(f"  • Decision Tree (Garment): {dt_score:.2%}")
        print(f"  • Random Forest (Palette): {rf_score:.2%}")
        if CNN_AVAILABLE and len(X_harmony) > 0:
            print(f"  • CNN (Harmony):          Loss {final_loss:.4f}")
        print("="*70)
        
        return self
    
    def classify_skin_tone(self, rgb):
        """Task 1: Use KNN to classify skin tone"""
        if not self.is_trained:
            return "Neutral"
        
        features = self.extract_skin_features(rgb).reshape(1, -1)
        prediction = self.knn_skin_classifier.predict(features)[0]
        return self.skin_label_encoder.inverse_transform([prediction])[0]
    
    def categorize_garment(self, rgb):
        """Task 2: Use Decision Tree to categorize garment"""
        if not self.is_trained:
            return "shirt"
        
        features = self.extract_color_features(rgb).reshape(1, -1)
        features_scaled = self.scaler.transform(features)
        prediction = self.dt_garment_classifier.predict(features_scaled)[0]
        return self.garment_label_encoder.inverse_transform([prediction])[0]
    
    def generate_palette(self, rgb, skin_tone='Neutral', garment_type='shirt_m'):
        """Task 3: Use Random Forest to generate garment-aware palette"""
        if not self.is_trained:
            return self._fallback_palette(rgb)
        
        features = self.extract_color_features(rgb).reshape(1, -1)
        features_scaled = self.scaler.transform(features)
        
        # Get scheme prediction from Random Forest
        scheme_pred = self.rf_palette_generator.predict(features_scaled)[0]
        scheme_name = self.palette_label_encoder.inverse_transform([scheme_pred])[0]
        
        # Generate palette based on scheme AND garment type
        palette = self._create_palette_from_scheme(rgb, scheme_name, skin_tone, garment_type)
        
        return palette
    
    def score_and_refine_palette(self, base_rgb, palette):
        """Task 4: Use CNN to score and refine palette"""
        if not CNN_AVAILABLE or self.cnn_harmony_scorer is None:
            return palette
        
        try:
            # Score current palette
            harmony_input = np.concatenate([
                base_rgb / 255.0,
                np.array(palette).flatten() / 255.0
            ]).reshape(1, -1)
            
            score = self.cnn_harmony_scorer.predict(harmony_input, verbose=0)[0][0]
            
            # If score is low, adjust colors
            if score < 0.6:
                palette = self._refine_palette(base_rgb, palette)
            
            return palette
        except:
            return palette
    
    def _create_palette_from_scheme(self, base_rgb, scheme_name, skin_tone, garment_type):
        """Create palette based on color scheme - DIFFERENT for shirts vs pants"""
        r, g, b = base_rgb / 255.0
        base_h, base_s, base_v = colorsys.rgb_to_hsv(r, g, b)
        
        # Check garment type
        is_shirt = 'shirt' in garment_type
        is_pants = 'pants' in garment_type
        is_jacket = 'jacket' in garment_type
        is_skirt = 'skirt' in garment_type
        
        # Determine if it's UPPER body (shirts, jackets) or LOWER body (pants, skirts)
        is_upper = is_shirt or is_jacket or garment_type in ['dress', 'abaya', 'shirt_f', 'shirt_m', 'jacket_f', 'jacket_m']
        is_lower = is_pants or is_skirt or garment_type in ['pants_f', 'pants_m', 'skirt_f']
        
        palette = []
        
        # FOR SHIRT/TOP COLORS (when base is pants) - Suggest SHIRT colors
        if is_lower:
            # Base is pants → need shirt colors
            
            if 'neutral' in scheme_name:
                # For pants, suggest neutral shirts
                palette.append(self._create_color(base_h, 0.1, 0.95))        # Light neutral shirt
                palette.append(self._create_color((base_h + 0.5) % 1.0, 0.4, 0.75))  # Complementary shirt
                palette.append(self._create_color(base_h, 0.2, 0.85))        # Medium shirt
                palette.append(self._create_color(base_h, 0.15, 0.65))       # Darker shirt
                
            elif 'complementary' in scheme_name:
                # Complementary shirts for pants
                palette.append(self._create_color((base_h + 0.5) % 1.0, base_s * 0.9, base_v * 1.1))  # Complementary shirt
                palette.append(self._create_color(base_h, base_s * 0.5, base_v * 1.2))  # Light version of pants
                palette.append(self._create_color((base_h + 0.083) % 1.0, base_s * 0.7, base_v * 1.05))  # Analogous shirt
                palette.append(self._create_color(base_h, 0.15, 0.9))  # Pastel shirt
                
            elif 'analogous' in scheme_name or 'cool' in scheme_name:
                # Analogous shirts for pants
                palette.append(self._create_color(base_h, base_s * 0.8, base_v * 1.1))  # Same color family shirt
                palette.append(self._create_color((base_h + 0.083) % 1.0, base_s * 0.7, base_v * 1.05))  # Adjacent color
                palette.append(self._create_color((base_h - 0.083) % 1.0, base_s * 0.65, base_v * 1.0))  # Other adjacent
                palette.append(self._create_color(base_h, 0.1, 0.95))  # Very light shirt
                
            elif 'earth' in scheme_name:
                # Earth tone shirts for pants
                palette.append(self._create_color(base_h, base_s * 1.05, base_v * 0.95))  # Similar earth tone
                palette.append(self._create_color((base_h + 0.083) % 1.0, base_s * 0.7, base_v * 1.0))  # Lighter earth tone
                palette.append(self._create_color(base_h, 0.15, 0.85))  # Light shirt
                palette.append(self._create_color((base_h + 0.5) % 1.0, 0.4, 0.75))  # Complementary accent
                
            else:  # vibrant_modern
                # Vibrant shirts for pants
                palette.append(self._create_color(base_h, base_s * 1.1, base_v * 1.05))  # Same vibrant
                palette.append(self._create_color((base_h + 0.333) % 1.0, base_s * 0.9, base_v * 1.0))  # Triadic
                palette.append(self._create_color((base_h - 0.333) % 1.0, base_s * 0.85, base_v * 0.95))  # Other triadic
                palette.append(self._create_color(base_h, 0.15, 0.95))  # Pastel version
        
        # FOR PANTS/SKIRT COLORS (when base is shirt) - Suggest PANTS colors
        elif is_upper:
            # Base is shirt → need pants colors
            
            if 'neutral' in scheme_name:
                # For shirts, suggest neutral pants
                palette.append(self._create_color(base_h, 0.15, 0.70))        # Medium neutral pants
                palette.append(self._create_color(base_h, 0.10, 0.40))        # Dark neutral pants
                palette.append(self._create_color((base_h + 0.5) % 1.0, 0.4, 0.75))  # Complementary pants
                palette.append(self._create_color(base_h, 0.05, 0.85))        # Light neutral
                
            elif 'complementary' in scheme_name:
                # Complementary pants for shirts
                palette.append(self._create_color((base_h + 0.5) % 1.0, base_s * 0.7, base_v * 1.05))  # Complementary pants
                palette.append(self._create_color((base_h + 0.083) % 1.0, base_s * 0.6, base_v * 0.95))  # Analogous pants
                palette.append(self._create_color(base_h, 0.2, 0.85))  # Light version for layering
                palette.append(self._create_color(base_h, 0.15, 0.35))  # Dark accent
                
            elif 'analogous' in scheme_name or 'cool' in scheme_name:
                # Analogous pants for shirts
                palette.append(self._create_color((base_h + 0.083) % 1.0, base_s * 0.9, base_v * 0.95))  # Adjacent color pants
                palette.append(self._create_color((base_h - 0.083) % 1.0, base_s * 0.85, base_v * 0.9))  # Other adjacent
                palette.append(self._create_color(base_h, 0.2, 0.5))  # Dark version
                palette.append(self._create_color((base_h + 0.5) % 1.0, 0.3, 0.7))  # Subtle complementary
                
            elif 'earth' in scheme_name:
                # Earth tone pants for shirts
                palette.append(self._create_color((base_h + 0.05) % 1.0, base_s * 0.8, base_v * 0.7))  # Complementary earth
                palette.append(self._create_color((base_h - 0.05) % 1.0, base_s * 0.7, base_v * 0.6))  # Darker earth
                palette.append(self._create_color(base_h, 0.2, 0.85))  # Light neutral
                palette.append(self._create_color(base_h, base_s * 0.4, base_v * 1.2))  # Light accent
                
            else:  # vibrant_modern
                # Vibrant pants for shirts
                palette.append(self._create_color((base_h + 0.333) % 1.0, base_s * 0.9, base_v * 0.95))  # Triadic pants
                palette.append(self._create_color((base_h - 0.333) % 1.0, base_s * 0.85, base_v * 0.9))  # Other triadic
                palette.append(self._create_color(base_h, 0.15, 0.6))  # Muted version
                palette.append(self._create_color(base_h, base_s * 0.5, base_v * 1.3))  # Very light accent
        
        # Adjust for skin tone
        palette = self._adjust_for_skin_tone(palette, skin_tone)
        
        return np.array(palette)
    
    def _create_color(self, h, s, v):
        """Create RGB color from HSV with bounds"""
        s = max(0.05, min(0.85, s))
        v = max(0.25, min(0.95, v))
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return np.array([r*255, g*255, b*255])
    
    def _adjust_for_skin_tone(self, palette, skin_tone):
        """Adjust palette for skin tone - SUBTLE adjustments"""
        adjusted = []
        for rgb in palette:
            r, g, b = rgb / 255.0
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            
            # SUBTLE adjustments - smaller values for natural results
            if skin_tone == 'Warm':
                h = (h - 0.008) % 1.0  # Very small shift (about 3°)
                s = min(0.75, s * 1.04)  # 4% saturation increase max
                v = min(0.85, v * 1.03)  # Slight brightness
            elif skin_tone == 'Cool':
                h = (h + 0.008) % 1.0  # Very small shift
                s = min(0.70, s * 1.02)  # 2% saturation increase
                v = min(0.90, v * 1.02)
            else:  # Neutral
                # Minimal adjustments for neutral skin
                s = min(0.80, s * 1.01)
            
            r, g, b = colorsys.hsv_to_rgb(h, s, v)
            adjusted.append(np.array([r*255, g*255, b*255]))
        
        return np.array(adjusted)
    
    def _refine_palette(self, base_rgb, palette):
        """Refine palette to improve harmony"""
        base_h, base_s, base_v = colorsys.rgb_to_hsv(*base_rgb / 255.0)
        
        refined = []
        for i, color in enumerate(palette):
            h, s, v = colorsys.rgb_to_hsv(*color / 255.0)
            
            # Adjust hue to be more harmonious
            hue_diff = abs(h - base_h)
            if hue_diff > 0.5:
                hue_diff = 1.0 - hue_diff
            
            # If not harmonious, adjust
            if hue_diff < 0.05 or abs(hue_diff - 0.083) < 0.05 or abs(hue_diff - 0.5) < 0.05:
                # Already harmonious
                refined.append(color)
            else:
                # Adjust to nearest harmonic
                if hue_diff < 0.042:
                    h = base_h
                elif hue_diff < 0.125:
                    h = (base_h + 0.083) % 1.0 if h > base_h else (base_h - 0.083) % 1.0
                else:
                    h = (base_h + 0.5) % 1.0
                
                r, g, b = colorsys.hsv_to_rgb(h, s, v)
                refined.append(np.array([r*255, g*255, b*255]))
        
        return np.array(refined)
    
    def _fallback_palette(self, rgb):
        """Simple fallback palette"""
        r, g, b = rgb / 255.0
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        
        palette = [
            self._create_color((h + 0.5) % 1.0, s * 0.9, v * 1.1),
            self._create_color((h + 0.083) % 1.0, s * 0.85, v * 1.05),
            self._create_color(h, s * 0.7, v * 1.15),
            self._create_color((h + 0.25) % 1.0, s * 0.6, v * 0.9)
        ]
        
        return np.array(palette)
    
    def save(self, filepath='enhanced_ai_model.pkl'):
        """Save all trained models"""
        model_data = {
            'knn_skin_classifier': self.knn_skin_classifier,
            'dt_garment_classifier': self.dt_garment_classifier,
            'rf_palette_generator': self.rf_palette_generator,
            'scaler': self.scaler,
            'skin_label_encoder': self.skin_label_encoder,
            'garment_label_encoder': self.garment_label_encoder,
            'palette_label_encoder': self.palette_label_encoder,
            'is_trained': self.is_trained
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        # Save CNN separately if available
        if CNN_AVAILABLE and self.cnn_harmony_scorer:
            cnn_path = filepath.replace('.pkl', '_cnn.h5')
            self.cnn_harmony_scorer.save(cnn_path)
            print(f"✓ CNN model saved to {cnn_path}")
        
        print(f"✓ All models saved to {filepath}")
    
    def load(self, filepath='enhanced_ai_model.pkl'):
        """Load all trained models"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.knn_skin_classifier = model_data['knn_skin_classifier']
        self.dt_garment_classifier = model_data['dt_garment_classifier']
        self.rf_palette_generator = model_data['rf_palette_generator']
        self.scaler = model_data['scaler']
        self.skin_label_encoder = model_data['skin_label_encoder']
        self.garment_label_encoder = model_data['garment_label_encoder']
        self.palette_label_encoder = model_data['palette_label_encoder']
        self.is_trained = model_data['is_trained']
        
        # Load CNN if available
        if CNN_AVAILABLE:
            try:
                cnn_path = filepath.replace('.pkl', '_cnn.h5')
                self.cnn_harmony_scorer = keras.models.load_model(cnn_path)
                print(f"✓ CNN model loaded from {cnn_path}")
            except:
                print("⚠ CNN model not found, harmony scoring disabled")
        
        print(f"✓ All models loaded from {filepath}")
        return self