# Changelog

Each entry is one weekly release of `arii.yaml`, newest first. One Arii MCP catalog serves dev, staging and prod, so an upload changes the tools in every environment at once.

Releases before 3.1.0 were not run as weekly releases. Their entries group the changes merged to `main` in each week, under the spec version `main` held at the end of that week. Some versions were raised more than once in a week, and one week changed the spec without raising it. Both are noted where they happen.

Write the entry in the same PR that raises the version. List the tools added, changed and removed, and any breaking changes. A breaking change is anything that makes a tool call that worked before fail: a removed tool, a removed parameter, a parameter that becomes required, or a narrower limit.

## 13.1.0 — unreleased

Why 13.1.0: the Airia team corrected two descriptions while loading 13.0.0. A file with other text needs its own number. arii-agents' `mcp/version.mjs` counts a changed tool description as minor. No tool, parameter or response field changes. This file replaces 13.0.0, whose own text was never live.

Jira: [AIP-842](https://nicoya.atlassian.net/browse/AIP-842).

### Added

- None.

### Changed

- `list_observations`: a workout count always reads both `Type=Activity` and `Type=DeviceTracking`, and counts each different `workoutGroupId` once across them. 13.0.0 read the second type only when the first count was 0 or a complete list was asked, so 3 workouts stored as `Activity` and 2 stored as `DeviceTracking` could come back as 3. For workouts, `totalCount` is never quoted. Every page of both types is read before a count is called complete. The warning that a count may include the same session twice no longer depends on `workoutGroupSize`: it is for rows from different sources that overlap in time under different ids. ([AIP-842](https://nicoya.atlassian.net/browse/AIP-842))
- `get_observation_samples`: a workout's readings are matched by its `observationId`, so a day's total is not reported as a workout's calories. Copies that share a `workoutGroupId` are one workout, and their values are never added up. ([AIP-842](https://nicoya.atlassian.net/browse/AIP-842))

### Removed

- None.

### Breaking changes

- None.

## 13.0.0 — unreleased

Why 13.0.0: 12.5.0 was already sent to the Airia team, so a file with other text needs its own number, and this release adds three fields to the `list_observations` row. arii-agents' `mcp/version.mjs` counts any change to a response's shape as major, even an added optional field. So the version is major although nothing breaks.

Jira: [AIP-842](https://nicoya.atlassian.net/browse/AIP-842).

### Added

- None.

### Changed

- `list_observations`: says it is the tool to list or count workouts, starting with `Type=Activity`, and when a full list also needs `DeviceTracking`. It says where a workout's activity, duration and intensity are. `totalCount` counts stored rows, so a workout recorded by several sources can be counted more than once. Copies share a `workoutGroupId` only when their start and end times match within 2 seconds. The agent warns about a double count when rows are grouped, and when workout rows from different sources overlap in time. When a `Type=Activity` count is 0, or the user asks for a complete list, it also reads `Type=DeviceTracking` and counts only the rows with a `workoutGroupId`. ([AIP-842](https://nicoya.atlassian.net/browse/AIP-842))
- `get_observation_samples`: never used to list or count events. `maxSamplesPerMarker` is no longer "always set": it is left unset when one reading per event is needed, such as each workout's calories, because a cap keeps only the newest reading. ([AIP-842](https://nicoya.atlassian.net/browse/AIP-842))
- `ObservationDto` declares `workoutGroupId`, `isWorkoutGroupPrimary` and `workoutGroupSize`, which the API already returns. ([AIP-842](https://nicoya.atlassian.net/browse/AIP-842))

### Removed

- None.

### Breaking changes

- None.

## 12.5.0 — unreleased

Why 12.5.0: 12.4.0 was already sent to the Airia team for loading, so their corrections to it go out under a new number rather than as a second, different 12.4.0. arii-agents' `mcp/version.mjs` counts a changed tool description as minor. No tool, parameter or limit changes.

Jira: [AIP-820](https://nicoya.atlassian.net/browse/AIP-820).

### Added

- None.

### Changed

- `get_dependents`: "Bearer only: under API Key it returns 401." is in the operation description. It was only on the 401 response, which the gateway does not show to the model (Airia, 2026-12-08). ([AIP-820](https://nicoya.atlassian.net/browse/AIP-820))
- `search_product_guide`, `get_product_guide_page`: only a `status` of `coming-soon` or `planned` says the feature may not be in the clinic yet; a null `status` says nothing, so no warning. Both warned on any `status` other than `live`, so a page with no status was warned about too: `get_product_guide_page` since it was added in 12.1.0, `search_product_guide` since 12.2.0 widened it from `coming-soon` or `planned`. The Airia team asked for the narrower wording on both (2026-12-08). ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))

### Removed

- None.

### Breaking changes

- None.

## 12.4.0 — unreleased

Why 12.4.0: 12.3.0 is already on `main`, and this release adds a tool. arii-agents' `mcp/version.mjs` counts an added tool as minor. Nothing existing changes.

Jira: [AIP-820](https://nicoya.atlassian.net/browse/AIP-820).

### Added

- `get_dependents` (`GET /api/v2/DependentProfile/all`): the dependents the signed-in person guards or manages, each with the `dependentUserId` to read their data. Arii chat needs it to answer a guardian who asks about their child from their own profile: until now it read the guardian's own record and presented it as the child's. The endpoint already exists in arii-api and takes the caller from the session; the API decides who may read a dependent. ([AIP-820](https://nicoya.atlassian.net/browse/AIP-820))

### Changed

- `Users` tag description names `get_dependents`.

### Removed

- None.

### Breaking changes

- None.

## 12.3.0 — unreleased

Why 12.3.0: 12.2.0 is already on `main` and released (v12.2.0, 2026-12-01), and this release changes the description of `search_product_guide` and the summaries of both product guide tools. arii-agents' `mcp/version.mjs` counts a changed tool description as minor. No tool, parameter or limit changes.

Jira: [AIP-822](https://nicoya.atlassian.net/browse/AIP-822).

### Added

- None.

### Changed

- `search_product_guide`: when nothing fits, say the answer is not in the product guides, no longer "the Nicoya guides". Its summary and description say "the product guide" and "the app" instead of "the Nicoya product guide" and "the Nicoya app". One catalog serves Nicoya and HeadsUp, so the HeadsUp chat read the Nicoya wording too and could pass it on to a Heads Up user. The chat's own prompt already says "The product guides don't cover X." since chat 5.54.0 ([AIP-816](https://nicoya.atlassian.net/browse/AIP-816)). ([AIP-822](https://nicoya.atlassian.net/browse/AIP-822))
- `get_product_guide_page`: its summary says "the product guide", no longer "the Nicoya product guide". The `ProductGuide` tag says "the app's help pages". ([AIP-822](https://nicoya.atlassian.net/browse/AIP-822))

### Removed

- None.

### Breaking changes

- None.

## 12.2.0 — unreleased

Why 12.2.0: 12.1.0 is already on `main`, and this release changes two tool descriptions. arii-agents' `mcp/version.mjs` counts a changed tool description as minor. No tool, parameter or limit changes.

Jira: [AIP-697](https://nicoya.atlassian.net/browse/AIP-697).

### Added

- None.

### Changed

- `search_product_guide`: search both kinds for every question, help pages (`kind=academy`) and Academy course lessons (`kind=course`), and pick the page about the exact thing asked from both lists; `score` compares results only within one list, and when nothing in either list is about the exact thing asked (or both are empty) it searches both kinds once more, then says the answer is not in the Nicoya guides and gives no steps, not even a related page's. Each result's fields now name `kind`, and any `status` other than `live` gets the "may not be in your clinic yet" note, as `get_product_guide_page` already said. It said to search the help pages first and the lessons only when the help pages had nothing. The AIP-698 chat prompt (chat 5.42.0, not merged yet, arii-agents#95) says to search both, and the agent sometimes followed the tool instead: on TEST CLINIC 37 (nicoya dev, 2026-11-25), "Where do I find documents I've filed away?" skipped the lessons in 3 of 4 runs and missed "Show filed", which only the lesson has. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- `get_product_guide_page`: read the page picked with its `slug` and the `kind` that search result carries. "The same `kind`" was ambiguous once both kinds are searched, and reading a lesson as a help page answers 404. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))

### Removed

- None.

### Breaking changes

- None.

## 12.1.0 — unreleased

Why 12.1.0: 12.0.0 is already on `main`, and this release adds two tools. arii-agents' `mcp/version.mjs` counts a new tool as minor.

Jira: [AIP-697](https://nicoya.atlassian.net/browse/AIP-697).

### Added

- `search_product_guide`: searches Nicoya's help pages (`kind=academy`, the default) or Academy course lessons (`kind=course`) for how the app works, best match first. Optional `audience` (`patient` for a patient) and `limit` (1 to 10, 10 by default). `q` takes English key words only, never a patient's details (they travel in the URL). Each result has the page's `slug`, `kind`, `title`, app path, plans, status, videos and a matched excerpt. Backed by `GET /api/v1/content-pages` (arii-api #3612). ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- `get_product_guide_page`: reads one whole page by its `slug`: the steps, app path, plans, status, videos, related pages and the Academy course link. Backed by `GET /api/v1/content-pages/{slug}`. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- Both are read-only and hold no patient or clinic data: the same pages serve every clinic.

### Changed

Descriptions only. The first two bullets restore wording the Airia team corrected by hand in the catalog for 10.0.0; it never reached this file, so 11.0.0, 12.0.0 and 12.1.0 were built without it. The last two apply the same fix to the sibling reads.

- `get_marker_samples_compact_count`: its examples are reading counts. It counts readings from every source, so a day question ("how many days did she log her blood pressure") goes to `readingDays` on the `isPreferredSource` row of `get_marker_averages_compact`, never summed across sources. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- `get_marker_samples_compact_count`: "Bearer only: under API Key it returns 401" is in the operation description, and the overview lists all four compact marker reads as Bearer only. It was only on the 401 response, and mcp-link does not show response text to the model (Airia, 2026-11-23). ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- `get_marker_averages_compact`, `get_marker_samples_compact`: the same Bearer-only line in the operation description; it too was only on the 401 response. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))
- `get_marker_samples_compact`: the `valueAbove`/`valueBelow` example asks for readings over 140, not days. ([AIP-697](https://nicoya.atlassian.net/browse/AIP-697))

### Removed

- None.

### Breaking changes

- None.

## 12.0.0 — unreleased

Why 12.0.0: 11.0.0 is already on `main`, and this release adds a field to the `get_marker_samples_compact` reading. arii-agents' `mcp/version.mjs` counts any change to a response's shape as major, even an added optional field. So the version is major although nothing breaks.

Jira: [AIP-601](https://nicoya.atlassian.net/browse/AIP-601).

### Added

- `get_marker_samples_compact` readings carry `rangeSeverity`: `Borderline` or `OutOfRange`, present only when `outOfRange` is true. It is the printed range's (`referenceRange`) counterpart of `appliedRangeSeverity`. A printed range without graded bands gives only `OutOfRange`. Before this, a reading out of range by its printed range carried no severity, so an agent could not tell a borderline lab result from one far out. ([AIP-601](https://nicoya.atlassian.net/browse/AIP-601))

### Changed

- `get_marker_samples_compact` and `get_marker_samples_compact_count` `select=OutOfRange` say on the tool and on the parameter that borderline readings are included, and that a reading is judged by its printed range when it has one, else by the range that applies to the patient. `rangeSeverity` and `appliedRangeSeverity` tell borderline from further out. ([AIP-601](https://nicoya.atlassian.net/browse/AIP-601))
- `get_marker_samples_compact` and `appliedRangeSeverity` name `rangeSeverity` among the fields that judge the printed range, so the two severities are not read as one. ([AIP-601](https://nicoya.atlassian.net/browse/AIP-601))

### Removed

- None.

### Breaking changes

- None. The new field is optional, so every call that worked before still works. The major version comes from the version rule above, not from a break.

## 11.0.0 — unreleased

Why 11.0.0: 10.0.0 is already on `main`, and this release adds a field to the `get_marker_samples_compact` reading. arii-agents' `mcp/version.mjs` counts any change to a response's shape as major, even an added optional field. So the version is major although nothing breaks.

Jira: [AIP-601](https://nicoya.atlassian.net/browse/AIP-601).

### Added

- `get_marker_samples_compact` readings carry `appliedRangeSeverity`: `Borderline` or `OutOfRange`, present only when `appliedOutOfRange` is true. `Borderline` means the reading is in a graded band next to the normal band of the applied range, such as LDL 100–130 when under 100 is normal. `OutOfRange` means it is beyond the graded bands. The description says to take the verdict from this field, never from the band labels. ([AIP-601](https://nicoya.atlassian.net/browse/AIP-601))

### Changed

- None.

### Removed

- None.

### Breaking changes

- None. The new field is optional, so every call that worked before still works. The major version comes from the version rule above, not from a break.

## 10.0.0 — unreleased

A breaking release: the `get_marker_samples_compact` response changes shape (see Breaking changes).

Why 10.0.0: arii-agents main pinned an 8.0.0, which described a labs-only read arii-api never released, and then a 9.0.0 of this release before it was finished. Since that 9.0.0 the `get_marker_samples_compact` reading changed shape again (`outOfRangeComponent` was added), which is a major change, so this release needs a number above both pinned copies.

Jira: [AIP-239](https://nicoya.atlassian.net/browse/AIP-239), [AIP-539](https://nicoya.atlassian.net/browse/AIP-539).

### Added

- `get_observation_samples` accepts optional `observationId` and repeated `markerTypeIds` query parameters. Agents can read one observation, selected markers, or selected markers in one observation. (#10)
- `get_marker_samples_compact_count` counts the readings `get_marker_samples_compact` returns over all its pages, with the same parameters. When `countCapped` is true the count stopped early, at 1,000 matches or, for a count with `select`, `valueAbove` or `valueBelow`, after judging 5,000 readings, so `count` can be well under 1,000. The description says to report "at least N", N being `count`, and to count again over a narrower window when the exact number matters. New response schema `MarkerSamplesCompactCount`. (AIP-539)
- `get_marker_samples_compact` pages with a cursor: new `cursor` and `limit` parameters (`limit` is 500 when missing, 0 or negative, and at most 500) and a `nextCursor` in the response, null on the last page. A page can be shorter than `limit` and still have a `nextCursor`. A bad cursor, or one sent with different parameters, is a 400 with a plain-text message. (AIP-539)
- `get_marker_samples_compact` readings carry `appliedReferenceRange`, `appliedRangeStatus` and `appliedOutOfRange`: the range that applies to the patient and the reading judged against it. (AIP-366, AIP-539)
- `get_marker_samples_compact` readings with two values, such as blood pressure, carry `outOfRangeComponent`: `First`, `Second` or `Both`, naming which value is out of range. Absent on a one-value reading and when neither value is out of range. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `get_user_marker_types_with_data` takes repeated `tags`, matching any of them, trimmed and ignoring case; `tags=labresult` lists the patient's lab markers. Every tag blank is a 400. (AIP-539)
- `get_marker_samples_compact` readings' `appliedReferenceRange` declares `secondValueSegments`, which arii-api already returns: the bands the second value of a two-value reading (the diastolic on blood pressure) is judged against. `outOfRangeComponent` `Second` refers to these bands, not to `segments`. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))

### Changed

- `get_marker_samples_compact` and `get_user_marker_types_with_data` say how to read many markers: split the ids in list order into groups of up to 20 (ids 1–20, then 21–40), so every id is in exactly one group and none is left out, send `limit=100` for a read across many markers or sources, and send a cursor only with exactly the same other parameters. Seen on AIP139 on 2026-10-30: full 500-reading pages were reported as not retrievable, and ids were dropped when splitting a list. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `get_observation_samples` allows both record dates to be omitted when `observationId` is supplied. Otherwise at least one record date is required. Either date can be sent alone and leaves the other bound open, with or without `observationId`. (#10)
- `get_marker_samples_compact` no longer stops at 500 readings: every reading is reached by following `nextCursor`. `truncated` stays for one release and is true exactly when `nextCursor` is not null; it is deprecated. (AIP-539)
- `get_marker_samples_compact` `rangeStatus` is `L`, `H` or `InRange` (null when not judged), read with the bands for the patient's sex, instead of the band's label. Readings are judged in the unit they are stored in, as `get_marker_summary_compact` judges them. (AIP-539)
- `get_marker_samples_compact` `select=OutOfRange` judges a reading by its printed range when it has one, else by the range that applies to the patient, and counts borderline readings as out of range, so it can return more readings than before. (AIP-366, AIP-539)
- The general pagination guidance describes the cursor read. (AIP-539)
- `get_marker_samples_compact` `limit` no longer declares a default of 500, so the schema doesn't contradict the description's advice to send 100. The API still reads a missing `limit` as 500. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `get_user_marker_types_with_data` says to read a patient's lab groups at most 4 calls at once, with the date window the question needs, or with `latestPerSource` or `takePerSource` when only the latest results matter. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `get_marker_samples_compact` `outOfRange` says that false also means the reading has no printed range that can judge it, and points to `appliedOutOfRange`. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `list_observations` `UserId` says what happens when it is left out: the API reads the caller's own record, so a pre-visit brief for a patient showed the clinician's 21 workouts (AIP139, 2026-10-30). The description says to send it on every patient read. It stays optional, as it is on the API. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- `get_shared_notes` `userId` says the API reads the caller's own shared notes when it is left out. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))
- The "how many" rule in the info section says individual marker readings are counted with `get_marker_samples_compact_count`, never by counting the rows of `get_marker_samples_compact`. ([AIP-369](https://nicoya.atlassian.net/browse/AIP-369))

### Removed

- None.

### Breaking changes

- `get_marker_samples_compact` response changes shape: it adds `nextCursor`, so one call no longer returns every reading up to 500 — a caller has to follow `nextCursor` until it is null. `truncated` now means only "there is another page" and is deprecated. On each reading, `rangeStatus` changes from the band's label to `L`, `H` or `InRange`. (AIP-539)

## 3.1.0 — week of Oct 5–11, 2026 (released Oct 8)

Jira: AIP-381.

### Added

- `get_out_of_range_results` lists a patient's lab results that fall outside their normal range. Each result carries a Low or High flag. The server works the flag out from the range bounds, not from the band's label. Results with no range to judge against come back separately, under `noRange`. The response schemas are new: `OutOfRangeLabResults`, `OutOfRangeLabResult`, `UnjudgedLabResult`, `LabNormalRange` and `AlternateLabRange`. (AIP-331, #14)

### Changed

- `get_dose_history` is paged. New parameters: `pageSize` (1–100; the description says to send 50) and `pageNumber` (0-based). The response carries `hasNextPage`, doses come newest first, and a bad page returns 400. The description now points counts and adherence rates at `get_adherence_stats`. (AIP-396, #19)
- `get_user_symptom_details` returns each symptom's end date. For a record that has only a duration, the end date is the start date plus the duration. The read is paged with `pageNumber`, at most 100 entries per page, newest first. The description no longer says that a missing end date means the symptom is still active. (AIP-334, #20)
- `get_observation_samples`: `pageSize` is now declared as 1–100 (it was 1–1000). The API still accepts up to 1000, but agents keep to 100 so one result stays small. (#19)
- `get_marker_summary_compact`: the description now says `rangeStatus` is the same judgement `get_out_of_range_results` makes. It points to that tool for the range's source and the draw date. In the response schema, `rangeStatus` is declared as `L`, `H` or `InRange`, and null now explicitly means "not judged", never "normal". (#14)
- The top-level guidance sends "flag anything out of range" questions to `get_out_of_range_results`. It also says band labels on `get_observation_samples` are alert levels, not directions. (#14)

### Removed

- None.

### Breaking changes

These affect agents calling the tools. They do not affect the arii-api endpoints.

- `get_dose_history` now declares `startDate` and `pageSize` as required. A tool call that sends neither is not valid against the new schema. The API itself still accepts a call without them.
- `get_observation_samples` declares `pageSize` up to 100. A tool call with a larger page is not valid against the new schema.

### arii-api changes this version relies on

These are merged to arii-api `main`, and every one is on dev.

- The out-of-range read and the bounds-based flag: arii-api #2836, #2837.
- Dose history paging: arii-api #2905.
- Symptom end dates and paging: arii-api #2940.

## 3.0.0 — week of Sep 28 – Oct 4, 2026

`main` moved from 2.0.0 through 2.1.0, 2.2.0 and 2.2.1 to 3.0.0 this week. The 2.1.0 raise (#11) changed nothing but the version number.

### Added

- `get_marker_data_sources` lists, for each of a patient's marker types, every source that holds readings and which one is preferred. (AIP-350, #12)
- `get_marker_averages_compact` and `get_marker_samples_compact` read averages and individual readings from every source, one row per marker and source. (AIP-350, #18)

### Changed

- `get_marker_summary_compact` returns one row per marker and source, from every source. New parameters: `dataSources` and `staleDays`. It is no longer paged, and `pageNumber`, `pageSize`, `requestingUserId` and `skipFallbackData` are gone. An unscoped call is refused with 400. (AIP-350, #18)
- `get_user_journals` and `get_user_symptom_details` take `recordStartDate` and `recordEndDate`: the patient's own calendar days. A plain `startDate`/`endDate` on those reads is a UTC day, so it can miss or add entries near midnight. The older pair stays declared. (AIP-277, #7)
- `get_marker_averages` says what date a weekly chart point carries: the first and last day of its week, not the day of a reading. (AIP-343, #8)
- The marker reads say which source each row came from. A compact summary row no longer claims to carry `availableSources`; the description points to `get_marker_data_sources` instead. (AIP-350, #12, #16)

### Removed

- `get_marker_summary`, `get_marker_averages` and `get_marker_samples`. Each read one source per marker and dropped the rest, so an agent said a marker was not recorded when another device held it. The compact tools replace them. (AIP-350, #18)

### Breaking changes

- The three removed marker tools: an agent that still calls them gets no tool.
- `get_marker_summary_compact` no longer accepts `pageNumber`, `pageSize`, `requestingUserId` or `skipFallbackData`, and an unscoped call is refused.

## 2.0.0 (version not raised) — week of Sep 21–27, 2026

The spec changed this week, but `info.version` stayed at 2.0.0.

### Added

- None.

### Changed

- `get_user_meals` and `get_meal` name the nutrients a meal returns. The new `MealNutritionSample` schema carries `quantityTypeName`, which names each nutrient, so an agent no longer has to guess what a numeric code like 7 or 4 means. (AIP-236, #4)
- `get_user_journals`, `get_dose_history` and `get_user_symptom_details` say a plain `2026-08-28` date works. The old wording told agents a bare date returns 400. (AIP-234, #5)
- `get_observation_samples` declares its response: `PagedObservationSamples`, `ObservationSample`, `AppliedReferenceRange` and `ReferenceRangeSegment`. `appliedReferenceRange.source` is a name (`Platform`, `Org`, `Cohort`, `Patient`), not a number. (AIP-264, #6)

### Removed

- None.

### Breaking changes

- None.

## 2.0.0 — week of Sep 14–20, 2026

The catalog was brought up to what the gateway was already built from (catalog `e77a3c24`), and checked against arii-api `main`. (AIP-236, AIP-297, #2, #3)

### Added

- `get_active_medications_and_supplements`, `get_all_medications_and_supplements`, `get_dose_history` and `get_adherence_stats`: the medication and supplement reads.
- `get_observation_samples`: individual readings for an observation.
- `get_marker_summary_compact`: one row per marker with its current value.

### Changed

- `get_user_marker_types_with_data` becomes the first call for any marker question. It no longer tells agents to avoid reading another person's record, because the API decides access from who is asking. It gains `excludeSkipDailyAggregations`.
- Current-value questions are routed to `get_marker_summary_compact` everywhere, including the closing line of `get_user_marker_types_with_data`. (#3)
- `bulk_search_marker_types` becomes the fallback when the patient's own markers do not match what they asked about.
- `requestingUserId` is no longer required on any read: the API takes the caller from the session.
- `list_observations` gains `MarkerTypeIds`, `RecordStartDate` and `RecordEndDate`. `list_notes` gains `isPrivate`. `get_marker_averages` gains `skipFallbackData`, and `get_marker_samples` gains `filterRawSamples`.
- `get_user_preferences` no longer takes the `X-Access-Context` header.
- Most tool descriptions were rewritten as guidance for agents.

### Removed

- `create_journal`, `create_meal`, `create_medication`, `create_observation` and `create_user_symptom_details`. The catalog is read-only: the app saves a record when a person approves it, so an agent writing directly would create a row nobody approved.
- `get_medication_history`: replaced by `get_dose_history`.
- `lookup_marker_types`: the whole-catalog dump.

### Breaking changes

- The seven removed tools.
- `get_user_preferences` no longer accepts `X-Access-Context`.

## 1.0.0 — Sep 14, 2026

The first Arii MCP spec: 30 tools under the `Arii_MCP` prefix, pointed at `https://dev.api.nicoya.health`. (#1)

- Users: `get_current_user`, `get_user`, `get_user_preferences`.
- Journal: `get_user_journals`, `get_journal`, `create_journal`.
- Meals: `get_user_meals`, `get_meal`, `create_meal`.
- Medications: `get_medication_history`, `create_medication`.
- Notes: `list_notes`, `get_note`, `get_shared_notes`, `list_note_categories`.
- Observations: `list_observations`, `get_observation`, `create_observation`.
- Documents: `get_user_documents`.
- Symptoms: `list_symptoms`, `get_user_symptom_details`, `create_user_symptom_details`.
- Markers: `get_marker_summary`, `get_marker_averages`, `get_marker_samples`.
- Marker types: `list_marker_types`, `get_marker_type`, `lookup_marker_types`, `bulk_search_marker_types`, `get_user_marker_types_with_data`.
