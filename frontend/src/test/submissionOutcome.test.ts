import { describe, expect, it } from "vitest";
import { classifySubmissionOutcome } from "../features/harness/submissionOutcome";

describe("Harness submission outcome contract", () => {
  it("keeps known pre-dispatch rejections out of the ambiguous state", () => {
    expect(classifySubmissionOutcome(409, "HARNESS_02B_REQUIRED")).toBe("known_rejection");
    expect(classifySubmissionOutcome(503, "WORKER_PREFLIGHT_FAILED")).toBe("known_rejection");
    expect(classifySubmissionOutcome(503, "ENVELOPE_AUTHORIZATION_FAILED")).toBe("known_rejection");
  });

  it("requires duplicate inspection and reconciles outcomes that may have dispatched", () => {
    expect(classifySubmissionOutcome(409, "DUPLICATE_SUBMISSION")).toBe("inspect_duplicate");
    expect(classifySubmissionOutcome(504, "WORKER_OUTCOME_UNKNOWN")).toBe("reconcile");
    expect(classifySubmissionOutcome(0, "network_error")).toBe("reconcile");
  });
});
