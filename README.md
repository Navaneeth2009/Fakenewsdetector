# News Credibility Analyzer 🛡️

An AI-powered solution to help students combat misinformation by analyzing articles, assessing credibility, and providing concise, trustworthy summaries.

## Problem Statement

Misinformation spreads quickly through online news and social media, making it hard for students to differentiate between reliable and fake information. This tool provides an AI solution that can:
- **Analyze articles** for signs of misinformation
- **Assess credibility** using multiple indicators
- **Provide concise summaries** of key points
- **Educate users** on how to verify information independently

## Features

### Core Analysis
- 🔍 **AI-Powered Detection**: Machine learning model trained to identify fake vs. real news
- 📊 **Credibility Scoring**: Multi-factor analysis including language patterns, source indicators, and writing style
- 📝 **Article Summarization**: Automatic extraction of key points for quick understanding
- ⚠️ **Risk Assessment**: Clear LOW/MEDIUM/HIGH risk levels with explanations

### Educational Features
- 🎓 **Verification Tips**: Personalized guidance on how to verify specific content
- 📚 **Misinformation Education**: Learn red flags and fact-checking resources
- 🔗 **Fact-Checker Links**: Direct links to trusted fact-checking websites

### Credibility Indicators Detected
- Sensational language (SHOCKING, SECRET, etc.)
- Excessive capitalization and punctuation
- Clickbait patterns
- Lack of credible source references
- Conspiracy language patterns

## Installation

1. Make sure you have Python 3.8+ installed
2. Install dependencies:

```bash
pip install flask scikit-learn pandas numpy nltk joblib
```

3. Run the web application:

```bash
python app.py
```

4. Open your browser to `http://localhost:5000`

## Usage

### Web Interface

1. Paste any news article or headline into the text area
2. Click "Analyze for Misinformation"
3. Review the comprehensive analysis:
   - Risk level banner
   - Article summary with key points
   - Credibility score and AI detection results
   - Warning signs and positive indicators
   - Personalized verification tips

### API Endpoints

#### POST /predict
Analyze an article for misinformation.

```json
{
  "text": "Your article text here..."
}
```

Response includes:
- `prediction`: "FAKE" or "REAL"
- `fake_percentage` / `real_percentage`: AI detection probabilities
- `credibility_score`: 0-100 score based on language analysis
- `summary`: Concise summary of the article
- `key_points`: List of main points
- `risk_level`: "LOW", "MEDIUM", or "HIGH"
- `verification_tips`: Personalized tips for verifying the content

#### GET /educational-tips
Get general tips for identifying misinformation.

### Command Line

```bash
python fake_news_detector.py
```
print(f"Fake probability: {result['fake_percentage']}%")
print(f"Real probability: {result['real_percentage']}%")
```

### Using Pre-trained Model

```python
from fake_news_detector import FakeNewsDetector

detector = FakeNewsDetector()
detector.load_model('fake_news_model')

result = detector.predict("Your news headline here")
```

## Output Format

The `predict()` method returns a dictionary with:

```python
{
    'prediction': 'FAKE' or 'REAL',
    'fake_percentage': float,  # 0-100
    'real_percentage': float,  # 0-100  
    'confidence': float        # Higher value = more confident
}
```

## Training with Custom Dataset

For better accuracy, train with a larger dataset:

```python
import pandas as pd
from fake_news_detector import FakeNewsDetector

# Load your dataset (should have 'text' and 'label' columns)
df = pd.read_csv('your_dataset.csv')

detector = FakeNewsDetector()
detector.train_with_split(
    texts=df['text'].tolist(),
    labels=df['label'].tolist(),  # 1 for fake, 0 for real
    test_size=0.2
)

# Save for later use
detector.save_model('my_trained_model')
```

## Recommended Datasets

For better performance, train on larger datasets:
- [Kaggle Fake News Dataset](https://www.kaggle.com/c/fake-news/data)
- [LIAR Dataset](https://www.cs.ucsb.edu/~william/data/liar_dataset.zip)

## How It Works

1. **Text Preprocessing**: Cleans the text by removing URLs, HTML, punctuation, numbers, and stopwords. Applies stemming.
2. **Feature Extraction**: Uses TF-IDF (Term Frequency-Inverse Document Frequency) to convert text to numerical features.
3. **Classification**: Logistic Regression model predicts the probability of the news being fake.
4. **Output**: Returns percentage probabilities for both fake and real classifications.

## License

MIT License
