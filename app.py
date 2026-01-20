"""
Fake News Detector & Credibility Analyzer Web Application
An AI solution to help students analyze articles, assess credibility,
and get concise, trustworthy summaries to combat misinformation.
"""

from flask import Flask, render_template, request, jsonify
from fake_news_detector import FakeNewsDetector, create_sample_dataset

app = Flask(__name__)

# Initialize and train the detector
print("Initializing Fake News Detector & Credibility Analyzer...")
detector = FakeNewsDetector()
texts, labels = create_sample_dataset()
detector.train(texts, labels)
print("Model ready! Students can now analyze news articles.")


@app.route('/')
def home():
    """Render the main page."""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """
    API endpoint for comprehensive article analysis.
    Returns: prediction, credibility analysis, summary, and verification tips.
    """
    try:
        data = request.get_json()
        news_text = data.get('text', '').strip()
        
        if not news_text:
            return jsonify({
                'error': 'Please provide a news article or headline to analyze.'
            }), 400
        
        if len(news_text) < 10:
            return jsonify({
                'error': 'Please provide more text for accurate analysis (at least a complete sentence).'
            }), 400
        
        result = detector.predict(news_text)
        
        return jsonify({
            'success': True,
            # Basic prediction
            'prediction': result['prediction'],
            'fake_percentage': result['fake_percentage'],
            'real_percentage': result['real_percentage'],
            'confidence': result['confidence'],
            # Credibility analysis
            'credibility_score': result['credibility_score'],
            'credibility_analysis': result['credibility_analysis'],
            # Summary
            'summary': result['summary'],
            'key_points': result['key_points'],
            # Risk assessment
            'risk_level': result['risk_level'],
            'risk_message': result['risk_message'],
            'combined_reliability': result['combined_reliability'],
            # Educational content
            'verification_tips': result['verification_tips']
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500


@app.route('/educational-tips')
def educational_tips():
    """Return general tips for identifying misinformation."""
    tips = {
        'quick_checks': [
            'Check the source - Is it a known, reputable news outlet?',
            'Read beyond the headline - Headlines can be misleading',
            'Check the date - Old news is sometimes reshared as current',
            'Verify the author - Real journalists have verifiable backgrounds',
            'Check supporting sources - Credible stories cite their sources'
        ],
        'red_flags': [
            'Excessive use of CAPS and exclamation marks!!!',
            'Emotional language designed to provoke outrage or fear',
            'Claims of exclusive or secret information',
            'No author or vague attribution ("experts say")',
            'Request to share before it gets deleted'
        ],
        'fact_checking_sites': [
            {'name': 'Snopes', 'url': 'https://www.snopes.com'},
            {'name': 'FactCheck.org', 'url': 'https://www.factcheck.org'},
            {'name': 'PolitiFact', 'url': 'https://www.politifact.com'},
            {'name': 'Reuters Fact Check', 'url': 'https://www.reuters.com/fact-check'},
            {'name': 'AP Fact Check', 'url': 'https://apnews.com/hub/ap-fact-check'}
        ]
    }
    return jsonify(tips)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
