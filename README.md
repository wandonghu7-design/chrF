# 机器翻译质量自动化评估平台（chrF）

基于 Flask + sacrebleu 的机器翻译质量评估网站，评估指标为 **chrF**（可选 chrF++）。

## 本地运行
```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py                 # 访问 http://127.0.0.1:5000
```

## API
`POST /api/evaluate`
```json
{"hypotheses": "机器译文，每行一句", "references": "参考译文，每行一句", "use_word_ngram": false}
```

## 部署到 Render
- Build Command：`pip install -r requirements.txt`
- Start Command：`gunicorn app:app`
