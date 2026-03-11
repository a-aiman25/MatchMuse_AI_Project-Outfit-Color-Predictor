MatchMuse - AI Outfit Color Predictor
An intelligent fashion recommendation system that uses four specialized ML algorithms to analyze outfit images and suggest personalized color palettes based on skin tone and garment type.

Features
4 ML Models: KNN (skin tone), Decision Tree (garment), Random Forest (palette), CNN (harmony)
Garment-Aware: Different suggestions for shirts vs pants
Live Camera: Capture outfits in real-time
Interactive Avatar: Preview colors on virtual model
Skin Tone Analysis: Upload face photo for automatic detection

Tech Stack
Python, Flask, scikit-learn
OpenCV, NumPy, Pandas
HTML, CSS, JavaScript

How to Run:
# Install dependencies
pip install -r requirement.txt

# Generate datasets & train models
python ai_color_model.py

# Run the app
python app.py

# Open http://localhost:5000

When running ai_color_model.py, CSV datasets are auto-generated in /color_datasets:
skin_tone_dataset.csv (5,000+ samples)
garment_dataset.csv (10,000+ samples)
palette_dataset.csv (15,000+ samples)

Project Purpose:
The goal of MatchMuse is to help users easily choose visually compatible outfit colors that match their skin tone and clothing type, making fashion decisions faster and more personalized using AI technology.
