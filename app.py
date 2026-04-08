from transformers import pipeline
from flask import Flask, request, jsonify
from flask_cors import CORS

# ── Load Models ────────────────────────────────────────────
sentiment_model = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment",
    truncation=True
)

emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    truncation=True
)

sarcasm_model = pipeline(
    "text-classification",
    model="cardiffnlp/twitter-roberta-base-irony",
    truncation=True
)

# ── App ────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

# ── Helpers ────────────────────────────────────────────────
def get_sentiment(text):
    label = sentiment_model(text)[0]['label']
    if label == "LABEL_0": return "Negative"
    if label == "LABEL_2": return "Positive"
    return "Neutral"

def detect_emotion(text):
    return emotion_model(text)[0]['label']

def detect_contradiction(text):
    t = text.lower()
    pos = ["great", "awesome", "amazing", "good", "excellent", "love", "perfect", "best"]
    neg = ["bad", "waste", "worst", "stopped", "not working", "poor", "terrible", "broken", "useless"]
    return any(w in t for w in pos) and any(w in t for w in neg)

def detect_sarcasm(text):
    try:
        model_sarcasm = sarcasm_model(text)[0]['label'] == "LABEL_1"
    except:
        model_sarcasm = False
    return model_sarcasm or detect_contradiction(text)

def get_score(sentiment):
    if sentiment == "Positive": return "4-5 ⭐"
    if sentiment == "Neutral":  return "3 ⭐"
    return "1-2 ⭐"

def detect_fake(text):
    return "Fake" if len(text.split()) < 3 else "Genuine"

def analyze(text):
    sentiment = get_sentiment(text)
    emotion   = detect_emotion(text)
    sarcasm   = detect_sarcasm(text)

    if sarcasm and sentiment == "Positive":
        sentiment = "Negative"

    return {
        "text": text,
        "sentiment": sentiment,
        "emotion": emotion,
        "sarcasm": sarcasm,
        "review_score": get_score(sentiment),
        "fake_review": detect_fake(text)
    }

def calculate_score(reviews):
    score = 0
    analyzed_reviews = []

    for review in reviews:
        result = analyze(review)
        analyzed_reviews.append(result)

        if result['sentiment'] == "Positive":
            score += 2
        elif result['sentiment'] == "Neutral":
            score += 1
        else:
            score -= 1

    return score, analyzed_reviews

# ── Routes ─────────────────────────────────────────────────
@app.route('/')
def home():
    return "ReviewAI API is running 🚀"

@app.route('/analyze', methods=['POST'])
def analyze_api():
    data = request.json
    if not data or "text" not in data:
        return jsonify({"error": "No input"}), 400
    return jsonify(analyze(data["text"]))


# 🔥🔥 FINAL FIXED COMPARE ROUTE
@app.route('/compare', methods=['POST'])
def compare():
    data = request.json
    product = data.get("product", "").lower()

    # 🔥 Dynamic reviews (important for your UI)
    if "iphone" in product:
        amazon_reviews = [
            "Amazing camera quality",
            "Battery life is great",
            "Too expensive but good",
            "Stopped working 😒",
            "Best phone ever"
        ]
        flipkart_reviews = [
            "Good performance",
            "Camera is average",
            "Heating issue",
            "Worth the price",
            "Not satisfied"
        ]

    elif "laptop" in product:
        amazon_reviews = [
            "Fast performance",
            "Great for coding",
            "Battery drains fast",
            "Excellent display",
            "Worth buying"
        ]
        flipkart_reviews = [
            "Average speed",
            "Good design",
            "Overheating issue",
            "Bad battery life",
            "Okay product"
        ]

    else:
        amazon_reviews = [
            "Good product",
            "Nice quality",
            "Worth the money"
        ]
        flipkart_reviews = [
            "Average product",
            "Not bad",
            "Okay for price"
        ]

    # 🔥 Analyze + score
    a_score, a_reviews = calculate_score(amazon_reviews)
    f_score, f_reviews = calculate_score(flipkart_reviews)

    return jsonify({
        "amazon_score": a_score,
        "flipkart_score": f_score,
        "best": "Amazon" if a_score >= f_score else "Flipkart",
        "amazon_reviews": a_reviews,
        "flipkart_reviews": f_reviews
    })


# ── Run ────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)