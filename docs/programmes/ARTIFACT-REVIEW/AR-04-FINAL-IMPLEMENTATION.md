# AR-04-FINAL — Implementation record

**Date:** 2026-12-02  
**Status:** Implementation complete in the working trees; live deployment and end-to-end isolated application remain unverified.

## Delivered

- Mission Control proxies Writer validation, explicit approval, apply, undo, and durable proposal-state reads to Workbench.
- Approval/apply/undo require a loopback same-origin JSON browser request. Approval binds the exact proposal, source/replacement hashes, Writer receipt, project, chapter, and expiry.
- Workbench resolves project and chapter paths from Writer's `projects.yaml`, confirms the exact source and unique paragraph, obtains and re-resolves Writer's immutable validation receipt, and delegates mutation and undo to its existing journalled transaction executor.
- Workbench exposes durable proposal state so Review Studio can rehydrate status, validation, and approval after a browser reload. The frontend keeps the explicit approval and separate apply steps.
- The Workbench implementation was integrated into `C:\Projects\workbench` from the existing AR-04A branch working tree. Mission configuration continues to target port 7420.
- The runtime qualification principal is restricted to project `ar04a-r2-isolated-distillation` under `C:\Projects\mission\data\ar04a-r2\books`; the automated apply/undo tests use a separate temporary Git fixture.

## Operator and scope

The isolated qualification route records `qualification_test_principal` with `human_verified: false`; it does not claim cryptographic human identity. The UI requires a deliberate approval confirmation and a separate apply action. Production operator authentication remains a separate requirement.

## Runtime limitation

At verification, the normal Workbench listener on 7420 was unmanaged and did not expose the new Review Studio application routes. Mission's supported process manager refuses to stop unmanaged listeners. The qualification listener on 7426 exposed candidate admission only. No process policy was bypassed, no runtime source was hot-patched, and no live proposal was applied.
