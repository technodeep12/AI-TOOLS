"""
Text Processing Tool
Various text processing utilities for accessibility
"""
from flask import Flask, request, jsonify, render_template_string
import re
import json

app = Flask(__name__)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Text Processing Tool</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 1000px; margin: 0 auto; }
        .input-area { margin: 20px 0; }
        textarea { width: 100%; height: 200px; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }
        .controls { margin: 20px 0; }
        .control-group { margin: 15px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #0056b3; }
        .result { background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 10px; }
        .error { color: red; background: #ffe6e6; padding: 15px; border-radius: 5px; }
        .success { color: green; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }
        .stat-card { background: white; padding: 15px; border-radius: 5px; border-left: 4px solid #007bff; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Text Processing Tool</h1>
        <p>Various text processing utilities for accessibility and readability</p>
        
        <form method="post">
            <div class="input-area">
                <textarea name="text" placeholder="Enter text to process..." required>{{ text or '' }}</textarea>
            </div>
            
            <div class="controls">
                <div class="control-group">
                    <h3>Text Analysis</h3>
                    <button type="submit" name="action" value="analyze">Analyze Text</button>
                    <button type="submit" name="action" value="readability">Check Readability</button>
                </div>
                
                <div class="control-group">
                    <h3>Text Formatting</h3>
                    <button type="submit" name="action" value="format">Format Text</button>
                    <button type="submit" name="action" value="summarize">Summarize</button>
                </div>
                
                <div class="control-group">
                    <h3>Accessibility</h3>
                    <button type="submit" name="action" value="alt_text">Generate Alt Text</button>
                    <button type="submit" name="action" value="simplify">Simplify Language</button>
                </div>
            </div>
        </form>
        
        {% if result %}
        <div class="result">
            <h3>Result:</h3>
            <div>{{ result | safe }}</div>
        </div>
        {% endif %}
        
        {% if stats %}
        <div class="stats">
            {% for stat in stats %}
            <div class="stat-card">
                <strong>{{ stat.name }}</strong><br>
                {{ stat.value }}
            </div>
            {% endfor %}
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

def analyze_text(text):
    """Analyze text and return statistics"""
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # Calculate readability score (simplified Flesch Reading Ease)
    avg_words_per_sentence = len(words) / len(sentences) if sentences else 0
    avg_syllables_per_word = sum(count_syllables(word) for word in words) / len(words) if words else 0
    
    flesch_score = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
    
    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "character_count": len(text),
        "avg_words_per_sentence": round(avg_words_per_sentence, 2),
        "flesch_score": round(flesch_score, 2),
        "reading_level": get_reading_level(flesch_score)
    }

def count_syllables(word):
    """Count syllables in a word (approximation)"""
    word = word.lower()
    vowels = "aeiouy"
    syllable_count = 0
    prev_was_vowel = False
    
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_was_vowel:
            syllable_count += 1
        prev_was_vowel = is_vowel
    
    if word.endswith('e'):
        syllable_count -= 1
    
    return max(1, syllable_count)

def get_reading_level(flesch_score):
    """Determine reading level based on Flesch score"""
    if flesch_score >= 90:
        return "Very Easy (5th grade)"
    elif flesch_score >= 80:
        return "Easy (6th grade)"
    elif flesch_score >= 70:
        return "Fairly Easy (7th grade)"
    elif flesch_score >= 60:
        return "Standard (8th-9th grade)"
    elif flesch_score >= 50:
        return "Fairly Difficult (10th-12th grade)"
    elif flesch_score >= 30:
        return "Difficult (College level)"
    else:
        return "Very Difficult (Graduate level)"

def format_text(text):
    """Format text for better readability"""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Capitalize sentences
    sentences = re.split(r'([.!?])', text)
    formatted_sentences = []
    
    for i, part in enumerate(sentences):
        if i % 2 == 0:  # Text part
            if part.strip():
                formatted_sentences.append(part.strip().capitalize())
        else:  # Punctuation
            formatted_sentences.append(part)
    
    return ''.join(formatted_sentences)

def summarize_text(text, max_sentences=3):
    """Simple text summarization"""
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # Simple summarization: take first few sentences
    summary_sentences = sentences[:max_sentences]
    return '. '.join(summary_sentences) + '.'

def generate_alt_text(text):
    """Generate alt text suggestions for images based on text content"""
    # This is a simplified version - in practice, you'd use AI models
    keywords = re.findall(r'\b[A-Z][a-z]+\b', text)
    unique_keywords = list(set(keywords))[:5]
    
    return f"Image showing: {', '.join(unique_keywords)}"

def simplify_language(text):
    """Simplify complex language"""
    # Simple replacements for common complex words
    replacements = {
        'utilize': 'use',
        'facilitate': 'help',
        'implement': 'put in place',
        'comprehensive': 'complete',
        'substantial': 'large',
        'consequently': 'so',
        'furthermore': 'also',
        'nevertheless': 'but',
        'consequently': 'so'
    }
    
    simplified = text
    for complex_word, simple_word in replacements.items():
        simplified = re.sub(r'\b' + complex_word + r'\b', simple_word, simplified, flags=re.IGNORECASE)
    
    return simplified

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/', methods=['POST'])
def process_text():
    text = request.form.get('text', '').strip()
    action = request.form.get('action', '')
    
    if not text:
        return render_template_string(HTML_TEMPLATE, error="Please enter text to process")
    
    try:
        if action == 'analyze':
            stats = analyze_text(text)
            stats_list = [
                {"name": "Word Count", "value": stats["word_count"]},
                {"name": "Sentence Count", "value": stats["sentence_count"]},
                {"name": "Character Count", "value": stats["character_count"]},
                {"name": "Avg Words/Sentence", "value": stats["avg_words_per_sentence"]},
                {"name": "Flesch Score", "value": stats["flesch_score"]},
                {"name": "Reading Level", "value": stats["reading_level"]}
            ]
            return render_template_string(HTML_TEMPLATE, text=text, stats=stats_list)
        
        elif action == 'readability':
            stats = analyze_text(text)
            result = f"""
            <h4>Readability Analysis</h4>
            <p><strong>Reading Level:</strong> {stats['reading_level']}</p>
            <p><strong>Flesch Score:</strong> {stats['flesch_score']} (0-100, higher is easier)</p>
            <p><strong>Average Words per Sentence:</strong> {stats['avg_words_per_sentence']}</p>
            """
            return render_template_string(HTML_TEMPLATE, text=text, result=result)
        
        elif action == 'format':
            formatted = format_text(text)
            return render_template_string(HTML_TEMPLATE, text=formatted, result=f"<h4>Formatted Text:</h4><p>{formatted}</p>")
        
        elif action == 'summarize':
            summary = summarize_text(text)
            return render_template_string(HTML_TEMPLATE, text=text, result=f"<h4>Summary:</h4><p>{summary}</p>")
        
        elif action == 'alt_text':
            alt_text = generate_alt_text(text)
            return render_template_string(HTML_TEMPLATE, text=text, result=f"<h4>Suggested Alt Text:</h4><p>{alt_text}</p>")
        
        elif action == 'simplify':
            simplified = simplify_language(text)
            return render_template_string(HTML_TEMPLATE, text=simplified, result=f"<h4>Simplified Text:</h4><p>{simplified}</p>")
        
        else:
            return render_template_string(HTML_TEMPLATE, text=text, error="Invalid action")
            
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, text=text, error=f"Error processing text: {e}")

@app.route('/api/text-analysis', methods=['POST'])
def api_text_analysis():
    """API endpoint for text analysis"""
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "No text provided"}), 400
    
    text = data['text']
    try:
        stats = analyze_text(text)
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Text Processing Tool starting...")
    print("Access at: http://localhost:5005")
    app.run(debug=True, port=5005)
