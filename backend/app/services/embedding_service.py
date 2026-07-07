import math
import re
from typing import List, Dict

class EmbeddingService:
    @staticmethod
    def tokenize(text: str) -> List[str]:
        return re.findall(r'\b\w+\b', text.lower())

    @classmethod
    def get_tf(cls, tokens: List[str]) -> Dict[str, float]:
        tf = {}
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
        length = len(tokens)
        if length > 0:
            for token in tf:
                tf[token] = tf[token] / length
        return tf

    @classmethod
    def calculate_similarity(cls, text1: str, text2: str) -> float:
        tokens1 = cls.tokenize(text1)
        tokens2 = cls.tokenize(text2)

        if not tokens1 or not tokens2:
            return 0.0

        tf1 = cls.get_tf(tokens1)
        tf2 = cls.get_tf(tokens2)

        all_terms = set(tf1.keys()).union(set(tf2.keys()))

        dot_product = 0.0
        norm1 = 0.0
        norm2 = 0.0

        for term in all_terms:
            val1 = tf1.get(term, 0.0)
            val2 = tf2.get(term, 0.0)
            dot_product += val1 * val2
            norm1 += val1 ** 2
            norm2 += val2 ** 2

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (math.sqrt(norm1) * math.sqrt(norm2))
