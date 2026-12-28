const form = document.querySelector("#message-form");

if (form) {
  const input = document.querySelector("#message-input");
  const count = document.querySelector("#char-count");
  const button = document.querySelector("#analyze-button");
  const error = document.querySelector("#form-error");
  const status = document.querySelector("#result-status");
  const title = document.querySelector("#result-title");
  const description = document.querySelector("#result-description");
  const score = document.querySelector("#score-value");
  const ring = document.querySelector("#score-ring");
  const meter = document.querySelector("#risk-meter");
  const heading = document.querySelector("#reason-heading");
  const list = document.querySelector("#reason-list");

  const updateCount = () => count.textContent = `${input.value.length} / 5000`;
  const reset = () => {
    status.dataset.tone = "idle";
    status.innerHTML = "<i></i> Waiting";
    title.textContent = "Ready to check";
    description.textContent = "Paste a message to identify common warning signs.";
    score.textContent = "—";
    ring.dataset.tone = "idle";
    meter.dataset.tone = "idle";
    meter.style.width = "0";
    heading.textContent = "What we look for";
    list.innerHTML = "<li><span>01</span> Pressure to act quickly</li><li><span>02</span> Requests for secrets or money</li><li><span>03</span> Suspicious links</li>";
  };

  input.addEventListener("input", updateCount);
  document.querySelectorAll("[data-example]").forEach((item) => item.addEventListener("click", () => {
    input.value = item.dataset.example;
    updateCount();
    input.focus();
  }));
  document.querySelector("#clear-button").addEventListener("click", () => {
    input.value = "";
    updateCount();
    error.hidden = true;
    reset();
    input.focus();
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.hidden = true;
    const message = input.value.trim();
    if (!message) {
      error.textContent = "Paste a message before checking it.";
      error.hidden = false;
      input.focus();
      return;
    }

    button.disabled = true;
    button.querySelector(".button-label").textContent = "Checking…";
    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message})
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not analyze this message.");

      const value = Math.max(0, Math.min(100, result.score));
      const tone = value >= 70 ? "high" : value >= 35 ? "careful" : "low";
      status.dataset.tone = tone;
      status.innerHTML = `<i></i> ${result.label}`;
      title.textContent = result.level;
      description.textContent = tone === "high"
        ? "This message has several strong warning signs. Do not reply or share sensitive information."
        : tone === "careful"
          ? "A few warning signs are present. Verify the message through a trusted official channel."
          : "Few warning signs were found. This result does not prove the message is genuine.";
      score.textContent = value;
      ring.dataset.tone = tone;
      ring.style.setProperty("--score", `${value * 3.6}deg`);
      meter.dataset.tone = tone;
      meter.style.width = `${value}%`;
      heading.textContent = result.reasons.length ? "Warning signs found" : "No warning signs matched";
      list.replaceChildren();
      if (!result.reasons.length) {
        list.innerHTML = "<li class='empty-result'>No current patterns matched this message.</li>";
      } else {
        result.reasons.forEach((reason, index) => {
          const item = document.createElement("li");
          const number = document.createElement("span");
          number.textContent = String(index + 1).padStart(2, "0");
          item.append(number, document.createTextNode(reason));
          list.append(item);
        });
      }
    } catch (caught) {
      error.textContent = caught instanceof TypeError
        ? "Could not reach the local analyzer. Make sure the server is running."
        : caught.message;
      error.hidden = false;
    } finally {
      button.disabled = false;
      button.querySelector(".button-label").textContent = "Check this message";
    }
  });

  document.querySelector("#camera-input").addEventListener("change", async (event) => {
    const file = event.target.files[0];
    if (!file) return;
    const cameraStatus = document.querySelector("#camera-status");
    cameraStatus.textContent = "Loading text reader…";
    try {
      if (!window.Tesseract) {
        await new Promise((resolve, reject) => {
          const script = document.createElement("script");
          script.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js";
          script.onload = resolve;
          script.onerror = () => reject(new Error("Could not load OCR."));
          document.head.append(script);
        });
      }
      cameraStatus.textContent = "Reading photo…";
      const result = await window.Tesseract.recognize(file, "eng");
      const text = result.data.text.trim();
      if (!text) throw new Error("No text found. Try a clearer photo.");
      input.value = text.slice(0, 5000);
      updateCount();
      cameraStatus.textContent = "Text added. Review it before checking.";
      input.focus();
    } catch (caught) {
      cameraStatus.textContent = caught.message || "Could not read this photo.";
    }
  });
}
