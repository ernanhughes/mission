# AR-04-FINAL — Application and source evidence

## Source identity

Writer registry: `C:\Projects\writer\config\web\projects.yaml`.

Registered qualification chapter: `C:\Projects\mission\data\ar04a-r2\books\distillation\content\books\distillation\06-chapter.md`  
Baseline and final SHA-256: `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.

Registered canonical chapter: `C:\books\distillation\content\books\distillation\06-chapter.md`  
Observed SHA-256: `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.

The registered isolated copy has its own Git repository and clean baseline commit `dad75fc02f240b5fc73b4cd8e4ffad437419c4de`. The implementation test suite exercises mutation/undo in a separate temporary TestClient Git fixture, not the registered on-disk qualification project. The registered isolated chapter remained unchanged. No canonical manuscript bytes changed.

## Execution evidence

The Workbench focused application tests passed the validation → approval → apply → duplicate apply → undo lifecycle, stale-source refusal, receipt-digest validation, same-origin refusal, and durable status readback in a temporary Git fixture with a fake Writer. The live Workbench routes required to apply the retained proposal were not deployed on the active listeners during this run. Therefore no claim is made that the retained proposal was applied to the registered qualification chapter, that ALIVE observed a post-apply change, or that screenshots/downloads were captured.

No editorial generation or critique inference was issued in this completion slice. One independent engineering review was sent through Worker `/v1/work` using GPT-6 Luna; Worker estimated `$0.0103443–$0.0167576` allowance-equivalent, with billing/quota unknown. This remains within the `$5.00` investigation ceiling. See `AR-04-FINAL-INDEPENDENT-REVIEW.md` for the execution reference and findings.
