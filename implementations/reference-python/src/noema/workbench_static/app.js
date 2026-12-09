(() => {
  "use strict";

  const frameEditor = document.getElementById("frame-json");
  const inspectButton = document.getElementById("inspect-frame");
  const copyButton = document.getElementById("copy-frame");
  const clearSourceButton = document.getElementById("clear-source");
  const status = document.getElementById("status");
  const report = document.getElementById("report");
  const reportEmpty = document.getElementById("report-empty");

  let canonicalFrame = "";

  function addReportItem(label, value) {
    const item = document.createElement("div");
    item.className = "report-item";
    const term = document.createElement("dt");
    term.textContent = label;
    const description = document.createElement("dd");
    description.textContent = value === null || value === undefined || value === ""
      ? "Not specified"
      : String(value);
    item.append(term, description);
    report.append(item);
  }

  function describeContent(content) {
    if (content.kind === "condition") {
      addReportItem("Content type", "Conditional relation");
      addReportItem("Operator", content.operator);
      addReportItem("Left operand", content.left.predicate.term);
      addReportItem("Right operand", content.right.predicate.term);
      return;
    }

    addReportItem("Content type", "Proposition");
    addReportItem("Predicate", content.predicate.term);
    addReportItem("Predicate language", content.predicate.language);
    addReportItem("Candidate senses", content.predicate.candidate_senses.length);
    addReportItem(
      "Sense resolution",
      content.predicate.is_unresolved
        ? "Ambiguous — no sense selected"
        : content.predicate.selected_sense
          ? content.predicate.selected_sense.sense_id
          : "No sense selected"
    );
    for (const argument of content.arguments) {
      addReportItem("Argument · " + argument.role, argument.value + " (" + argument.kind + ")");
    }
  }

  function renderSummary(summary) {
    report.replaceChildren();
    addReportItem("Frame", summary.frame_id);
    addReportItem("Speaker", summary.speaker_id);
    addReportItem("Speech act", summary.act);
    addReportItem("Polarity", summary.polarity);
    addReportItem("Modality", summary.modality);
    addReportItem("Epistemic status", summary.epistemic_status);
    addReportItem(
      "Attribution",
      summary.attribution
        ? summary.attribution.mode + " · " + summary.attribution.source_participant_id
        : "Direct / not separately attributed"
    );
    describeContent(summary.content);
    addReportItem(
      "References",
      summary.references.length
        ? summary.references.map((reference) =>
            reference.id + ": " + reference.status + (reference.label ? " — " + reference.label : "")
          ).join("; ")
        : "None recorded"
    );
    addReportItem(
      "Uncertainty",
      summary.uncertainties.length
        ? summary.uncertainties.map((item) =>
            item.dimension + ": " + item.note
          ).join("; ")
        : "None recorded"
    );
    addReportItem("Context", summary.context_id);
    report.hidden = false;
    reportEmpty.hidden = true;
  }

  async function inspectFrame() {
    inspectButton.disabled = true;
    copyButton.disabled = true;
    status.textContent = "Validating the NOEMA frame locally…";
    canonicalFrame = "";

    try {
      // Deliberately read only the frame editor. The source-text textarea is
      // not selected, read, transmitted, logged or included in exported data.
      const frameJson = frameEditor.value;
      const response = await fetch("/api/inspect", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: frameJson,
        cache: "no-store"
      });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.error || "Frame validation failed.");
      }
      canonicalFrame = payload.canonical_json;
      frameEditor.value = canonicalFrame;
      renderSummary(payload.summary);
      copyButton.disabled = false;
      status.textContent = "Frame validated. Source text remained in this tab.";
    } catch (error) {
      status.textContent = error instanceof Error ? error.message : "Unable to inspect this frame.";
    } finally {
      inspectButton.disabled = false;
    }
  }

  async function copyCanonicalFrame() {
    if (!canonicalFrame) return;
    try {
      await navigator.clipboard.writeText(canonicalFrame);
      status.textContent = "Canonical NOEMA frame copied. Source text was not included.";
    } catch {
      status.textContent = "Clipboard access is unavailable in this browser.";
    }
  }

  inspectButton.addEventListener("click", inspectFrame);
  copyButton.addEventListener("click", copyCanonicalFrame);
  clearSourceButton.addEventListener("click", () => {
    document.getElementById("source-text").value = "";
    status.textContent = "Source text cleared from this tab.";
  });
})();
