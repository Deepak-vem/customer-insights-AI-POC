"""Sentiment analysis module for customer feedback."""

import re
from typing import Dict, List, Tuple, Any
import sys
from pathlib import Path

class SentimentAnalyzer:
    """Analyzes sentiment in customer feedback text."""

    def __init__(self):
        # Simple rule-based sentiment keywords
        self.positive_words = {
            'love', 'great', 'excellent', 'amazing', 'awesome', 'fantastic',
            'wonderful', 'perfect', 'brilliant', 'outstanding', 'superb',
            'good', 'nice', 'happy', 'satisfied', 'pleased', 'delighted',
            'impressed', 'reliable', 'fast', 'quick', 'smooth', 'easy',
            'best', 'favorite', 'recommend', 'thank', 'thanks', 'appreciate'
        }

        self.negative_words = {
            'hate', 'terrible', 'awful', 'horrible', 'worst', 'bad', 'poor',
            'disappointed', 'frustrated', 'angry', 'annoyed', 'slow', 'broken',
            'useless', 'waste', 'fail', 'failed', 'failure', 'problem', 'issue',
            'bug', 'error', 'crash', 'freeze', 'lag', 'disconnect', 'drop',
            'unreliable', 'expensive', 'overpriced', 'difficult', 'hard'
        }

        self.intensifiers = {'very', 'really', 'extremely', 'so', 'too', 'quite'}

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of a text string."""
        if not text or not isinstance(text, str):
            return {
                "sentiment_score": 0.0,
                "sentiment_label": "neutral",
                "confidence": 0.0
            }

        # Clean and preprocess text
        cleaned_text = self._preprocess_text(text.lower())

        # Calculate sentiment score
        score = self._calculate_sentiment_score(cleaned_text)

        # Determine label and confidence
        if score > 0.1:
            label = "positive"
            confidence = min(abs(score), 1.0)
        elif score < -0.1:
            label = "negative"
            confidence = min(abs(score), 1.0)
        else:
            label = "neutral"
            confidence = 0.5

        return {
            "sentiment_score": round(score, 3),
            "sentiment_label": label,
            "confidence": round(confidence, 3)
        }

    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess text for analysis."""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)

        # Remove mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)

        # Remove punctuation but keep exclamation marks for intensity
        text = re.sub(r'[^\w\s!]', '', text)

        # Normalize whitespace
        text = ' '.join(text.split())

        return text

    def _calculate_sentiment_score(self, text: str) -> float:
        """Calculate sentiment score using rule-based approach."""
        words = text.split()
        score = 0.0
        positive_count = 0
        negative_count = 0

        i = 0
        while i < len(words):
            word = words[i]
            multiplier = 1.0

            # Check for intensifiers before the sentiment word
            if i > 0 and words[i-1] in self.intensifiers:
                multiplier = 1.5

            # Check for exclamation marks after sentiment words
            has_exclamation = '!' in ''.join(words[i:i+3])

            if word in self.positive_words:
                word_score = 1.0 * multiplier
                if has_exclamation:
                    word_score *= 1.2
                score += word_score
                positive_count += 1

            elif word in self.negative_words:
                word_score = -1.0 * multiplier
                if has_exclamation:
                    word_score *= 1.2
                score += word_score
                negative_count += 1

            i += 1

        # Normalize score by total sentiment words
        total_sentiment_words = positive_count + negative_count
        if total_sentiment_words > 0:
            score = score / total_sentiment_words

        # Cap the score between -1 and 1
        score = max(-1.0, min(1.0, score))

        return score

    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Analyze sentiment for a batch of texts."""
        results = []
        for text in texts:
            result = self.analyze_sentiment(text)
            results.append(result)
        return results

    def get_sentiment_distribution(self, texts: List[str]) -> Dict[str, Any]:
        """Get sentiment distribution for a list of texts."""
        if not texts:
            return {"positive": 0, "negative": 0, "neutral": 0, "total": 0}

        results = self.analyze_batch(texts)

        distribution = {"positive": 0, "negative": 0, "neutral": 0, "total": len(results)}

        for result in results:
            label = result["sentiment_label"]
            distribution[label] += 1

        # Convert to percentages
        for key in ["positive", "negative", "neutral"]:
            distribution[f"{key}_pct"] = round((distribution[key] / distribution["total"]) * 100, 2)

        return distribution

    def extract_keywords(self, text: str, top_n: int = 5) -> List[str]:
        """Extract sentiment-bearing keywords from text."""
        if not text:
            return []

        words = self._preprocess_text(text.lower()).split()
        sentiment_words = []

        for word in words:
            if word in self.positive_words or word in self.negative_words:
                sentiment_words.append(word)

        # Return unique words in first-seen order, limited to top_n
        return list(dict.fromkeys(sentiment_words))[:top_n]