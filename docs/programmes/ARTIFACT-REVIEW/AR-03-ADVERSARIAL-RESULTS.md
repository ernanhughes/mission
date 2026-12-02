# AR-03 — Adversarial results

## Checked in the focused UI loop

- Existing source selection remains body-relative and honors the renderer's tested Unicode/CRLF mapping.
- The selected source, complete-file SHA, source capture, and body-relative offsets are labelled separately.
- Manual revisions compare against the original and can only be exported as a suggestion file.
- AI generation and critique controls are disabled when route eligibility is unknown.
- The manual draft is partitioned by source identity and selection and clearly labelled browser-session-only.
- The selected-text digest is recorded separately from the complete-file digest; source key includes capture identity/mode.
- Export fences expand when selected or replacement text contains backticks, and the focused unit check covers this case.
- Existing Review Studio artifact/source mismatch and malformed-source tests remain in the focused suite.

## Not accepted or not exercised

No live Worker request was eligible, so candidate ordering, delayed/out-of-order model responses, malformed model output, critic independence, model cost, and Worker failure handling were not live-tested. There are no fabricated results. Same-text/different-revision, duplicate paragraph, prompt injection, protected-token preservation, draft/current-source mismatch at export, and exact edits-file parser acceptance still need dedicated adversarial tests before AI or canonical apply can be accepted.

No edits-file apply script was invoked.
