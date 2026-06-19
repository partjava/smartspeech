from snownlp import SnowNLP


class EmotionService:
    @staticmethod
    def analyze_sentiment(text):
        """
        Analyze sentiment of Chinese text

        Args:
            text: Input text

        Returns:
            Dictionary with sentiment score and label
        """
        if not text or not text.strip():
            return {"score": 0.5, "label": "中性", "confidence": "低"}

        try:
            s = SnowNLP(text)
            score = s.sentiments  # 0-1, higher is more positive

            # Classify
            if score > 0.6:
                label = "正面 😊"
                confidence = "高" if score > 0.8 else "中"
            elif score < 0.4:
                label = "负面 😞"
                confidence = "高" if score < 0.2 else "中"
            else:
                label = "中性 😐"
                confidence = "中"

            return {
                "score": round(score, 3),
                "label": label,
                "confidence": confidence,
                "percentage": f"{score * 100:.1f}%"
            }
        except Exception as e:
            return {
                "score": 0.5,
                "label": "分析失败",
                "confidence": "低",
                "error": str(e)
            }

    @staticmethod
    def detect_emotion_keywords(text):
        """
        Detect emotion keywords in text

        Returns:
            List of detected emotion keywords
        """
        positive_words = ['开心', '高兴', '快乐', '喜欢', '爱', '好', '棒', '优秀', '成功', '幸福']
        negative_words = ['难过', '伤心', '失望', '生气', '愤怒', '讨厌', '糟糕', '失败', '痛苦']

        detected = []
        for word in positive_words:
            if word in text:
                detected.append(f"{word}(+)")
        for word in negative_words:
            if word in text:
                detected.append(f"{word}(-)")

        return detected
