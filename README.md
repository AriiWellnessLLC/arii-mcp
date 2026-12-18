# Arii MCP Specification

> **Moved.** Since AIP-768 (December 2026) the spec lives in [airia-agents-config](https://github.com/AriiWellnessLLC/airia-agents-config): `mcp/arii.yaml` and its conventions in `mcp/README.md`, its contract tests in `tests/mcp/`. Change the spec there. It has no version or CHANGELOG of its own: each merge there that changes `mcp/` is tagged `v<semver>`, and Create Tag publishes `mcp/<tag>/arii.yaml` and `mcp/latest/arii.yaml` on GitHub Pages. Tenants still use Airia's shared catalog entry; moving them to apps seeded from Pages is AIP-630. The history before the move, and the CHANGELOG, stay here. This repository gets no further changes and is archived by AIP-771.

Source of truth for the Arii Health Platform API schema, published as a Model Context Protocol tool surface for AI agents via the Airia Platform gateway.

## Overview

This repository maintains `arii.yaml`, an OpenAPI 3.0.3 specification for the Arii Health Platform API. The specification is ingested by the Airia Platform, which exposes each operation as a Model Context Protocol (MCP) tool under the `Arii_MCP` prefix.

The specification is authored by hand rather than generated, but it is not authored freely: every operation, parameter, and documented behaviour is derived from merged `arii-api` `main` and verified against it. Nothing is exposed that is not merged. Where the API's own XML documentation disagrees with its runtime behaviour, the behaviour is what this file records.

The surface is **read-only**. No `create_*` or other write operation is exposed: the client writes records when a person approves them, so an agent writing directly would create a row nobody approved and the approval would then save a duplicate.

Descriptions are written for agent consumption and define the supported workflows for identity resolution, biomarker retrieval, observation queries, medication adherence, and clinical notes.

The specification currently defines **35 operations** across **35 paths** and **42 component schemas**, organised into the following domains:

| Tag | Scope |
| --- | --- |
| `Users` | Caller identity, Arii user ID resolution, and the dependents the caller looks after |
| `Journal` | Patient wellness journal entries |
| `Meals` | Meal and nutrition tracking |
| `Medications` | Medication prescriptions and adherence history |
| `Notes` | Clinical and provider notes, including patient-shared notes |
| `Observations` | Labs, activities, assessments, appointments, and summaries |
| `Documents` | Health documents with AI-assisted feature extraction |
| `Symptoms` | Symptom tracking and reporting |
| `Markers` | Current values, trends and individual readings, from every source the person has, and server-flagged out-of-range lab results |
| `MarkerTypes` | Biomarker and metric definitions and lookup |
| `DataDictionary` | Per-user inventory of marker types with recorded data |
| `ProductGuide` | The app's help pages and Academy course lessons: how the app works, the same for every clinic. Names no product, because one catalog serves Nicoya and HeadsUp |

## Authentication

Two schemes are declared, and the choice materially affects how user identifiers are handled.

- **`bearerAuth`** — JWT Bearer, including Airia Platform passthrough. All user-scoped parameters require Arii user IDs. No Airia profile to Arii user translation is performed.
- **`apiKeyAuth`** — API key supplied via the `X-API-Key` header. Some older endpoints auto-translate Airia profile IDs to Arii user IDs under this scheme only. Several newer endpoints do not accept API key authentication.

Three distinct identifiers appear across the platform and must not be interchanged: the Arii user ID (`UserDto.id`), the Airia profile ID (`airiaProfileId`, correlation only), and the Keycloak subject claim.

`get_current_user` returns the requester, never the subject of the question. Under Bearer/passthrough the caller is resolved from the session, so no read here needs `requestingUserId` and `get_current_user` is not a step before a patient read — the patient's Arii user ID comes from the execution context. Under API key, `requestingUserId` is the only identity the API has and the reads that accept it refuse the call without one.

## Environments

The declared server is the Nicoya development environment:

```
https://dev.api.nicoya.health
```

Environment targeting is handled at the gateway. Override the target per environment using the `?u=` query parameter on the gateway URL rather than editing the server block.

## Authoring conventions

Changes to the specification are derived from the `arii-api` implementation — controllers for routes, versioning, and authentication behaviour, and DTOs for field definitions. Follow each parameter all the way to the service or repository that consumes it, and read the controller action rather than its XML documentation. Both matter: several parameters are declared optional in C# and rejected at runtime, some XML comments are stale, and a parameter can bind on a shared request DTO while the action never reads it — `Category` and `LabProvider` bind on the documents read and are silently ignored, so they are deliberately not declared here. Declaring a filter that does nothing is worse than omitting it, because an agent will believe the result was narrowed. When adding or amending an operation, follow the conventions already established in the file:

- `operationId` values are snake_case and become the MCP tool name.
- Every operation declares `x-mcp-annotations` with the applicable hints (`readOnlyHint`, `idempotentHint`).
- Descriptions are written as agent guidance, stating the workflow an operation belongs to and the tools that should precede or follow it.
- Response schemas are declared under `components/schemas` and referenced, never inlined. Coverage is partial: the entity reads (users, journals, meals, symptoms, notes, observations, observation samples, compact marker summary) declare a response schema and the remaining operations document their response in prose. Extending coverage is welcome; adding a schema that has not been checked against the merged DTO is not.
- Enumerated values are serialised as integers by default. A DTO property carrying `[JsonConverter(typeof(JsonStringEnumConverter))]` (or `JsonStringEnumListConverter` for a list) is serialised as member names, and must be declared as a string enum. So is every enum on an action whose `JsonResult` options add `JsonStringEnumConverter`. Check the property, not the enum type: the same enum can be an integer on one DTO and a string on another. Property names are camelCase either way.

The `get_user` operation is the reference implementation for block structure and description style.

## Validation

Validate the specification before opening a pull request:

```bash
npx @redocly/cli lint arii.yaml
```

Check the observation sample tool's query and response contract using a JSON bundle:

```bash
npx @redocly/cli bundle arii.yaml --output /tmp/arii-contract.json
ARII_OPENAPI_BUNDLE=/tmp/arii-contract.json python3 -B -m unittest discover -s tests -v
```

These checks use Python's standard library. They validate the catalog, not live API
filtering or gateway ingestion.

Confirm every declared route still exists on the API before merging. A route that answers `401` exists and requires authentication; a `404` means the operation is not there:

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://dev.api.nicoya.health/api/v2/MarkerType
```

## Releasing

`arii.yaml` is uploaded to the Arii MCP catalog by hand, and one catalog serves dev, staging and prod.
After an upload, run the **Release** workflow with the commit that was uploaded (default `main`), with
dry run unticked (a dry run, the default, shows what it would create and creates nothing). It
tags that commit `v<info.version>` and publishes a GitHub Release, so the spec can always be checked
out exactly as it went out. The notes are built from git: the spec version since the last published
release and every PR merged in between (`since` names the older commit to compare with instead). Fill in the release's
`Deployed:` line with the upload date. Running it again for the same version changes nothing.
