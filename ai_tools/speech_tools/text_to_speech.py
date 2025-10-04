"""
Text-to-Speech Tool
Converts text to speech using Google Text-to-Speech
"""
from gtts import gTTS
import base64
import io
from flask import Flask, request, jsonify, render_template_string, send_file

app = Flask(__name__)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Text-to-Speech Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: 0 auto; }
        .input-area { margin: 20px 0; }
        textarea { width: 100%; height: 150px; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }
        .controls { margin: 20px 0; }
        select, input { padding: 8px; margin: 5px; border: 1px solid #ccc; border-radius: 3px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #0056b3; }
        .audio-player { margin: 20px 0; }
        .error { color: red; }
        .success { color: green; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Text-to-Speech Tool</h1>
        <p>Enter text to convert to speech</p>
        
        <form method="post">
            <div class="input-area">
                <textarea name="text" placeholder="Enter text to convert to speech..." required>{{ text or '' }}</textarea>
            </div>
            
            <div class="controls">
                <label>Language:</label>
                <select name="language">
                    <option value="en" {{ 'selected' if language == 'en' else '' }}>English</option>
                    <option value="es" {{ 'selected' if language == 'es' else '' }}>Spanish</option>
                    <option value="fr" {{ 'selected' if language == 'fr' else '' }}>French</option>
                    <option value="de" {{ 'selected' if language == 'de' else '' }}>German</option>
                    <option value="it" {{ 'selected' if language == 'it' else '' }}>Italian</option>
                    <option value="pt" {{ 'selected' if language == 'pt' else '' }}>Portuguese</option>
                    <option value="ru" {{ 'selected' if language == 'ru' else '' }}>Russian</option>
                    <option value="ja" {{ 'selected' if language == 'ja' else '' }}>Japanese</option>
                    <option value="ko" {{ 'selected' if language == 'ko' else '' }}>Korean</option>
                    <option value="zh" {{ 'selected' if language == 'zh' else '' }}>Chinese</option>
                </select>
                
                <label>Speed:</label>
                <input type="range" name="speed" min="0.5" max="2" step="0.1" value="{{ speed or 1 }}" oninput="this.nextElementSibling.textContent = this.value + 'x'">
                <span>{{ speed or 1 }}x</span>
            </div>
            
            <button type="submit">Generate Speech</button>
        </form>
        
        {% if audio_file %}
        <div class="audio-player">
            <h3>Generated Audio:</h3>
            <audio controls>
                <source src="{{ audio_file }}" type="audio/mpeg">
                Your browser does not support the audio element.
            </audio>
            <br><br>
            <a href="{{ audio_file }}" download="speech.mp3">
                <button>Download Audio</button>
            </a>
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
def text_to_speech():
    text = request.form.get('text', '').strip()
    language = request.form.get('language', 'en')
    speed = float(request.form.get('speed', 1))
    
    if not text:
        return render_template_string(HTML_TEMPLATE, error="Please enter text to convert")
    
    try:
        # Generate speech
        tts = gTTS(text=text, lang=language, slow=False)
        
        # Save to temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
            tts.save(temp_file.name)
            temp_filename = temp_file.name
        
        # Move to static directory for serving
        import shutil
        import os
        static_dir = 'static'
        if not os.path.exists(static_dir):
            os.makedirs(static_dir)
        
        final_path = os.path.join(static_dir, 'speech.mp3')
        shutil.move(temp_filename, final_path)
        
        return render_template_string(HTML_TEMPLATE, 
                                   text=text, 
                                   language=language, 
                                   speed=speed,
                                   audio_file='/static/speech.mp3')
        
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, 
                                   text=text, 
                                   language=language, 
                                   speed=speed,
                                   error=f"Error generating speech: {e}")

@app.route('/static/<filename>')
def serve_audio(filename):
    """Serve generated audio files"""
    from flask import send_from_directory
    return send_from_directory('static', filename)

@app.route('/api/text-to-speech', methods=['POST'])
def api_text_to_speech():
    """API endpoint for text-to-speech"""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "No text provided"}), 400
    
    text = data['text']
    language = data.get('language', 'en')
    
    try:
        tts = gTTS(text=text, lang=language, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        encoded_audio = base64.b64encode(audio_buffer.read()).decode('utf-8')
        
        return jsonify({
            "audio_base64": encoded_audio,
            "text": text,
            "language": language
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Text-to-Speech Tool starting...")
    print("Access at: http://localhost:5002")
    app.run(debug=True, port=5002)
