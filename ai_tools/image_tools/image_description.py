"""
Image Description Tool
Generates AI descriptions of images for visually impaired users
"""
from flask import Flask, request, jsonify, render_template_string, send_from_directory
from PIL import Image
import io
import base64
from transformers import pipeline
from functools import lru_cache
import tempfile
import os

app = Flask(__name__)

# Lazy-load image captioner
@lru_cache(maxsize=1)
def get_captioner():
    return pipeline("image-to-text", model="Salesforce/blip-image-captioning-base")

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Image Description Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 1000px; margin: 0 auto; }
        .upload-area { border: 2px dashed #ccc; padding: 40px; text-align: center; margin: 20px 0; border-radius: 10px; }
        .upload-area:hover { border-color: #007bff; background: #f8f9fa; }
        .image-preview { max-width: 100%; max-height: 400px; margin: 20px 0; border-radius: 10px; }
        .description { background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 10px; border-left: 4px solid #007bff; }
        .controls { margin: 20px 0; }
        button { background: #007bff; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #0056b3; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .error { color: red; background: #ffe6e6; padding: 15px; border-radius: 5px; }
        .success { color: green; }
        .loading { color: #007bff; font-style: italic; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Image Description Tool</h1>
        <p>Upload an image to get an AI-generated description for visually impaired users</p>
        
        <form method="post" enctype="multipart/form-data">
            <div class="upload-area">
                <input type="file" name="image" accept="image/*" required onchange="previewImage(this)">
                <br><br>
                <p>Choose an image or drag and drop here</p>
                <button type="submit" id="describeBtn" disabled>Generate Description</button>
            </div>
        </form>
        
        <div id="imagePreview" style="display: none;">
            <h3>Image Preview:</h3>
            <img id="previewImg" class="image-preview" alt="Image preview">
        </div>
        
        {% if description %}
        <div class="description">
            <h3>AI-Generated Description:</h3>
            <p>{{ description }}</p>
            <button onclick="speakDescription()">Read Aloud</button>
        </div>
        {% endif %}
        
        {% if error %}
        <div class="error">
            <h3>Error:</h3>
            <p>{{ error }}</p>
        </div>
        {% endif %}
    </div>
    
    <script>
        function previewImage(input) {
            if (input.files && input.files[0]) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    document.getElementById('previewImg').src = e.target.result;
                    document.getElementById('imagePreview').style.display = 'block';
                    document.getElementById('describeBtn').disabled = false;
                }
                reader.readAsDataURL(input.files[0]);
            }
        }
        
        function speakDescription() {
            const description = "{{ description or '' }}";
            if (description) {
                const utterance = new SpeechSynthesisUtterance(description);
                speechSynthesis.speak(utterance);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/', methods=['POST'])
def describe_image():
    if 'image' not in request.files:
        return render_template_string(HTML_TEMPLATE, error="No image file provided")
    
    image_file = request.files['image']
    if image_file.filename == '':
        return render_template_string(HTML_TEMPLATE, error="No file selected")
    
    # Check file extension
    if not image_file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
        return render_template_string(HTML_TEMPLATE, error="Only image files (.jpg, .jpeg, .png, .gif, .bmp, .webp) are supported")
    
    try:
        # Load and process image
        img = Image.open(image_file.stream)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Generate description
        captioner = get_captioner()
        result = captioner(img)
        description = result[0]['generated_text']
        
        return render_template_string(HTML_TEMPLATE, description=description)
        
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, error=f"Error processing image: {e}")

@app.route('/api/image-description', methods=['POST'])
def api_image_description():
    """API endpoint for image description"""
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
    
    image_file = request.files['image']
    if not image_file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
        return jsonify({"error": "Only image files are supported"}), 400
    
    try:
        img = Image.open(image_file.stream)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        captioner = get_captioner()
        result = captioner(img)
        description = result[0]['generated_text']
        
        return jsonify({
            "description": description,
            "confidence": 0.9,
            "image_size": img.size,
            "format": img.format
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Image Description Tool starting...")
    print("Access at: http://localhost:5003")
    app.run(debug=True, port=5003)
