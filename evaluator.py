"""evaluator.py —— chrF 机器翻译质量评估核心模块

基于 sacrebleu 的官方 chrF 实现：
- chrF   ：字符 n-gram F-score（默认 char_order=6, word_order=0, beta=2）
- chrF++ ：在字符 n-gram 基础上加入词 n-gram（word_order=2）
"""

from typing import Dict, List

from sacrebleu.metrics import CHRF


class ChrfEvaluator:
    """chrF / chrF++ 评估器"""

    def __init__(self, char_order: int = 6, word_order: int = 0,
                 beta: int = 2, lowercase: bool = False,
                 whitespace: bool = False):
        self.char_order = char_order
        self.word_order = word_order
        self.beta = beta
        self.metric = CHRF(
            char_order=char_order,
            word_order=word_order,
            beta=beta,
            lowercase=lowercase,
            whitespace=whitespace,
        )

    @property
    def name(self) -> str:
        return "chrF++" if self.word_order > 0 else "chrF"

    @staticmethod
    def _validate(hypotheses: List[str], references: List[str]) -> None:
        if not hypotheses or not references:
            raise ValueError("译文和参考译文都不能为空")
        if len(hypotheses) != len(references):
            raise ValueError(
                f"句子数量不一致：译文 {len(hypotheses)} 句，"
                f"参考译文 {len(references)} 句"
            )

    def sentence_score(self, hypothesis: str, reference: str) -> float:
        """单句 chrF 分数（0-100）"""
        return round(self.metric.sentence_score(hypothesis, [reference]).score, 2)

    def corpus_score(self, hypotheses: List[str], references: List[str]) -> float:
        """语料级 chrF 分数（0-100）"""
        self._validate(hypotheses, references)
        return round(self.metric.corpus_score(hypotheses, [references]).score, 2)

    def evaluate(self, hypotheses: List[str], references: List[str]) -> Dict:
        """返回整体分数 + 逐句分数"""
        self._validate(hypotheses, references)
        details = [
            {
                "index": i + 1,
                "hypothesis": h,
                "reference": r,
                "score": self.sentence_score(h, r),
            }
            for i, (h, r) in enumerate(zip(hypotheses, references))
        ]
        return {
            "metric": self.name,
            "config": {
                "char_order": self.char_order,
                "word_order": self.word_order,
                "beta": self.beta,
            },
            "corpus_score": self.corpus_score(hypotheses, references),
            "sentence_count": len(details),
            "details": details,
        }


def split_lines(text: str) -> List[str]:
    """按行切分文本，保留空行位置以保证译文与参考译文逐行对齐"""
    return [line.strip() for line in text.strip().splitlines()]
