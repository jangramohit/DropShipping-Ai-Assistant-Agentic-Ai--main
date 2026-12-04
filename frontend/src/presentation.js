// Keep infrastructure details out of the customer experience.
export function serviceMessage(message) {
  const text = String(message || "Something went wrong. Please try again.");
  if (
    /groq|api.?key|credentials|model access|model availability|backend\/|MODEL_MODE|GROQ_MODEL/i.test(
      text,
    )
  ) {
    return "Research is temporarily unavailable. Please try again later.";
  }
  if (/failed to fetch|networkerror|backend|port 8000/i.test(text)) {
    return "We couldn’t connect. Please check your connection and try again.";
  }
  return displayCopy(text);
}

export function displayCopy(value) {
  return String(value || "")
    .replace(/\s*\(demo\)/gi, "")
    .replace(
      /Deterministic demo response; no model call\./gi,
      "Illustrative research based on sample data.",
    )
    .replace(/Live model response\./gi, "Research completed.")
    .replace(/simulated order/gi, "order preview")
    .replace(/synthetic/gi, "sample")
    .replace(/\bdemo\b/gi, "sample")
    .replace(/Groq/g, "research service");
}
