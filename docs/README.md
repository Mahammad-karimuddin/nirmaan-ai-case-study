# Nirmaan AI – Communication Scoring Tool (Intern Case Study)

This project is a solution for the **Nirmaan AI Intern Case Study**.  
The goal is to build a tool that analyses a student's spoken self-introduction (transcript) and produces:

- An overall communication score (0–100)
- Per-criterion scores
- Brief feedback for each criterion

The scoring is based on a **rubric** provided in `Case study for interns.xlsx`, combining:

1. **Rule-based checks**
   - Keyword presence
   - Word count / length checks
2. **NLP-based semantic similarity**
   - Using a sentence-embedding model (`sentence-transformers`)
3. **Data-driven rubric weighting**
   - Each criterion has a weight and optional word limits

---

## Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **NLP**: `sentence-transformers` (`all-MiniLM-L6-v2`), `scikit-learn`
- **Data handling**: `pandas` (reads Excel rubric)
- **Frontend**: HTML, CSS, Vanilla JavaScript (simple UI)
- **Input**: Transcript text (user pastes into textarea)

---

## Folder Structure

```text
Nirmaan_AI_Case_Study/
│
├── backend/
│   ├── app.py
│   ├── scoring.py
│   ├── requirements.txt
│   ├── Case study for interns.xlsx
│   ├── Sample text for case study.txt
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   ├── style.css
│
├── docs/
│   ├── README.md            (this file)
│   ├── LOCAL_SETUP_STEPS.md
│   ├── Nirmaan AI intern Case study instructions.pdf
