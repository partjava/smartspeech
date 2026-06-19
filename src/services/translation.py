from deep_translator import GoogleTranslator


class TranslationService:
    @staticmethod
    def translate(text, source='auto', target='en'):
        """
        Translate text from source language to target language

        Args:
            text: Input text
            source: Source language code (default: auto-detect)
            target: Target language code (en, zh-CN, etc.)

        Returns:
            Translated text
        """
        try:
            translator = GoogleTranslator(source=source, target=target)
            # Split long text into chunks
            max_length = 4500
            if len(text) <= max_length:
                return translator.translate(text)
            else:
                # Split and translate
                chunks = [text[i:i + max_length] for i in range(0, len(text), max_length)]
                translated_chunks = [translator.translate(chunk) for chunk in chunks]
                return ' '.join(translated_chunks)
        except Exception as e:
            return f"翻译失败: {str(e)}"

    @staticmethod
    def translate_zh_to_en(text):
        """Translate Chinese to English"""
        return TranslationService.translate(text, source='zh', target='en')

    @staticmethod
    def translate_en_to_zh(text):
        """Translate English to Chinese"""
        return TranslationService.translate(text, source='en', target='zh')
