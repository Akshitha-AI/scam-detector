const form = document.querySelector("#message-form");
const messageInput = document.querySelector("#message-input");
const charCount = document.querySelector("#char-count");
const analyzeButton = document.querySelector("#analyze-button");
const clearButton = document.querySelector("#clear-button");
const formError = document.querySelector("#form-error");
const cameraInput = document.querySelector("#camera-input");
const cameraStatus = document.querySelector("#camera-status");
const resultStatus = document.querySelector("#result-status");
const resultTitle = document.querySelector("#result-title");
const resultDescription = document.querySelector("#result-description");
const scoreValue = document.querySelector("#score-value");
const scoreRing = document.querySelector("#score-ring");
const meterFill = document.querySelector("#risk-meter-fill");
const reasonHeading = document.querySelector("#reason-heading");
const reasonList = document.querySelector("#reason-list");
let activeRequest;
let ocrLibrary;

async function readPhoto(file) {
  cameraStatus.textContent = "Loading text reader…";
  if (!ocrLibrary) {
    ocrLibrary = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js";
      script.onload = () => resolve(window.Tesseract);
      script.onerror = () => reject(new Error("Could not load the photo text reader. Check your internet connection and try again."));
      document.head.append(script);
    });
  }

  try {
    const Tesseract = await ocrLibrary;
    cameraStatus.textContent = "Reading photo… this can take a moment.";
    const result = await Tesseract.recognize(file, "eng");
    const text = result.data.text.trim();
    if (!text) {
      cameraStatus.textContent = "No text found. Try a clearer, well-lit photo.";
      return;
    }
    messageInput.value = text.slice(0, 5000);
    updateCharacterCount();
    clearError();
    resetResult();
    cameraStatus.textContent = text.length > 5000
      ? "Text added (limited to 5000 characters). Review it, then check the message."
      : "Text added. Review it, then check the message.";
    messageInput.focus();
  } catch (error) {
    cameraStatus.textContent = error.message || "Could not read that photo. Try another one.";
  }
}

function resetResult() {
  resultStatus.className = "result-status status-idle";
  resultStatus.replaceChildren(
    document.createElement("span"),
    document.createTextNode("Waiting for a message"),
  );
  resultTitle.textContent = "Your result will appear here";
  resultDescription.textContent =
    "Paste a message to see whether it contains common warning signs.";
  scoreValue.textContent = "—";
  scoreRing.style.setProperty("--score", "0deg");
  scoreRing.removeAttribute("data-tone");
  meterFill.style.width = "0";
  meterFill.removeAttribute("data-tone");
  reasonHeading.textContent = "What we look for";
  reasonList.replaceChildren();

  for (const [index, reason] of [
    "Pressure to act quickly",
    "Requests for secrets or money",
    "Suspicious links",
  ].entries()) {
    const item = document.createElement("li");
    item.className = "reason-placeholder";
    const number = document.createElement("span");
    number.textContent = String(index + 1).padStart(2, "0");
    item.append(number, document.createTextNode(reason));
    reasonList.append(item);
  }
}

function updateCharacterCount() {
  charCount.textContent = `${messageInput.value.length} / 5000`;
}

function setLoading(isLoading) {
  analyzeButton.disabled = isLoading;
  form.setAttribute("aria-busy", String(isLoading));
  analyzeButton.classList.toggle("is-loading", isLoading);
  analyzeButton.querySelector(".button-label").textContent = isLoading
    ? "Checking message…"
    : "Check this message";
}

function showError(message) {
  formError.textContent = message;
  formError.hidden = false;
}

function clearError() {
  formError.textContent = "";
  formError.hidden = true;
}

function showResult(result) {
  const score = Math.round(Math.max(0, Math.min(100, Number(result.score))));
  const reasons = Array.isArray(result.reasons)
    ? result.reasons.filter((reason) => typeof reason === "string")
    : [];
  const isHighRisk = score >= 60;
  const isCaution = score >= 30 && score < 60;
  const tone = isHighRisk ? "risk-high" : isCaution ? "risk-caution" : "risk-low";

  resultStatus.className = `result-status ${tone}`;
  resultStatus.replaceChildren(
    document.createElement("span"),
    document.createTextNode(
      isHighRisk
        ? "Strong warning signs"
        : isCaution
          ? "Some warning signs"
          : "Few warning signs found",
    ),
  );
  resultTitle.textContent = result.level || "Check complete";
  resultDescription.textContent = isHighRisk
    ? "This message has several signs commonly associated with scams. Don’t click or share sensitive information."
    : isCaution
      ? "Take a moment to verify this message through a trusted, official channel."
      : "No strong warning signs were detected. This does not guarantee the message is genuine.";
  scoreValue.textContent = String(score);
  scoreRing.style.setProperty("--score", `${score * 3.6}deg`);
  scoreRing.dataset.tone = tone;
  meterFill.style.width = `${score}%`;
  meterFill.dataset.tone = tone;

  reasonHeading.textContent = reasons.length
    ? "Warning signs found"
    : "No warning signs matched";
  reasonList.replaceChildren();

  if (!reasons.length) {
    const item = document.createElement("li");
    item.className = "reason-empty";
    item.textContent = "The detector did not find any of its current warning patterns.";
    reasonList.append(item);
    return;
  }

  for (const [index, reason] of reasons.entries()) {
    const item = document.createElement("li");
    const number = document.createElement("span");
    number.textContent = String(index + 1).padStart(2, "0");
    item.append(number, document.createTextNode(String(reason)));
    reasonList.append(item);
  }
}

async function analyzeMessage(event) {
  event.preventDefault();
  clearError();

  const message = messageInput.value.trim();
  if (!message) {
    showError("Paste a message first so we can check it.");
    messageInput.focus();
    return;
  }

  activeRequest?.abort();
  const request = new AbortController();
  activeRequest = request;
  setLoading(true);
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
      signal: request.signal,
    });
    let payload;
    try {
      payload = await response.json();
    } catch {
      throw new Error("The detector returned an unreadable response. Please try again.");
    }
    if (!response.ok) {
      throw new Error(payload?.error || "The message could not be checked.");
    }
    if (!payload || typeof payload.score !== "number" || !Number.isFinite(payload.score)) {
      throw new Error("The detector returned an incomplete result. Please try again.");
    }
    showResult(payload);
  } catch (error) {
    if (error.name === "AbortError") return;
    showError(
      error instanceof TypeError
        ? "Could not reach the detector. Make sure the local website server is running."
        : error.message || "Something went wrong while checking the message. Please try again.",
    );
  } finally {
    if (activeRequest === request) {
      activeRequest = undefined;
      setLoading(false);
    }
  }
}

if (form) {
  form.addEventListener("submit", analyzeMessage);
  messageInput.addEventListener("input", updateCharacterCount);
  cameraInput.addEventListener("change", () => {
    const [file] = cameraInput.files || [];
    if (file) void readPhoto(file);
    cameraInput.value = "";
  });

  clearButton.addEventListener("click", () => {
    activeRequest?.abort();
    activeRequest = undefined;
    setLoading(false);
    form.reset();
    updateCharacterCount();
    clearError();
    resetResult();
    messageInput.focus();
  });

  document.querySelectorAll("[data-example]").forEach((button) => {
    button.addEventListener("click", () => {
      messageInput.value = button.dataset.example;
      updateCharacterCount();
      clearError();
      messageInput.focus();
      document.querySelector("#checker").scrollIntoView({ behavior: "smooth" });
    });
  });
}
