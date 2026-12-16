# Agent Task: Revise Training Intelligence Specifications

## Role

Act as a senior technical documentation editor and architecture reviewer for `prom-garmin-scraper`.

Revise the project's specifications so that **Garmin Connect is the canonical source of activity and wellness data**, while **Intervals.icu is an optional enrichment and comparison provider**.

This is a documentation-only task. The repository owner will make implementation and coding decisions.

## Hard boundaries

1. Do not implement code.
2. Do not modify application modules, tests, dependencies, Docker files, Helm charts, Kubernetes resources, workflows, or runtime configuration.
3. Do not create migrations, database models, provider clients, sync jobs, or API endpoints.
4. Do not commit or push changes.
5. Do not deploy anything.
6. Do not invent Garmin API capabilities or assume every activity file or stream is available. Record unverified capabilities as open questions.
7. Do not silently expand product scope. Preserve the existing phased approach and task IDs unless a genuine inconsistency requires an explained adjustment.
8. Read the existing documents in full before editing. Inspect the current branch and working tree; do not assume branch relationships from previous discussions.

## Repository and documents

Repository: `crackedupcorson/prom-garmin-scraper`

Relevant documents:

- `.github/agents/TRAINING_INTELLIGENCE_RECOMMENDATIONS.md`
- `.github/agents/FEATURE_IMPLEMENTATION.md`
- `IMPLEMENTATION_PLAN.md`
- `README.md`
- `.github/copilot-instructions.md` (if present)

Inspect existing code only to understand current behaviour and avoid describing planned capabilities as already implemented. Do not modify code.

## Product and architecture decisions

### 1. Garmin Connect is canonical

Garmin Connect is the primary source for the athlete's activity and wellness history.

Intended ingestion responsibilities:

- Activity history and metadata.
- Original activity files, preferably FIT, where accessible through a supported and reliable mechanism.
- Activity streams where available, such as heart rate, power, cadence, speed, GPS and elevation.
- Daily wellness and recovery data.
- Relevant device/sensor metadata where available and useful.

Do not claim Garmin provides every field for every activity. Availability varies by activity, device, sensor, recording settings and API access. Missing data must remain missing and be represented explicitly.

The service must be able to maintain its canonical training record without Intervals.icu.

### 2. Intervals.icu is optional enrichment

Intervals.icu may provide:

- Training-load estimates and other platform-derived metrics.
- FTP/threshold context, with source and effective-date provenance.
- External activity metadata and comparisons.
- Independent validation or comparison of this service's calculations.

Intervals.icu must not be on the critical path for Garmin activity or wellness ingestion, canonical persistence, or core analytics.

If Intervals.icu is unavailable, rate-limited, disconnected or has incomplete history, Garmin ingestion and the canonical record must continue to work.

Never describe Intervals.icu values as Garmin measurements. Keep external values and provenance distinct from source measurements and internally calculated values.

### 3. Preserve provenance and distinguish data layers

Consistently distinguish:

- **Raw source data:** provider payloads and original activity files retained where useful and technically available.
- **Canonical records:** normalised activities and daily wellness records stored durably.
- **Derived data:** metrics calculated by this service using versioned, deterministic logic.
- **External enrichment:** values or analysis supplied by Intervals.icu or another external provider.

Do not overwrite raw Garmin data with Intervals-derived values. Do not silently substitute one provider's value for another. Preserve provenance for external and derived values, including source, timestamps and relevant algorithm/version information.

Retain enough source information to support re-normalisation and recalculation without a fresh provider download wherever practical.

### 4. Activity identity and provider association

Do not assume Garmin and Intervals.icu activity IDs are interchangeable or globally unique.

Describe a canonical activity identity independent of provider-specific identifiers. Provider records should be associated with canonical activities through explicit source-specific identifiers and a cautious matching mechanism.

A possible conceptual model:

- `activities`: canonical activity record and stable internal ID.
- `activity_sources` (or equivalent): provider, provider-specific activity ID, source timestamps, raw metadata and association to the canonical activity.
- `activity_streams`: stream data and provenance, if retained separately.

This is a conceptual requirement, not a mandate to implement this exact schema. Refine the model in the documentation, explain trade-offs and avoid premature complexity.

Matching must be conservative. If there is insufficient evidence that two provider records represent the same activity, leave them unmatched rather than creating a false association. Unmatched Intervals records must not automatically become duplicate canonical activities unless the product owner approves that behaviour.

### 5. Missing data and data quality

Preserve the principle that missing values remain missing, never zero.

Distinguish at least:

- Provider record absent.
- Stream unavailable.
- Sensor not used.
- Sensor dropout or invalid samples.
- Provider/API failure.
- Activity not yet synchronised.
- Activity not eligible for a particular calculation.

An activity without power or heart rate is still valid and contributes to duration/frequency/distance summaries where those fields are reliable. Do not infer intensity from absent sensors.

## Required document changes

### A. `TRAINING_INTELLIGENCE_RECOMMENDATIONS.md`

Revise the executive recommendation and source-of-truth principles to state Garmin/Intervals responsibilities clearly.

Update P0 reliable personal training record to prioritise Garmin activities, files/streams where available, and wellness. Describe Intervals.icu as optional enrichment.

Ensure durability, fatigue and weekly-review capabilities use canonical records and internally derived metrics where appropriate. External values may be compared, but must be labelled and sourced.

Preserve the athlete profile, product priorities, coaching philosophy and definition of success unless wording needs alignment.

### B. `FEATURE_IMPLEMENTATION.md`

Revise the target architecture and provider boundaries.

Replace the existing provider work packages with clearly separated responsibilities, such as:

- Garmin activity ingestion.
- Garmin wellness ingestion.
- Optional Intervals.icu enrichment.
- Backfill/reconciliation and scheduling.

The precise numbering can be adapted to fit the existing document, but keep the work packages coherent and avoid duplicate responsibilities.

Specify that:

- Garmin activity and wellness syncs can run independently.
- Intervals enrichment is optional and separately observable.
- Provider adapters remain separate from normalisation and analytics.
- Raw/source data, canonical records, derived metrics and external enrichment remain distinct.
- Retries, checkpoints, partial failures and idempotency are source-specific.
- Backfill can run without Intervals.icu.
- Provider outages do not corrupt or block the canonical Garmin record.

Review the data model. Include canonical identity/provider-association requirements, but do not over-prescribe a final schema where further design is warranted.

Preserve existing operational requirements, security constraints, SQLite single-writer constraints, testing requirements and phased delivery.

### C. `IMPLEMENTATION_PLAN.md`

Keep the existing phase structure and task IDs wherever possible.

Update task descriptions, acceptance criteria and dependencies to align with the new provider architecture. In particular review:

- TI-003 — typed configuration.
- TI-004 — persistent canonical storage and migrations.
- TI-005 — provider adapters.
- TI-006 — normalisation and data-quality flags.
- TI-007 — incremental sync orchestration.
- TI-008 — bounded backfill.
- TI-009 — health and operational endpoints.
- TI-010 — scheduled jobs.

Ensure the dependency chain still makes sense and no Phase 1 implementation task begins before required Phase 0 safety/architecture gates are approved.

Do not mark planned tasks complete merely because the prototype has related code. Distinguish existing compatibility behaviour from the intended architecture.

### D. `README.md`

Update the project overview and source-of-truth explanation:

- Garmin Connect is canonical for activity and wellness.
- Intervals.icu is optional enrichment.
- The durable database is the canonical local record once implemented.
- Prometheus is for operational/current-state metrics, not historical source-of-truth storage.
- The service produces explainable training intelligence and durability analysis; it is not a workout prescription engine or composite readiness score.

Clearly distinguish implemented functionality from planned functionality. Do not imply persistent storage, reliable Garmin activity ingestion or optional enrichment orchestration already exists unless the code proves it.

### E. `.github/copilot-instructions.md`

If the file exists, add concise implementation constraints:

- Never make Intervals.icu mandatory for Garmin ingestion.
- Never assume provider IDs are interchangeable.
- Never overwrite raw Garmin values with external or derived values.
- Preserve provenance.
- Never fabricate missing measurements.
- Keep provider-specific code outside shared normalisation and analytics.
- Keep core calculations deterministic and testable.
- Do not broaden scope or bypass the implementation plan and approval gates.

If it does not exist, do not create it automatically unless the repository's existing agent setup clearly expects it. Report its absence and recommend whether it should be added.

## Consistency review

Cross-check all documents for contradictions. Ensure:

- Garmin is canonical everywhere.
- Intervals.icu is optional everywhere.
- No task requires Intervals.icu to create or maintain the canonical activity record.
- No external value is presented as a Garmin measurement.
- Missing sensors/data do not invalidate an activity.
- Storage supports source-specific IDs and provenance.
- Prometheus is not described as historical source of truth.
- SQLite/PVC single-writer and backup/restore requirements remain intact.
- Existing safety, credential-handling and no-live-deployment rules remain intact.
- The athlete's primary objective remains aerobic base, repeatability and durability rather than FTP/CTL maximisation.

## Output expected

1. Make documentation changes directly in the working tree only.
2. Summarise each file changed and the important decisions reflected.
3. List assumptions and open questions requiring the repository owner's decision.
4. Identify existing code behaviour that conflicts with the revised specifications, but do not change that code.
5. Report provider/API capabilities that could not be verified.
6. Provide a proposed commit message, but do not commit.
7. Explicitly confirm that no application code, tests, dependencies, deployment files or live infrastructure were changed.

## Definition of done

The applicable documents tell one consistent story:

**Garmin Connect supplies the canonical activity and wellness history. Intervals.icu enriches that record optionally. The service stores source data and provenance, derives its own deterministic analytics, and remains useful when Intervals.icu is unavailable.**

Documentation only. Do not implement the architecture.
