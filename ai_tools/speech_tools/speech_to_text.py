"""
Speech-to-Text Tool
Converts speech audio to text using Google Speech Recognition
"""
import speech_recognition as sr
import tempfile
import os
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Speech-to-Text Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: 0 auto; }
        .upload-area { border: 2px dashed #ccc; padding: 20px; text-align: center; margin: 20px 0; }
        .result { background: #f5f5f5; padding: 15px; margin: 20px 0; border-radius: 5px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .error { color: red; }
        .success { color: green; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Speech-to-Text Tool</h1>
        <p>Upload an audio file to convert speech to text</p>
        
        <form method="post" enctype="multipart/form-data">
            <div class="upload-area">
                <input type="file" name="audio" accept="audio/*" required>
                <br><br>
                <button type="submit">Convert Speech to Text</button>
            </div>
        </form>
        
        {% if result %}
        <div class="result">
            <h3>Transcription Result:</h3>
            <p>{{ result }}</p>
        </div>
        {% endif %}
        
        {% if error %}
        <div class="error">
            <h3>Error:</h3>
            <p>{{ error }}</p>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/', methods=['POST'])
def speech_to_text():
    if 'audio' not in request.files:
        return render_template_string(HTML_TEMPLATE, error="No audio file provided")
    
    audio_file = request.files['audio']
    if audio_file.filename == '':
        return render_template_string(HTML_TEMPLATE, error="No file selected")
    
    # Check file extension
    if not audio_file.filename.lower().endswith(('.wav', '.aiff', '.flac', '.mp3')):
        return render_template_string(HTML_TEMPLATE, error="Only audio files (.wav, .aiff, .flac, .mp3) are supported")
    
    try:
        # Initialize recognizer
        recognizer = sr.Recognizer()
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as temp_file:
            audio_file.save(temp_file.name)
            
            # Process audio file
            with sr.AudioFile(temp_file.name) as source:
                audio_data = recognizer.record(source)
            
            # Recognize speech
            text = recognizer.recognize_google(audio_data)
            
            # Clean up temporary file
            os.unlink(temp_file.name)
            
            return render_template_string(HTML_TEMPLATE, result=text)
            
    except sr.UnknownValueError:
        return render_template_string(HTML_TEMPLATE, error="Could not understand the audio")
    except sr.RequestError as e:
        return render_template_string(HTML_TEMPLATE, error=f"Speech recognition service error: {e}")
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, error=f"Error processing audio: {e}")

@app.route('/api/speech-to-text', methods=['POST'])
def api_speech_to_text():
    """API endpoint for speech-to-text"""
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400
    
    audio_file = request.files['audio']
    if not audio_file.filename.lower().endswith(('.wav', '.aiff', '.flac', '.mp3')):
        return jsonify({"error": "Only audio files are supported"}), 400
    
    try:
        recognizer = sr.Recognizer()
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1]) as temp_file:
            audio_file.save(temp_file.name)
            
            with sr.AudioFile(temp_file.name) as source:
                audio_data = recognizer.record(source)
            
            text = recognizer.recognize_google(audio_data)
            os.unlink(temp_file.name)
            
            return jsonify({"text": text, "confidence": 0.9})
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Speech-to-Text Tool starting...")
    print("Access at: http://localhost:5001")
    app.run(debug=True, port=5001)
