document.getElementById("analyzeForm").addEventListener("submit", async function(e) {
  e.preventDefault();

  const resume = document.getElementById("resume").value.trim();
  const jobdesc = document.getElementById("jobdesc").value.trim();
  if (!resume || !jobdesc) { alert("Please enter both resume and job description."); return; }

  // show overlay
  const overlay = document.getElementById("overlay");
  overlay.style.display = "flex";

  try {
    const res = await fetch("/api/score", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ resume, job: jobdesc })
    });
    if (!res.ok) { alert("Server returned " + res.status); return; }
    const data = await res.json();

    // show result
    document.getElementById("result").style.display = "block";
    const scoreVal = Number(data.score) || 0;
    const scoreEl = document.getElementById("score");
    scoreEl.textContent = scoreVal.toFixed(2);

    // color class
    scoreEl.className = "";
    if (scoreVal >= 70) scoreEl.classList.add("score-high");
    else if (scoreVal >= 40) scoreEl.classList.add("score-medium");
    else scoreEl.classList.add("score-low");

    // progress bar
    const fill = document.getElementById("progress-fill");
    fill.style.width = "0%";
    setTimeout(() => { fill.style.width = Math.max(0, Math.min(100, scoreVal)) + "%"; }, 50);

    // missing keywords
    const missingList = document.getElementById("missing");
    missingList.innerHTML = "";
    (data.missing_keywords || []).forEach(k => { const li = document.createElement("li"); li.textContent = k; missingList.appendChild(li); });

    // suggested bullets
    const bulletsList = document.getElementById("bullets");
    bulletsList.innerHTML = "";
    (data.suggested_bullets || []).forEach(b => { const li = document.createElement("li"); li.textContent = b; bulletsList.appendChild(li); });

  } catch (err) {
    alert("Network error: " + err);
  } finally {
    // hide overlay (always run)
    overlay.style.display = "none";
  }
});