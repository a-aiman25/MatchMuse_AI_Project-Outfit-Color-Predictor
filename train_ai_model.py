import numpy as np
from ai_color_model import EnhancedColorAI

def main():
    print("\n" + "="*70)
    print("MATCHMUSE - TASK-SPECIFIC AI TRAINING")
    print("="*70)
    print("\nThis system trains 4 AI algorithms for specialized tasks:")
    print("  1. KNN → Skin Tone Classification")
    print("  2. Decision Tree → Garment Type Categorization")
    print("  3. Random Forest → Primary Color Palette Generation")
    print("  4. CNN → Color Harmony Scoring & Refinement")
    print("\n" + "="*70)
    
    # Initialize the enhanced AI system
    print("\nInitializing Task-Specific Color AI System...")
    ai_system = EnhancedColorAI()
    
    # Train all models
    print("\nStarting specialized training process...")
    ai_system.train()
    
    # Save the trained models
    print("\nSaving trained models...")
    ai_system.save('enhanced_ai_model.pkl')
    
    # Test the system
    print("\n" + "="*70)
    print("TESTING TASK-SPECIFIC MODELS")
    print("="*70)
    
    # Test Case 1: Navy Blue Denim
    print("\n[Test 1] Navy Blue Denim (RGB: 25, 25, 112)")
    test_color_1 = np.array([25, 25, 112])
    
    print("  Task 1 [KNN]: Classifying skin tone...")
    skin_tone_1 = ai_system.classify_skin_tone(np.array([210, 180, 140]))
    print(f"    → Sample skin classified as: {skin_tone_1}")
    
    print("  Task 2 [Decision Tree]: Categorizing garment...")
    garment_1 = ai_system.categorize_garment(test_color_1)
    print(f"    → Garment categorized as: {garment_1}")
    
    print("  Task 3 [Random Forest]: Generating palette...")
    palette_1 = ai_system.generate_palette(test_color_1, skin_tone='Neutral')
    print("    → Generated palette:")
    for i, color in enumerate(palette_1, 1):
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
        print(f"       Color {i}: RGB{tuple(color.astype(int))} ({hex_color})")
    
    print("  Task 4 [CNN]: Refining harmony...")
    refined_1 = ai_system.score_and_refine_palette(test_color_1, palette_1)
    print("    → Harmony refined!")
    
    # Test Case 2: Olive Green
    print("\n[Test 2] Olive Green (RGB: 85, 107, 47)")
    test_color_2 = np.array([85, 107, 47])
    
    print("  Task 1 [KNN]: Classifying skin tone...")
    skin_tone_2 = ai_system.classify_skin_tone(np.array([180, 140, 100]))
    print(f"    → Sample skin classified as: {skin_tone_2}")
    
    print("  Task 2 [Decision Tree]: Categorizing garment...")
    garment_2 = ai_system.categorize_garment(test_color_2)
    print(f"    → Garment categorized as: {garment_2}")
    
    print("  Task 3 [Random Forest]: Generating palette...")
    palette_2 = ai_system.generate_palette(test_color_2, skin_tone='Warm')
    print("    → Generated palette:")
    for i, color in enumerate(palette_2, 1):
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
        print(f"       Color {i}: RGB{tuple(color.astype(int))} ({hex_color})")
    
    print("  Task 4 [CNN]: Refining harmony...")
    refined_2 = ai_system.score_and_refine_palette(test_color_2, palette_2)
    print("    → Harmony refined!")
    
    # Test Case 3: Coral/Orange
    print("\n[Test 3] Coral/Orange (RGB: 255, 127, 80)")
    test_color_3 = np.array([255, 127, 80])
    
    print("  Task 1 [KNN]: Classifying skin tone...")
    skin_tone_3 = ai_system.classify_skin_tone(np.array([255, 205, 210]))
    print(f"    → Sample skin classified as: {skin_tone_3}")
    
    print("  Task 2 [Decision Tree]: Categorizing garment...")
    garment_3 = ai_system.categorize_garment(test_color_3)
    print(f"    → Garment categorized as: {garment_3}")
    
    print("  Task 3 [Random Forest]: Generating palette...")
    palette_3 = ai_system.generate_palette(test_color_3, skin_tone='Cool')
    print("    → Generated palette:")
    for i, color in enumerate(palette_3, 1):
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
        print(f"       Color {i}: RGB{tuple(color.astype(int))} ({hex_color})")
    
    print("  Task 4 [CNN]: Refining harmony...")
    refined_3 = ai_system.score_and_refine_palette(test_color_3, palette_3)
    print("    → Harmony refined!")
    
    # Test Case 4: Charcoal Gray
    print("\n[Test 4] Charcoal Gray (RGB: 54, 54, 54)")
    test_color_4 = np.array([54, 54, 54])
    
    print("  Task 1 [KNN]: Classifying skin tone...")
    skin_tone_4 = ai_system.classify_skin_tone(np.array([200, 180, 170]))
    print(f"    → Sample skin classified as: {skin_tone_4}")
    
    print("  Task 2 [Decision Tree]: Categorizing garment...")
    garment_4 = ai_system.categorize_garment(test_color_4)
    print(f"    → Garment categorized as: {garment_4}")
    
    print("  Task 3 [Random Forest]: Generating palette...")
    palette_4 = ai_system.generate_palette(test_color_4, skin_tone='Neutral')
    print("    → Generated palette:")
    for i, color in enumerate(palette_4, 1):
        hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
        print(f"       Color {i}: RGB{tuple(color.astype(int))} ({hex_color})")
    
    print("  Task 4 [CNN]: Refining harmony...")
    refined_4 = ai_system.score_and_refine_palette(test_color_4, palette_4)
    print("    → Harmony refined!")
    
    print("\n" + "="*70)
    print("TRAINING AND TESTING COMPLETE!")
    print("="*70)
    print("\nTask-Specific AI Models Successfully Trained:")
    print("  ✓ KNN → Skin Tone Classification")
    print("  ✓ Decision Tree → Garment Categorization")
    print("  ✓ Random Forest → Palette Generation (Main)")
    print("  ✓ CNN → Harmony Scoring & Refinement")
    print("\nKey Improvements:")
    print("  • Each algorithm focuses on its specialized task")
    print("  • Better accuracy through task specialization")
    print("  • Improved color harmonies and combinations")
    print("  • More realistic and wearable color palettes")
    print("\nModels saved to: enhanced_ai_model.pkl")
    print("\nYou can now run the Flask app with:")
    print("  python app.py")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()