export type SubmissionDisposition = "known_rejection" | "inspect_duplicate" | "reconcile";

/** Classify whether a failed H6 submission could have crossed dispatch. */
export function classifySubmissionOutcome(status: number | null, code = ""): SubmissionDisposition {
  if (code === "HARNESS_02B_REQUIRED" || code === "WORKER_PREFLIGHT_FAILED" || code === "ENVELOPE_AUTHORIZATION_FAILED") {
    return "known_rejection";
  }
  if (code === "DUPLICATE_SUBMISSION") return "inspect_duplicate";
  if (["WORKER_OUTCOME_UNKNOWN", "WORKER_UNAVAILABLE", "WORKER_HTTP_ERROR", "WORKER_PROTOCOL_ERROR"].includes(code)) {
    return "reconcile";
  }
  if (status === null || status === 0 || status >= 500) return "reconcile";
  return "known_rejection";
}
