const API_BASE = "http://127.0.0.1:5000"; // change if you deploy backend elsewhere

const transcriptEl = document.getElementById("transcript");
const scoreBtn = document.getElementById("scoreBtn");
const statusEl = document.getElementById("status");
const overallEl = document.getElementById("overall");
const detailsEl = document.getElementById("details");

scoreBtn.onclick = async () => {
  const transcript = transcriptEl.value.trim();

  overallEl.innerHTML = "";
  detailsEl.innerHTML = "";

  if (!transcript) {
    statusEl.textContent = "Please paste a transcript before scoring.";
    statusEl.className = "status error";
    return;
  }

  statusEl.textContent = "Scoring, please wait...";
  statusEl.className = "status info";

  try {
    const res = await fetch(`${API_BASE}/score`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transcript }),
    });

    const data = await res.json();

    if (!res.ok) {
      statusEl.textContent = data.error || "Something went wrong.";
      statusEl.className = "status error";
      return;
    }

    statusEl.textContent = "Scoring completed.";
    statusEl.className = "status success";

    overallEl.innerHTML = `
      <div class="overall-card">
        <p><strong>Overall Score:</strong> ${data.overall_score} / 100</p>
        <p><strong>Word Count:</strong> ${data.word_count}</p>
      </div>
    `;

    if (Array.isArray(data.criteria)) {
      const criteriaHtml = data.criteria
        .map((c) => {
          return `
            <div class="criterion-card">
              <h3>${c.criterion}</h3>
              <p><strong>Score:</strong> ${c.score.toFixed(2)} / 100</p>
              <p><strong>Keywords found:</strong> ${
                c.keywords_found && c.keywords_found.length
                  ? c.keywords_found.join(", ")
                  : "None"
              }</p>
              <p><strong>Semantic similarity:</strong> ${c.semantic_similarity}</p>
              <p><strong>Feedback:</strong> ${c.feedback}</p>
            </div>
          `;
        })
        .join("");

      detailsEl.innerHTML = criteriaHtml;
    } else {
      detailsEl.innerHTML = "<p>No criteria details returned from backend.</p>";
    }
  } catch (err) {
    statusEl.textContent = "Error: " + err.message;
    statusEl.className = "status error";
  }
};
