"""
Video Subtitle Tool
Generates subtitles for videos using OpenAI Whisper
"""
from flask import Flask, request, jsonify, render_template_string, send_from_directory
import whisper
import tempfile
import os
from moviepy.editor import VideoFileClip
import json

app = Flask(__name__)

# Load Whisper model
@lru_cache(maxsize=1)
def get_whisper_model():
    return whisper.load_model("base")

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Video Subtitle Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 1000px; margin: 0 auto; }
        .upload-area { border: 2px dashed #ccc; padding: 40px; text-align: center; margin: 20px 0; border-radius: 10px; }
        .upload-area:hover { border-color: #007bff; background: #f8f9fa; }
        .video-preview { max-width: 100%; margin: 20px 0; border-radius: 10px; }
        .subtitle-display { background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 10px; max-height: 400px; overflow-y: auto; }
        .subtitle-item { margin: 10px 0; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #007bff; }
        .subtitle-time { color: #666; font-size: 0.9em; }
        .subtitle-text { margin-top: 5px; }
        .controls { margin: 20px 0; }
        button { background: #007bff; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #0056b3; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .error { color: red; background: #ffe6e6; padding: 15px; border-radius: 5px; }
        .success { color: green; }
        .loading { color: #007bff; font-style: italic; }
        .progress { width: 100%; height: 20px; background: #f0f0f0; border-radius: 10px; overflow: hidden; }
        .progress-bar { height: 100%; background: #007bff; transition: width 0.3s; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Video Subtitle Tool</h1>
        <p>Upload a video to generate subtitles using AI</p>
        
        <form method="post" enctype="multipart/form-data">
            <div class="upload-area">
                <input type="file" name="video" accept="video/*" required onchange="previewVideo(this)">
                <br><br>
                <p>Choose a video file to generate subtitles</p>
                <button type="submit" id="generateBtn" disabled>Generate Subtitles</button>
            </div>
        </form>
        
        <div id="videoPreview" style="display: none;">
            <h3>Video Preview:</h3>
            <video id="previewVideo" class="video-preview" controls>
                <source src="" type="video/mp4">
                Your browser does not support the video tag.
            </video>
        </div>
        
        {% if subtitles %}
        <div class="subtitle-display">
            <h3>Generated Subtitles:</h3>
            <div id="subtitleList">
                {% for subtitle in subtitles %}
                <div class="subtitle-item">
                    <div class="subtitle-time">{{ subtitle.start }}s - {{ subtitle.end }}s</div>
                    <div class="subtitle-text">{{ subtitle.text }}</div>
                </div>
                {% endfor %}
            </div>
            <br>
            <button onclick="downloadSubtitles()">Download Subtitles (SRT)</button>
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
        function previewVideo(input) {
            if (input.files && input.files[0]) {
                const video = document.getElementById('previewVideo');
                const source = video.querySelector('source');
                const url = URL.createObjectURL(input.files[0]);
                source.src = url;
                video.load();
                document.getElementById('videoPreview').style.display = 'block';
                document.getElementById('generateBtn').disabled = false;
            }
        }
        
        function downloadSubtitles() {
            const subtitles = {{ subtitles | tojson }};
            let srtContent = '';
            
            subtitles.forEach((subtitle, index) => {
                srtContent += (index + 1) + '\\n';
                srtContent += formatTime(subtitle.start) + ' --> ' + formatTime(subtitle.end) + '\\n';
                srtContent += subtitle.text + '\\n\\n';
            });
            
            const blob = new Blob([srtContent], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'subtitles.srt';
            a.click();
            URL.revokeObjectURL(url);
        }
        
        function formatTime(seconds) {
            const hours = Math.floor(seconds / 3600);
            const minutes = Math.floor((seconds % 3600) / 60);
            const secs = Math.floor(seconds % 60);
            const ms = Math.floor((seconds % 1) * 1000);
            return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')},${ms.toString().padStart(3, '0')}`;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/', methods=['POST'])
def generate_subtitles():
    if 'video' not in request.files:
        return render_template_string(HTML_TEMPLATE, error="No video file provided")
    
    video_file = request.files['video']
    if video_file.filename == '':
        return render_template_string(HTML_TEMPLATE, error="No file selected")
    
    # Check file extension
    if not video_file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.webm')):
        return render_template_string(HTML_TEMPLATE, error="Only video files (.mp4, .avi, .mov, .mkv, .webm) are supported")
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(video_file.filename)[1]) as temp_file:
            video_file.save(temp_file.name)
            temp_video_path = temp_file.name
        
        # Extract audio from video
        video = VideoFileClip(temp_video_path)
        audio_path = temp_video_path.replace(os.path.splitext(temp_video_path)[1], '.wav')
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        
        # Transcribe using Whisper
        model = get_whisper_model()
        result = model.transcribe(audio_path)
        
        # Format subtitles
        subtitles = []
        for segment in result["segments"]:
            subtitles.append({
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"].strip()
            })
        
        # Clean up
        video.close()
        os.unlink(temp_video_path)
        os.unlink(audio_path)
        
        return render_template_string(HTML_TEMPLATE, subtitles=subtitles)
        
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, error=f"Error processing video: {e}")

@app.route('/api/video-subtitles', methods=['POST'])
def api_video_subtitles():
    """API endpoint for video subtitles"""
    if 'video' not in request.files:
        return jsonify({"error": "No video file provided"}), 400
    
    video_file = request.files['video']
    if not video_file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.webm')):
        return jsonify({"error": "Only video files are supported"}), 400
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(video_file.filename)[1]) as temp_file:
            video_file.save(temp_file.name)
            temp_video_path = temp_file.name
        
        video = VideoFileClip(temp_video_path)
        audio_path = temp_video_path.replace(os.path.splitext(temp_video_path)[1], '.wav')
        video.audio.write_audiofile(audio_path, verbose=False, logger=None)
        
        model = get_whisper_model()
        result = model.transcribe(audio_path)
        
        subtitles = []
        for segment in result["segments"]:
            subtitles.append({
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"].strip(),
                "confidence": 1 - segment.get("no_speech_prob", 0.1)
            })
        
        video.close()
        os.unlink(temp_video_path)
        os.unlink(audio_path)
        
        return jsonify({
            "subtitles": subtitles,
            "full_text": result["text"],
            "language": result.get("language", "en"),
            "duration": result.get("duration", 0)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Video Subtitle Tool starting...")
    print("Access at: http://localhost:5004")
    app.run(debug=True, port=5004)
