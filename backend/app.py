from flask import Flask, request, jsonify
from flask_cors import CORS
from scoring import load_rubric, score_transcript

app = Flask(__name__)
CORS(app)  # allow frontend (different origin) to call this API

# Load rubric once at startup
rubric_df = load_rubric()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/score", methods=["POST"])
def score():
    """
    Expects JSON:
    {
      "transcript": "string..."
    }
    """
    data = request.get_json() or {}
    transcript = data.get("transcript", "")

    if not transcript.strip():
        return jsonify({"error": "Transcript is empty"}), 400

    try:
        overall, words, details = score_transcript(transcript, rubric_df)
    except Exception as e:
        return jsonify({"error": f"Scoring failed: {str(e)}"}), 500

    return jsonify({
        "overall_score": overall,
        "word_count": words,
        "criteria": details
    })


if __name__ == "__main__":
    # For local development
    app.run(host="0.0.0.0", port=5000, debug=True)
