import jieba
import jieba.analyse
from collections import Counter
import re


class NLPService:
    def __init__(self):
        pass

    @staticmethod
    def extract_keywords(text, top_k=10):
        """
        Extract top-k keywords from text using TF-IDF

        Args:
            text: Input text
            top_k: Number of keywords to extract

        Returns:
            List of (keyword, weight) tuples
        """
        keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=True)
        return keywords

    @staticmethod
    def word_frequency(text, top_k=20):
        """
        Calculate word frequency

        Args:
            text: Input text
            top_k: Number of top words to return

        Returns:
            List of (word, count) tuples
        """
        # Remove punctuation and split
        words = jieba.lcut(text)

        # Filter out single characters and common stop words
        stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好'}
        words = [w for w in words if len(w) > 1 and w not in stopwords]

        # Count frequency
        word_counts = Counter(words)
        return word_counts.most_common(top_k)

    @staticmethod
    def simple_summary(text, num_sentences=3):
        """
        Generate a simple extractive summary

        Args:
            text: Input text
            num_sentences: Number of sentences to include

        Returns:
            Summary text
        """
        # Split into sentences
        sentences = re.split('[。！？]', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) <= num_sentences:
            return text

        # Simple scoring: prioritize longer sentences
        scored = [(len(s), s) for s in sentences]
        scored.sort(reverse=True)

        # Take top sentences and reorder them
        top_sentences = [s for _, s in scored[:num_sentences]]
        summary = '。'.join(top_sentences) + '。'

        return summary
