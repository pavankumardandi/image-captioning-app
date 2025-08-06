from flask import Flask, request, render_template, jsonify
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import torch
import os

app = Flask(__name__)

# Load the pre-trained model and processor from Hugging Face
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

# Check if a GPU is available and move the model to it
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

@app.route('/')
def home():
    """Renders the home page with the image upload form."""
    return render_template('index.html')

@app.route('/caption', methods=['POST'])
def caption_image():
    """Handles the image upload and returns a caption."""
    try:
        # Check if an image file was submitted
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided.'}), 400

        image_file = request.files['image']
        
        # Check if the file is empty
        if image_file.filename == '':
            return jsonify({'error': 'No selected file.'}), 400

        # Read the image file and convert it to a PIL Image object
        raw_image = Image.open(image_file.stream).convert('RGB')

        # Generate a caption using the BLIP model
        # The processor prepares the image for the model
        inputs = processor(images=raw_image, return_tensors="pt").to(device)
        
        # The model generates the caption based on the image features
        output = model.generate(**inputs)
        
        # Decode the output to a human-readable string
        caption = processor.decode(output[0], skip_special_tokens=True)

        return jsonify({'caption': caption})

    except Exception as e:
        print(f"An error occurred: {e}")
        return jsonify({'error': f'An unexpected error occurred: {e}'}), 500

if __name__ == '__main__':
    # You can change the port if needed
    app.run(debug=True, host='0.0.0.0', port=5000)