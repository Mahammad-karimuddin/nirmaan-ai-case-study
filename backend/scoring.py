import re
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# -------------------------------------------------
# Load rubric from Excel
# -------------------------------------------------
def load_rubric(path: str = "Case study for interns.xlsx") -> pd.DataFrame:
    """
    Load rubric from Excel and normalize column names.

    We expect logical columns (actual Excel headers can vary):
    - criterion / criteria
    - description
    - keywords
    - weight
    - min_words / "min words"
    - max_words / "max words"
    """
    df = pd.read_excel(path)

    # Normalize headers: "Criterion" -> "criterion", "Min Words" -> "min_words"
    normalized_cols = []
    for col in df.columns:
        norm = str(col).strip().lower().replace(" ", "_")
        normalized_cols.append(norm)
    df.columns = normalized_cols

    # Map common variants -> standard names
    rename_map = {}
    if "criteria" in df.columns and "criterion" not in df.columns:
        rename_map["criteria"] = "criterion"

    # Try to find something that looks like min_words / max_words
    if "min_words" not in df.columns:
        for c in df.columns:
            if "min" in c and "word" in c:
                rename_map[c] = "min_words"
                break
    if "max_words" not in df.columns:
        for c in df.columns:
            if "max" in c and "word" in c:
                rename_map[c] = "max_words"
                break

    if rename_map:
        df = df.rename(columns=rename_map)

    return df


# -------------------------------------------------
# Semantic similarity model
# -------------------------------------------------
_model = SentenceTransformer("all-MiniLM-L6-v2")


def semantic_similarity(text1: str, text2: str) -> float:
    """
    Returns cosine similarity between two texts in [0, 1].
    """
    if not text1.strip() or not text2.strip():
        return 0.0
    embeddings = _model.encode([text1, text2])
    sim = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    return float(sim)


# -------------------------------------------------
# Main scoring function
# -------------------------------------------------
def score_transcript(transcript: str, rubric_df: pd.DataFrame):
    """
    Score a transcript against the rubric.

    Returns:
        overall_score (float 0–100),
        word_count (int),
        criteria_results (list of dicts)
    """
    transcript = transcript or ""
    transcript_lower = transcript.lower()
    words = re.findall(r"\w+", transcript_lower)
    word_count = len(words)

    criteria_results = []
    weighted_sum = 0.0
    weight_total = 0.0

    # How we combine the three signals into one criterion score
    KEYWORD_WEIGHT = 0.4
    LENGTH_WEIGHT = 0.2
    SEMANTIC_WEIGHT = 0.4

    # If rubric is empty, just return zeros
    if rubric_df is None or rubric_df.empty:
        overall_score = 0.0
        return round(overall_score, 2), word_count, []

    for _, row in rubric_df.iterrows():
        try:
            # --- read row values safely ---
            criterion = str(row.get("criterion", "Unnamed criterion"))
            description = str(row.get("description", ""))

            keywords_str = row.get("keywords", "")
            weight = row.get("weight", 1.0)
            min_words = row.get("min_words", None)
            max_words = row.get("max_words", None)

            # clean weight
            try:
                weight = float(weight)
            except Exception:
                weight = 1.0

            # --- 1) Keyword score ---
            keywords = []
            if pd.notna(keywords_str):
                keywords = [
                    k.strip().lower()
                    for k in str(keywords_str).split(",")
                    if k.strip()
                ]

            found_keywords = [k for k in keywords if k in transcript_lower]

            if keywords:
                keyword_score = (len(found_keywords) / len(keywords)) * 100.0
            else:
                keyword_score = 100.0

            # --- 2) Length score ---
            length_score = 100.0
            min_ok = True
            max_ok = True

            if pd.notna(min_words):
                try:
                    min_words = int(float(min_words))
                except Exception:
                    min_words = None

            if pd.notna(max_words):
                try:
                    max_words = int(float(max_words))
                except Exception:
                    max_words = None

            if min_words is not None and word_count < min_words:
                min_ok = False
                length_score = (word_count / max(min_words, 1)) * 100.0

            if max_words is not None and word_count > max_words:
                max_ok = False
                length_score = (max_words / max(word_count, 1)) * 100.0

            # --- 3) Semantic score ---
            if description.strip():
                sim = semantic_similarity(transcript, description)  # 0–1
            else:
                sim = 1.0
            semantic_score = sim * 100.0

            # --- Combine into criterion score ---
            criterion_score = (
                KEYWORD_WEIGHT * keyword_score
                + LENGTH_WEIGHT * length_score
                + SEMANTIC_WEIGHT * semantic_score
            )

            weighted_sum += criterion_score * weight
            weight_total += weight

            # --- Build feedback text ---
            feedback_parts = []

            if keywords and len(found_keywords) < len(keywords):
                missing = [k for k in keywords if k not in found_keywords]
                if missing:
                    feedback_parts.append(
                        f"Consider including missing keywords: {', '.join(missing)}."
                    )

            if not min_ok and min_words is not None:
                feedback_parts.append(
                    f"Your response is short. Aim for at least {min_words} words (current: {word_count})."
                )

            if not max_ok and max_words is not None:
                feedback_parts.append(
                    f"Your response is long. Try to stay under {max_words} words (current: {word_count})."
                )

            feedback_parts.append(f"Semantic similarity to rubric: {sim:.2f}.")
            feedback = (
                " ".join(feedback_parts)
                if feedback_parts
                else "Good job on this criterion."
            )

            criteria_results.append(
                {
                    "criterion": criterion,
                    "score": round(criterion_score, 2),
                    "keywords_found": found_keywords,
                    "semantic_similarity": round(sim, 2),
                    "keyword_score": round(keyword_score, 2),
                    "length_score": round(length_score, 2),
                    "feedback": feedback,
                }
            )

        except Exception as row_err:
            # If one row is bad, skip it but continue others
            criteria_results.append(
                {
                    "criterion": str(row.get("criterion", "Error row")),
                    "score": 0.0,
                    "keywords_found": [],
                    "semantic_similarity": 0.0,
                    "keyword_score": 0.0,
                    "length_score": 0.0,
                    "feedback": f"Error scoring this criterion: {row_err}",
                }
            )

    # --- Final overall score ---
    if weight_total > 0:
        overall_score = weighted_sum / weight_total
    else:
        overall_score = 0.0

    overall_score = max(0.0, min(100.0, overall_score))  # clamp to [0, 100]

    return round(overall_score, 2), word_count, criteria_results
