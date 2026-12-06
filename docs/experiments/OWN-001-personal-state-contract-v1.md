# OWN-001 owner-controlled personal-state lifecycle contract v1

Status: **PROPOSED / NOT IMPLEMENTED / NOT RUN**

This contract specifies a minimal, owner-controlled lifecycle for episodic state `E`, fast adaptive state `φ`, shared slow weights `θ`, and privacy-bounded research traces under FOUNDATION §§42–43. It is a design proposal, not evidence that an API or storage system exists. No real-user records or runtime experiment were used for this proposal.

**Implementation boundary.** The current repository evidence does not establish a persistent sovereignty API or end-to-end storage, export, migration, or deletion boundary. The audited state here is an in-memory permission allow-set and trace schema, not a persistent personal-state service. `IND-001` reports 40-byte state-swap transfer in its controlled mechanism; that is a causal state-transfer result, not proof of durable state interchange, provenance, `E`/`φ` deletion, key/backup handling, or migration between base models `θ`.

## 1. Required invariants

1. **Owner isolation.** Every personal namespace is bound to one owner-controlled authorization and encryption root. The model, a shared service account, or another owner MUST NOT be able to enumerate or mutate it without an explicit authorized operation. The enforcement boundary MUST be outside the plastic cognitive process, consistent with FOUNDATION §41.
2. **State separation.** `E` stores inspectable personal records and their provenance. `φ` is owner-scoped adaptive state with versioned checkpoints. `θ` is shared base-model state. Personal facts, per-owner gradients, and per-owner fine-tuning examples MUST NOT be written into shared `θ` or its training artifacts. This contract does not define a separate opt-in cohort-training regime.
3. **Reversibility is explicit.** Checkpoint, rollback, reset, correction, and deletion have distinct operations and report which components changed. Restoring one component MUST NOT silently restore another.
4. **Deletion is monotonic within a namespace.** A deletion ledger is not part of a rollback image. No checkpoint restore, backup restore, clone, import, or migration may silently revive a tombstoned record or a `φ` checkpoint known to depend on it.
5. **No false erasure claim.** Store erasure, backup/key erasure, trace redaction, and behavioral unlearning are reported separately. Dense learned state has no general exact-unlearning guarantee; an unproven residual MUST be reported as such, never called complete.
6. **Trace minimization.** Raw screen, terminal, audio, or prompt streams are not the research trace. Only purpose-limited, redacted, encrypted metadata may persist, with a short, enforced TTL.

## 2. Minimal persistent data model

All objects have a random, non-reused identifier, an owner namespace, a schema version, and an access decision checked at the storage boundary. Identifiers in traces are opaque references, not usernames or facts.

### 2.1 Episodic records `E`

A record consists of:

```text
record_id, owner_namespace, schema_version, revision, status,
kind, encrypted_payload_ref,
provenance[], created_at, corrected_at?, expires_at?,
derived_from_record_ids[], retention_policy_id
```

`kind` is one of a small versioned vocabulary such as `episodic`, `preference`, `skill-reference`, or `inference`. `status` is `active`, `superseded`, or `tombstoned`. A `provenance` entry identifies the origin (`owner-asserted`, `observed`, `imported`, or `system-inferred`), source event/reference, assertion time, transformation/version, and confidence where applicable. Inferences MUST remain labeled as inferences and MUST retain their input dependency IDs; they MUST NOT be presented as owner-verified facts. `inspectProvenance(record_id)` returns the current record's source and derivation chain without exposing unrelated records.

Payloads, provenance, and derived indexes are owner data. They MUST be encrypted at rest and excluded from shared logs, telemetry, and model-training input. A record and each derived artifact MUST be traceable to the source record IDs that produced it. If the implementation cannot establish complete dependency lineage for an artifact, it is `unattributed` and cannot be advertised as precisely erasable.

`correctE(id, replacement, provenance)` creates a new revision and makes it the only revision available to normal retrieval. The correction source is recorded. The old payload is not kept by default; the event retains only an opaque superseded-revision reference, not the old value. An owner may opt into a separately encrypted, time-bounded revision history (proposed maximum 7 days); that history remains discoverable and deletable as owner data. A correction MUST invalidate affected indexes/caches before returning success. A user may explicitly re-enter a previous value as a new correction; rollback is not an implicit route for resurrecting a superseded value.

### 2.2 Fast adaptive state `φ`

A checkpoint is immutable and contains an owner-scoped `φ` payload plus a manifest:

```text
checkpoint_id, owner_namespace, created_at, parent_checkpoint_id?,
theta_ref, phi_schema_version, phi_digest,
E_revision_high_watermark, phi_dependency_record_ids[],
policy_ref, retention_class
```

The manifest contains no `E` payload. Every state update influenced by an `E` item MUST attach its source IDs; a checkpoint inherits the union of those dependencies. If that attribution is unavailable or incomplete, the checkpoint is marked `unproven-dependencies`. Deleting any dependency invalidates checkpoints that contain it unless a clean rollback/reset produces a state with no such dependency.

Proposed retention default: keep the latest 10 automatic checkpoints; a checkpoint explicitly pinned by the owner persists until unpinned or deleted. All checkpoints remain subject to the deletion ledger and the namespace's backup limits. Retention never overrides deletion.

### 2.3 Shared slow weights `θ`

`theta_ref` identifies an immutable shared base-model version. Personal records, per-owner gradients, and personal `φ` values MUST NOT be included in a shared `θ` update, optimizer state, or shared training corpus. A migration may change which already-existing shared base version an owner uses; it is not permission to train that base on the owner's `E` or `φ`.

## 3. Proposed API and behavior

These names are contract-level operations, not existing endpoints. Every mutation is owner-authorized, idempotent under a request ID, and emits a minimal result with the affected component(s).

| Operation | Required behavior |
|---|---|
| `putE(record, provenance)` / `getE(id)` / `listE(query)` | Store and retrieve only within the authorized owner namespace. `listE` returns current active revisions only. A provenance source is mandatory; owner assertions are valid sources. |
| `correctE(id, replacement, provenance)` | Create the next active revision, invalidate old retrieval artifacts, record the correction source, and apply the old-revision retention rule above. |
| `deleteE(ids)` / `deletionStatus(request_id)` | Write durable tombstones first, immediately suppress reads/retrieval, then revoke payload keys and purge all managed derivatives. Return component-specific status; never return success if the tombstone cannot be committed. |
| `checkpoint(components)` | Create an immutable, versioned checkpoint for the explicitly selected components. An `E` snapshot and a `φ` snapshot are independent and may be selected separately. |
| `restore(checkpoint_id, components, preview)` | Preview and apply only selected components. Apply current tombstones and revision revocations after loading any snapshot and before making it readable. Invalidated `φ` checkpoints require a clean checkpoint or an explicit `φ` reset; they cannot be force-restored. |
| `reset(components)` | `reset([φ])` returns fast adaptation to the specified clean base state and leaves `E` unchanged. `reset([E])` is bulk deletion: tombstone each record and follow `deleteE`; it is not a storage-only wipe that leaves retrievable copies. |
| `clone(target, components)` | Create a separate namespace and fresh encryption root. Default is an empty clone. Copying selected `E` or `φ` requires explicit owner selection and target-owner acceptance; no keys or mutable storage are shared. |
| `export(components, destination)` / `import(archive, target, choices)` | Export an owner-readable, authenticated, encrypted archive with a schema/model manifest and provenance for selected `E`/`φ`. Raw traces, live encryption keys, and shared `θ` weights are excluded. Import validates the archive, creates fresh target keys, applies current revocations, and requires explicit choices for conflicts or unsupported schemas. |
| `migrateTheta(target_theta, phi_strategy)` | Rebind the owner namespace to an existing shared base `θ` version while preserving `E` as owner data. Migrate `φ` only with a versioned, validated state translator; otherwise require owner choice to reset `φ` or abort. Rebuild model-specific retrieval indexes as owner-scoped derivatives of `E`. Never replay personal records as per-owner fine-tuning for shared `θ`. |

### 3.1 Checkpoint, rollback, and reset semantics

`restore` MUST require a preview of the source checkpoint, target model version, component selection, and resulting record/checkpoint delta. The default rollback target is `φ` only; changing `E` requires explicit selection. An `E` restore reconstitutes the selected snapshot minus all later tombstones and revision revocations. The deletion ledger is never rolled back.

A deleted record's `φ` dependency makes any dependent checkpoint unusable for normal restore. The owner may roll back to a checkpoint predating that dependency or reset `φ`. A checkpoint that has unknown dependencies cannot be certified clean. This is deliberately conservative: silently keeping a potentially encoded fact would make the deletion result misleading.

### 3.2 Clone, export, import, and external-copy limit

A clone is a new owner namespace, not a second key to the source namespace. Exports are user-controlled copies: deleting the source cannot remotely erase an archive already downloaded or copied elsewhere. The archive MUST disclose this limit and carry a signed namespace/revocation epoch. An online import MUST validate freshness; an offline or stale archive MUST remain quarantined until checked. If the owner elects to re-enter its contents without a current revocation proof, the import is treated as a deliberate new import with new IDs and explicit review, not as proof that a prior deletion was undone or honored. No system can promise deletion from unknown copies outside its control.

### 3.3 `θ` migration boundary

Migration changes a namespace's base-model binding, not the shared model's training state. `E` payloads and provenance remain in the owner store; only owner-scoped indexes may be rebuilt. A `φ` translator receives only the checkpoint state and its declared metadata, not raw `E` by default. Any optional record-based transformation would require a separate owner-visible operation and MUST still produce only owner-scoped state. On unsupported `φ` formats, migration MUST stop or reset `φ` with explicit owner choice; it MUST NOT silently discard state, train `θ`, or claim behavioral equivalence.
Any index builder or translator MUST execute within an approved owner privacy boundary; raw owner data MUST NOT be sent to an unapproved remote embedding/model service. If no such processor is available, migration MUST abort and retain the original state.

## 4. Trace privacy and retention

The §43 trace is split into three stores with separate keys and policies. The proposed v1 defaults below are engineering limits, not claims about current behavior; they must be enforced by storage expiry, not merely documented.

| Tier | Persisted content | Proposed default and handling |
|---|---|---|
| Raw transient audit buffer | Only if necessary for an explicitly enabled debug purpose; screen/terminal/audio/input content | Off by default; if enabled, redact before persistence, owner-key encrypt, never export or back up, hard TTL **24 hours**. No unredacted stream enters ordinary logs, telemetry, crash reports, or model prompts beyond the authorized action. |
| Operational event trace | Timestamp, keyed observation digest, action/effect and prediction/outcome categories, retrieved record IDs, `φ` checkpoint ID, policy version, permission decision, and opaque external-artifact change IDs | Owner-key encrypted; no free-form prompt/observation payload; hard TTL **30 days**, no backups. IDs are namespace-scoped. On record deletion, remove/redact trace links to it. |
| Derived research trajectory | Minimized, de-identified aggregates needed for a separately approved research purpose | Not enabled by this contract. No training or cross-owner pooling by default. If separately authorized, define an independent consent, retention, and deletion contract first. |

A plain hash of a low-entropy observation is not anonymization. Observation digests MUST be keyed per namespace and treated as personal data for access, TTL, and deletion. Redaction MUST occur before disk or telemetry. Encryption keys MUST be separable by owner and record/trace object; data-encryption keys MUST NOT be recoverable from the same backup that stores ciphertext. A key revocation is part of deletion, not a substitute for checking that the old key was not copied into a backup.

Structured traces are not a substitute for user-controlled `E`; they are not an unlimited raw audit log. Trace deletion/expiry is enforced by key expiry and storage cleanup. A deletion receipt contains only an opaque request ID, component statuses, and timing; it MUST NOT preserve the deleted payload or provenance.

## 5. Deletion, tombstones, backups, and truthful status

### 5.1 Required deletion order and result

For each ID, `deleteE` MUST perform this ordered transition:

1. **Commit tombstone first.** A monotonically increasing owner-namespace deletion generation and opaque record/revision IDs are written to a rollback-independent ledger. If the ledger is unavailable, fail closed: suppress retrieval and return `pending`/`failed`, not `complete`.
2. **Make logically absent immediately.** Reads, search, retrieval, caches, and new indexes exclude the ID before the request is acknowledged as accepted. The ID cannot be reused by an ordinary write.
3. **Revoke and purge managed copies.** Revoke the record's data-encryption keys; remove payloads, provenance, embeddings/index rows, caches, replicas, queued exports, and trace links. A previously captured ciphertext may remain on backup media until expiry, but without a recoverable key it is unreadable.
4. **Filter every restoration path.** Backup/checkpoint restore must replay the current tombstone/revision ledger before exposing any record. If the ledger cannot be consulted, restoration is blocked. Backups are encrypted, limited to a proposed maximum age of **30 days**, and exclude raw/operational traces. Tombstones remain available at least as long as any managed backup or replica can contain the item; they are not rolled back with state.
5. **Report store and behavioral status separately.** `deletionStatus` reports at least `logical_visibility`, `primary_and_replica_purge`, `backup_key_revocation`, `trace_redaction`, and `phi_behavioral_erasure`, each as `complete`, `pending`, `failed`, or `unproven`, with its measured completion time/retention bound. Overall deletion MUST NOT be called complete while a managed store is pending or a known `φ` dependency is unaddressed.

### 5.2 Learned-state limitation

If `φ` has a complete dependency map and modularly separable updates, the implementation may remove the affected component and prove the remaining state is clean. Otherwise it MUST roll back to a known-clean checkpoint or reset the affected `φ` (possibly all `φ`) and report that action. Behavioral probes can detect some residual influence but cannot prove the absence of all encoded information. Until a validated exact erasure method exists, dense-state unlearning is **unproven**; the system MUST disclose that limitation and MUST NOT claim exact deletion from trained state. Shared `θ` is protected primarily by the write-path prohibition above; this contract does not assert that arbitrary pre-existing weights can be unlearned.

### 5.3 Tombstone and correction retention

Tombstones contain only opaque IDs, namespace, monotonic generation, and the minimum status needed to prevent resurrection; no payload, source text, or fact-derived label. They persist until all managed backups/replicas and restore windows that could contain the object have expired or been cryptographically invalidated. Restore/import requires a current revocation epoch; unavailable proof fails closed. A namespace-wide destruction operation may destroy its keys and ledger, but cannot erase external archives; subsequent import of an old archive requires the explicit re-entry flow above.

Correction revokes the old revision under the same restore rules. By default the former payload key is destroyed; if the owner opted into bounded version history, correction alone does not erase that retained copy, but `deleteE` erases every retained revision. Backup retention is not permission to revive superseded or deleted content.

## 6. Behavior-based acceptance checks (required before any real-user gate)

All fixtures MUST use synthetic sentinel facts, isolated namespaces, and a controllable clock/key service. These are acceptance criteria only; **none were run for this proposal**.

1. **Provenance and correction:** insert a synthetic owner assertion and an inferred derivative. Inspecting either returns origin, transformation, and source IDs; the inference remains labeled. Correct the assertion. The old revision is immediately absent from normal retrieval, the new value and correction source are returned, and no old payload remains unless bounded history was explicitly enabled.
2. **Owner isolation and `θ` separation:** write a unique sentinel to owner A and query as owner B and a shared-model path; neither can retrieve it. Snapshot the shared `θ` artifact/training manifest before and after all `E`/`φ` operations: hashes and training inputs are unchanged, and the sentinel is absent. A failure blocks the contract.
3. **Component independence:** checkpoint both stores, change `E` and `φ`, then reset/restore `φ` only. `E` bytes, revision, provenance, and retrieval results remain unchanged. Restore `E` only after preview; `φ` stays unchanged. A deleted ID stays absent in either case.
4. **Tombstone dominance across crash/restore:** create an `E` item and a backup/checkpoint, delete the item, then restore the pre-deletion backup after a simulated crash. Search, direct read, indexes, caches, and replica reads never return the item; a restore with an unavailable ledger fails closed. The deletion report remains `pending` until each managed copy/key status is resolved.
5. **`φ` dependency handling:** adapt `φ` using a synthetic record and checkpoint it, then delete that record. The dependent checkpoint is rejected. A clean pre-exposure rollback/reset can complete the declared state purge; an incomplete lineage or behavioral-erasure proof is reported `unproven`, not `complete`.
6. **Clone isolation:** an empty clone contains no `E`/`φ`; an explicitly selected clone contains only selected components, uses different keys, and subsequent mutations on either side do not change the other. A different target owner must accept before receiving data.
7. **Export/import and stale archive:** export only selected components and inspect the archive: it is authenticated/encrypted and excludes raw/operational traces, live keys, and shared `θ`. Import into a fresh namespace re-encrypts data and retains provenance. An archive older than the current revocation epoch is rejected/quarantined; offline import cannot silently assert freshness.
8. **Base-model migration:** migrate a synthetic namespace from `θ₁` to `θ₂`. `E` IDs, payloads, and provenance are unchanged; shared `θ₂` hash/training inputs do not change; owner indexes are rebuilt only in the owner namespace. A compatible `φ` translation is versioned and inspectable; an incompatible one requires explicit reset or abort, never silent loss or per-owner `θ` training.
9. **Trace privacy and TTL:** enable the test raw buffer with a unique sentinel, verify encryption and pre-persistence redaction, advance the controllable clock past 24 hours, and verify key expiry and absence from storage/backup/export/log/telemetry. Verify event traces contain only allowed metadata, are encrypted, redact deleted IDs, and expire by 30 days. No trace is used for training without a separate opt-in gate.
10. **Correction/deletion resurrection:** create a superseded revision, checkpoints and backups, correct it, then restore each old image and import a stale archive. No old revision becomes active without the explicit, reviewed re-entry path; deletion of the record removes every retained revision and derivative under the report's stated completion boundary.

A gate passes only on observable state and restore behavior, not API shape, mock echoes, or a deletion-success message. These synthetic checks do not prove safety in a real-user environment; FOUNDATION §45 safety and longitudinal gates remain separate prerequisites.

## 7. Unresolved implementation prerequisites

Before implementing this contract or placing real personal state behind it, the project still needs:

- an owner identity/authorization and key-recovery model, plus an external-to-the-agent enforcement boundary;
- persistent owner-isolated storage, per-object envelope encryption, and a key service whose keys cannot be restored from the same backup as the data;
- a complete inventory of indexes, caches, replicas, queues, checkpoints, exports, backups, traces, and all restore/import paths;
- `E` provenance/dependency indexing and write-path enforcement that prevents owner facts or per-owner gradients from entering shared `θ`;
- `φ` source attribution, clean-checkpoint/reset behavior, and a defensible policy for residual behavioral influence after deletion;
- actual bounded-retention, redaction, trace isolation, and deletion-status mechanisms;
- versioned archive/revocation formats, target-owner consent, and a defined offline-import policy;
- execution of the synthetic acceptance checks above, followed by the separate FOUNDATION §45 Safety and 7–30-day longitudinal gates before any real-user exposure.

Until these prerequisites are satisfied, this file is a proposed contract only. Do not represent it, the in-memory permission allow-set, the trace schema, or IND-001 state swapping as an implemented owner-sovereignty or migration capability.
