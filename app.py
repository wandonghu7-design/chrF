"""app.py —— 机器翻译质量自动化评估平台（chrF）Flask 入口"""

import os

from flask import Flask, jsonify, render_template, request

from evaluator import ChrfEvaluator, split_lines

app = Flask(__name__)
app.json.ensure_ascii = False          # JSON 中文不转义
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 限制请求体 2MB
MAX_SENTENCES = 2000                   # 免费实例性能有限，限制句子数


def build_evaluator(params: dict) -> ChrfEvaluator:
    """根据请求参数创建评估器；use_word_ngram=True 即 chrF++"""
    use_plus = bool(params.get("use_word_ngram", False))
    return ChrfEvaluator(
        char_order=int(params.get("char_order", 6)),
        word_order=2 if use_plus else 0,
        beta=int(params.get("beta", 2)),
        lowercase=bool(params.get("lowercase", False)),
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/evaluate", methods=["POST"])
def api_evaluate():
    """
    请求 JSON：
    {
      "hypotheses": "机器译文，每行一句"  或  ["句1", "句2"],
      "references": "参考译文，每行一句"  或  ["句1", "句2"],
      "use_word_ngram": false, "char_order": 6, "beta": 2, "lowercase": false
    }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify(error="请求体必须是 JSON"), 400

    hyps, refs = data.get("hypotheses"), data.get("references")
    if isinstance(hyps, str):
        hyps = split_lines(hyps)
    if isinstance(refs, str):
        refs = split_lines(refs)
    if not isinstance(hyps, list) or not isinstance(refs, list):
        return jsonify(error="hypotheses 和 references 必须是字符串或字符串数组"), 400
    if len(hyps) > MAX_SENTENCES:
        return jsonify(error=f"单次最多评估 {MAX_SENTENCES} 句"), 400

    try:
        result = build_evaluator(data).evaluate(hyps, refs)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception as e:  # 兜底，避免 500 页面直接暴露细节
        app.logger.exception("评估失败")
        return jsonify(error=f"评估失败：{e}"), 500

    return jsonify(result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
