"""
Fake News Detector
A machine learning model that predicts the probability of news being fake or real.
"""

import re
import string
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import os

# Download required NLTK data
nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

# Credibility indicators
SENSATIONAL_WORDS = [
    'shocking', 'unbelievable', 'secret', 'conspiracy', "they don't want you to know",
    'miracle', 'breakthrough', 'exclusive', 'urgent', 'alert', 'warning', 'exposed',
    'banned', 'hidden', 'coverup', 'bombshell', 'jaw-dropping', 'mind-blowing',
    "you won't believe", 'doctors hate', 'one weird trick', 'government hiding'
]

CREDIBLE_INDICATORS = [
    'according to', 'research shows', 'study finds', 'experts say', 'data indicates',
    'scientists report', 'evidence suggests', 'analysis reveals', 'survey shows',
    'statistics show', 'peer-reviewed', 'published in', 'university', 'institution'
]

UNRELIABLE_PATTERNS = [
    r'100%\s*(true|real|fact|proven)',
    r"(big pharma|mainstream media|they)\s*(don't want|hiding|covering)",
    r'wake up\s*(sheeple|people)',
    r'exposed!*',
    r'share before.*deleted',
]


class FakeNewsDetector:
    """A class to detect fake news using machine learning."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
        self.model = LogisticRegression(max_iter=1000, random_state=42)
        self.stemmer = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))
        self.is_trained = False
        
    def preprocess_text(self, text):
        """Clean and preprocess the text."""
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)
        
        # Remove HTML tags
        text = re.sub(r'<.*?>', '', text)
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Remove numbers
        text = re.sub(r'\d+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove stopwords and apply stemming
        words = text.split()
        words = [self.stemmer.stem(word) for word in words if word not in self.stop_words]
        
        return ' '.join(words)
    
    def train(self, texts, labels):
        """
        Train the model on the provided data.
        
        Args:
            texts: List of news texts
            labels: List of labels (1 for fake, 0 for real)
        """
        print("Preprocessing texts...")
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        print("Vectorizing texts...")
        X = self.vectorizer.fit_transform(processed_texts)
        
        print("Training model...")
        self.model.fit(X, labels)
        self.is_trained = True
        print("Training complete!")
        
    def train_with_split(self, texts, labels, test_size=0.2):
        """
        Train the model and evaluate on a test set.
        
        Args:
            texts: List of news texts
            labels: List of labels (1 for fake, 0 for real)
            test_size: Proportion of data to use for testing
        
        Returns:
            dict: Training metrics including accuracy and classification report
        """
        print("Preprocessing texts...")
        processed_texts = [self.preprocess_text(text) for text in texts]
        
        # Split data
        X_train_text, X_test_text, y_train, y_test = train_test_split(
            processed_texts, labels, test_size=test_size, random_state=42
        )
        
        print("Vectorizing texts...")
        X_train = self.vectorizer.fit_transform(X_train_text)
        X_test = self.vectorizer.transform(X_test_text)
        
        print("Training model...")
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred, target_names=['Real', 'Fake'])
        
        print(f"\nModel Accuracy: {accuracy:.2%}")
        print("\nClassification Report:")
        print(report)
        
        return {
            'accuracy': accuracy,
            'classification_report': report
        }
    
    def analyze_credibility(self, text):
        """
        Analyze various credibility indicators in the text.
        
        Args:
            text: News text to analyze
            
        Returns:
            dict: Credibility analysis results
        """
        text_lower = text.lower()
        
        # Check for sensational language
        sensational_found = [word for word in SENSATIONAL_WORDS if word in text_lower]
        sensational_score = min(len(sensational_found) * 15, 100)
        
        # Check for credible indicators
        credible_found = [phrase for phrase in CREDIBLE_INDICATORS if phrase in text_lower]
        credibility_boost = min(len(credible_found) * 10, 40)
        
        # Check for unreliable patterns
        unreliable_matches = []
        for pattern in UNRELIABLE_PATTERNS:
            if re.search(pattern, text_lower):
                unreliable_matches.append(pattern)
        unreliable_score = min(len(unreliable_matches) * 20, 60)
        
        # Check for excessive punctuation (!!!, ???, CAPS)
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
        excessive_caps = caps_ratio > 0.3
        excessive_punctuation = bool(re.search(r'[!?]{2,}', text))
        
        # Check for clickbait patterns
        clickbait_patterns = [
            r'you won\'t believe',
            r'what happens next',
            r'this will shock you',
            r'\d+ things',
            r'number \d+ will'
        ]
        clickbait_found = any(re.search(p, text_lower) for p in clickbait_patterns)
        
        # Calculate overall credibility score (0-100, higher is more credible)
        base_score = 70
        credibility_score = base_score - sensational_score - unreliable_score + credibility_boost
        if excessive_caps:
            credibility_score -= 15
        if excessive_punctuation:
            credibility_score -= 10
        if clickbait_found:
            credibility_score -= 20
        
        credibility_score = max(0, min(100, credibility_score))
        
        # Generate warnings and tips
        warnings = []
        if sensational_found:
            warnings.append(f"Contains sensational language: {', '.join(sensational_found[:3])}")
        if unreliable_matches:
            warnings.append("Contains patterns commonly found in misinformation")
        if excessive_caps:
            warnings.append("Excessive use of capital letters (often used to create urgency)")
        if excessive_punctuation:
            warnings.append("Excessive punctuation (!!!, ???) suggests emotional manipulation")
        if clickbait_found:
            warnings.append("Contains clickbait language patterns")
        
        positive_indicators = []
        if credible_found:
            positive_indicators.append(f"References sources/research: {', '.join(credible_found[:3])}")
        if not sensational_found and not excessive_caps:
            positive_indicators.append("Uses neutral, factual language")
        
        return {
            'credibility_score': round(credibility_score, 1),
            'sensational_words': sensational_found[:5],
            'credible_indicators': credible_found[:5],
            'warnings': warnings,
            'positive_indicators': positive_indicators,
            'has_excessive_caps': excessive_caps,
            'has_excessive_punctuation': excessive_punctuation,
            'is_clickbait': clickbait_found
        }
    
    def generate_summary(self, text, max_sentences=3):
        """
        Generate a concise summary of the article.
        
        Args:
            text: Article text to summarize
            max_sentences: Maximum sentences in summary
            
        Returns:
            dict: Summary and key points
        """
        # Tokenize into sentences
        try:
            sentences = sent_tokenize(text)
        except:
            # Fallback if punkt not available
            sentences = text.split('.')
            sentences = [s.strip() + '.' for s in sentences if s.strip()]
        
        if len(sentences) <= max_sentences:
            return {
                'summary': text,
                'sentence_count': len(sentences),
                'key_points': sentences
            }
        
        # Score sentences by importance (TF-IDF based)
        words = self.preprocess_text(text).split()
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Score each sentence
        sentence_scores = []
        for i, sentence in enumerate(sentences):
            processed = self.preprocess_text(sentence).split()
            if not processed:
                sentence_scores.append((i, 0, sentence))
                continue
            
            score = sum(word_freq.get(w, 0) for w in processed) / len(processed)
            # Boost first sentence (often contains main point)
            if i == 0:
                score *= 1.5
            sentence_scores.append((i, score, sentence))
        
        # Select top sentences, maintaining original order
        top_sentences = sorted(sentence_scores, key=lambda x: x[1], reverse=True)[:max_sentences]
        top_sentences = sorted(top_sentences, key=lambda x: x[0])  # Restore order
        
        summary = ' '.join(s[2] for s in top_sentences)
        key_points = [s[2].strip() for s in top_sentences]
        
        return {
            'summary': summary,
            'sentence_count': len(sentences),
            'key_points': key_points
        }
    
    def get_verification_tips(self, prediction, credibility_score):
        """
        Generate tips for students to verify the information.
        
        Args:
            prediction: The fake/real prediction
            credibility_score: The credibility analysis score
            
        Returns:
            list: Verification tips tailored to the analysis
        """
        tips = []
        
        # General tips for all articles
        tips.append("🔍 Search for the same story on reputable news outlets (BBC, Reuters, AP News)")
        tips.append("👤 Check the author's credentials and publication history")
        
        if prediction == "FAKE" or credibility_score < 50:
            tips.append("⚠️ This content shows warning signs - verify with fact-checking sites like Snopes, FactCheck.org, or PolitiFact")
            tips.append("📅 Check if the article has a recent date and if similar claims have been debunked before")
            tips.append("🖼️ If there are images, use reverse image search to verify their authenticity")
            tips.append("📊 Look for cited sources, statistics, and expert quotes that can be independently verified")
        else:
            tips.append("✓ This appears credible, but always cross-reference important information")
            tips.append("📚 For academic work, trace claims back to primary sources")
        
        tips.append("🧠 Ask yourself: Does this trigger a strong emotional reaction? That's often a red flag.")
        tips.append("🌐 Check the website's 'About' page - legitimate news sources are transparent about their editorial standards")
        
        return tips
    
    def predict(self, text):
        """
        Comprehensive analysis: Predict if news is fake or real with detailed credibility assessment.
        
        Args:
            text: News text to classify
            
        Returns:
            dict: Comprehensive prediction results with credibility analysis and summary
        """
        if not self.is_trained:
            raise ValueError("Model is not trained. Please train the model first or load a pre-trained model.")
        
        processed_text = self.preprocess_text(text)
        X = self.vectorizer.transform([processed_text])
        
        # Get probability
        probabilities = self.model.predict_proba(X)[0]
        
        # Assuming class 0 is real, class 1 is fake
        fake_probability = probabilities[1] * 100
        real_probability = probabilities[0] * 100
        
        prediction = "FAKE" if fake_probability > 50 else "REAL"
        
        # Perform credibility analysis
        credibility = self.analyze_credibility(text)
        
        # Generate summary
        summary_data = self.generate_summary(text)
        
        # Get verification tips
        verification_tips = self.get_verification_tips(prediction, credibility['credibility_score'])
        
        # Calculate combined reliability score
        ml_score = real_probability
        combined_reliability = (ml_score * 0.6 + credibility['credibility_score'] * 0.4)
        
        # Determine risk level
        if combined_reliability >= 70:
            risk_level = "LOW"
            risk_message = "This content appears to be reliable, but always verify important information."
        elif combined_reliability >= 40:
            risk_level = "MEDIUM"
            risk_message = "This content shows some warning signs. Cross-reference with trusted sources before sharing."
        else:
            risk_level = "HIGH"
            risk_message = "This content shows multiple red flags for misinformation. Do not share without thorough verification."
        
        return {
            'prediction': prediction,
            'fake_percentage': round(fake_probability, 2),
            'real_percentage': round(real_probability, 2),
            'confidence': round(max(fake_probability, real_probability), 2),
            'credibility_score': credibility['credibility_score'],
            'credibility_analysis': credibility,
            'summary': summary_data['summary'],
            'key_points': summary_data['key_points'],
            'verification_tips': verification_tips,
            'risk_level': risk_level,
            'risk_message': risk_message,
            'combined_reliability': round(combined_reliability, 1)
        }
    
    def save_model(self, path='fake_news_model'):
        """Save the trained model and vectorizer."""
        if not self.is_trained:
            raise ValueError("Model is not trained. Cannot save.")
        
        joblib.dump(self.model, f'{path}_classifier.pkl')
        joblib.dump(self.vectorizer, f'{path}_vectorizer.pkl')
        print(f"Model saved to {path}_classifier.pkl and {path}_vectorizer.pkl")
        
    def load_model(self, path='fake_news_model'):
        """Load a pre-trained model and vectorizer."""
        self.model = joblib.load(f'{path}_classifier.pkl')
        self.vectorizer = joblib.load(f'{path}_vectorizer.pkl')
        self.is_trained = True
        print("Model loaded successfully!")


def create_sample_dataset():
    """Create a sample dataset for demonstration."""
    # Sample fake news examples
    fake_news = [
        "BREAKING: Scientists discover that the moon is made of cheese!",
        "Government secretly implanting microchips through vaccines",
        "Aliens landed in New York City and met with world leaders",
        "Celebrity secretly a robot controlled by the government",
        "New study shows drinking bleach cures all diseases",
        "Secret society of lizard people controls the world economy",
        "Time traveler from 2050 warns of impending doom",
        "Scientists prove that the Earth is actually flat",
        "Bigfoot captured and held in secret government facility",
        "Man grows third arm after eating genetically modified food",
        "SHOCKING: Popular soda contains mind control chemicals",
        "Underground civilization discovered beneath major city",
        "Scientists create machine that can read your thoughts",
        "New evidence proves that dinosaurs never existed",
        "Government weather control machine causes all natural disasters",
        "Famous actor actually three children in a trench coat",
        "REVEALED: Internet was created to spy on citizens",
        "Doctors hate this one simple trick that cures cancer",
        "Secret message found in popular song when played backwards",
        "Moon landing was filmed in Hollywood studio",
    ]
    
    # Sample real news examples
    real_news = [
        "Stock market closes higher amid positive economic data",
        "New research shows benefits of regular exercise for mental health",
        "City council approves new public transportation initiative",
        "Scientists develop more efficient solar panel technology",
        "Local hospital introduces new treatment for heart disease",
        "Weather forecast predicts mild temperatures for the week",
        "University announces new scholarship program for students",
        "Company reports quarterly earnings above analyst expectations",
        "Government announces new infrastructure spending plan",
        "Researchers make breakthrough in renewable energy storage",
        "New study links healthy diet to reduced risk of chronic disease",
        "Tech company launches new smartphone with improved battery",
        "International summit addresses climate change concerns",
        "Local school district implements new curriculum standards",
        "Scientists discover new species of deep-sea fish",
        "City opens new community center for residents",
        "Federal reserve announces decision on interest rates",
        "Hospital introduces telemedicine services for patients",
        "Research team develops new vaccine delivery method",
        "Metropolitan area experiences growth in job market",
    ]
    
    texts = fake_news + real_news
    labels = [1] * len(fake_news) + [0] * len(real_news)  # 1 for fake, 0 for real
    
    return texts, labels


def main():
    """Main function to demonstrate the fake news detector."""
    print("=" * 60)
    print("       FAKE NEWS DETECTOR")
    print("=" * 60)
    
    # Initialize detector
    detector = FakeNewsDetector()
    
    # Create and train on sample dataset
    print("\nCreating sample dataset...")
    texts, labels = create_sample_dataset()
    
    print("\nTraining the model...")
    detector.train_with_split(texts, labels, test_size=0.2)
    
    # Save the model
    detector.save_model('fake_news_model')
    
    # Interactive prediction
    print("\n" + "=" * 60)
    print("       TEST THE DETECTOR")
    print("=" * 60)
    
    test_headlines = [
        "Scientists announce breakthrough in cancer research",
        "SHOCKING: Government hiding alien spacecraft in secret bunker!",
        "Local weather forecast shows rain expected this weekend",
        "Man claims to have found cure for aging using household items",
    ]
    
    print("\nTesting with sample headlines:\n")
    for headline in test_headlines:
        result = detector.predict(headline)
        print(f"Headline: {headline}")
        print(f"  → Prediction: {result['prediction']}")
        print(f"  → Fake probability: {result['fake_percentage']}%")
        print(f"  → Real probability: {result['real_percentage']}%")
        print(f"  → Confidence: {result['confidence']}%")
        print()
    
    # Interactive mode
    print("=" * 60)
    print("       INTERACTIVE MODE")
    print("=" * 60)
    print("\nEnter a news headline to check (or 'quit' to exit):\n")
    
    while True:
        user_input = input("Enter news: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using Fake News Detector!")
            break
        
        if not user_input:
            print("Please enter a valid news headline.\n")
            continue
            
        result = detector.predict(user_input)
        print(f"\n{'='*40}")
        print(f"Prediction: {result['prediction']}")
        print(f"Fake probability: {result['fake_percentage']}%")
        print(f"Real probability: {result['real_percentage']}%")
        print(f"Confidence: {result['confidence']}%")
        print(f"{'='*40}\n")


if __name__ == "__main__":
    main()
