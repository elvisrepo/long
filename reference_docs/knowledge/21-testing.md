## 6. Testing

- Client IP behind CloudFront (2026-12-24): `tests/test_client_ip_throttling.py`
  models the viewer/CloudFront/Nginx `X-Forwarded-For` chain. Spoofed leading
  entries and changing edge IPs share one viewer's per-IP limit; different viewers
  keep separate limits. With `NUM_PROXIES` unset the same requests returned
  `[202, 202, 202, 202]` (bypass reproduced); `test_prod_settings.py` pins
  `NUM_PROXIES == 2` alongside the deny-by-default permission class.
- Review hardening (2026-12-24): `tests/test_api_permission_defaults.py` proves an
  unannotated `APIView` returns 401 and that only allowlisted API routes are public.
  AI tests cover one pending job per account (409), other accounts unaffected,
  sequential reviews after completion, and slot release after a failed enqueue.
  The strict static CSP was checked by serving the production build with the policy
  enforced plus `report-uri` and running the 96 API-mocked Playwright layout and
  workout checks: all passed, and every report came from test-injected styles
  (`addStyleTag`, an `innerHTML` contrast fixture), none from the app. Backend tests
  need `DATABASE_URL` pointing at a reachable PostgreSQL: on the host the developer
  `.env` points at Docker host `db`, so run inside Compose or override the variable.

- Vite development module race (2026-10-23): a running dev server cached an empty
  transform of workout-calendar.tsx during a truncate/write save, while the source
  and a fresh query URL correctly exported WorkoutCalendar. The ignored
  playground/probe_vite_writes.mjs reproduces the watcher observing an empty
  temporary module before a completed write. Vite server.watch.awaitWriteFinish
  now uses a 150ms stability threshold and 20ms polling interval. The probe changes
  from two events (incomplete/complete) to one complete event, and the original
  failing URL again serves the export after the config-triggered server restart.
  This changes local development/HMR only; no backend route or migration changed.

- Category order/colours (2026-10-23): API tests cover owner-locked manual order,
  alphabetical mode preserving ranks, stale/foreign/missing/duplicate lists without
  partial writes, colour validation/export and starter colour stability. Components
  cover alphabetical defaults, optional markers, keyboard moves, cancel/save,
  colour editing and stale errors. Calendar tests retain status counts and
  distinguish matched, unmatched historical and planned-only categories.
  The browser journey performs actual pointer dragging at 320/390/1440px,
  saves/reloads manual mode, cancels a draft and switches to alphabetical.
  All 302 workout/account lifecycle backend tests and 15 workout browser journeys
  pass. Migration 0015 is additive; no recorded sets are rewritten.

- Exercise display options (2026-10-23): component coverage checks names-only
  defaults, independent count/last-use toggles, relative today labels, empty
  history, remembered options shared with Add exercise, malformed saved values
  and unavailable storage. The category action is visibly labelled Edit category
  and retains its existing editor. Browser coverage checks independent toggles,
  reload persistence, category editing and enabled details at 320/390/1440px.
  The controls use a compact dropdown rather than a dialog: both checkboxes stay
  available while toggling, Escape restores trigger focus, and outside clicks or
  Tab leaving the dropdown dismiss it. Browser checks verify dropdown bounds at
  all three viewport widths.
  Counts still reflect completed sets; no backend API or migration changed.

- Unused exercise deletion (2026-10-23): API regressions cover 204 deletion,
  repeat/foreign 404, anonymous 401, stale eligibility, and 409 protection of
  empty/planned/completed workout occurrences, archived routines and goals.
  Rejected deletion preserves saved quantities and workout completion; successful
  deletion removes only matching exercise bar preferences. UI tests cover server
  eligibility (missing/false fails closed), permanent-delete confirmation/cancel,
  successful deletion and inline stale-state errors. All 710 frontend tests and
  13 workout browser journeys pass; backend protection suites pass. No database
  migration is required.

- Exercise library actions (2026-10-23): component checks cover direct History,
  Edit, archive confirmation/cancellation, restore, favorites independent of row
  selection, keyboard navigation, Escape/focus return and outside dismissal.
  The existing archived-category edit regression now opens the overflow menu.
  Browser coverage checks menu bounds, keyboard focus, Edit/History navigation
  and absence of horizontal overflow at 320/390/1440px; all 12 workout browser
  journeys pass. Archive reuses the existing API. The later unused-delete
  addition uses DELETE on the existing exercise detail path; no migration changed.

- Distance detail proposals 02–04 (2026-10-20): 30-day defaults, recorded-day
  averages, missing-date/null versus measured-zero chart values, DST calendar
  iteration, UTC date links, daily-history expansion/reset, source disclosure,
  retained manual Edit/Delete, optional notes and unchanged create payload are
  covered. Empty/error daily fetches do not appear as zero totals. All 622
  frontend tests pass; lint/build pass. Read-only real-account browser checks at
  320/390/768/1440px verify summary values, range changes, daily/source expansion,
  linked dates, add-dialog focus containment/return, and unchanged HRV behavior.
  No records are created, edited, deleted, seeded or reset by those browser checks.


- Metrics catalog refinement (2026-10-20): route tests cover active/archived filter
  counts, custom-first ordering, full-row detail links, custom edit/archive dialogs,
  existing restore operations, auto-generated identifiers avoiding archived names,
  manual identifier preservation, range validation, server-error draft retention,
  and unchanged quota feedback. Light-theme browser checks use the existing account
  read-only at 320/390/768/1440px and verify modal focus containment/return, cancelled
  edit reset, filters and archived definitions. Browser mutation flows use the
  separate E2E database; never reset or seed the normal local account for UI checks.
  Validation: all 612 frontend tests, both real-backend custom-metric browser flows,
  and three focused modal browser tests pass; lint, formatting and production build
  pass. An ignored Compose override keeps the E2E database internal because host
  port 5433 belongs to another project.


- AI period selector (2026-10-18): regression tests cover 1/7/30 completed-day
  boundaries and equal preceding comparisons, actual owned metric/diet/workout
  aggregation, exclusion of today/outside-window entries, API validation, queued
  round trips and timeframe-scoped persistence/history. Frontend tests cover period
  preview/submission, dynamic coverage denominators, URL persistence, clearing old
  results/consent on switch, and legacy seven-day snapshots.
  Validation: 992 backend and 606 frontend tests pass; Ruff, mypy, ESLint,
  Prettier and production build pass. Additive migration applied locally with no
  drift. Live desktop/390px browser checks use the existing synced account: all
  three previews return 15 tracker summaries, Month persists after refresh,
  weekly history remains available, and zero generation requests occur on switch.
  No synthetic tracker data or provider-output fixtures used for browser checks.

- AI saved-review dates (2026-10-18): reviewed periods are the selected 1, 7 or 30 completed
  local dates, not the generation date or a Monday–Sunday calendar week. UI labels
  the saved period "Based on data" and timestamps "Generated". Timestamps use the
  saved review's IANA timezone and year-month-day format. Selecting saved history
  also selects its original tracker table and exact daily-summary JSON, so current
  data cannot be mistaken for that historical review's evidence. Route tests cover
  historical table/date alignment and generation near midnight in a different zone.

- Suggestions-only update (2026-10-17): current `weekly-v3` generation returns
  `review: {suggestions: [{text, evidence_keys}]}`. The prompt asks for three useful
  actions in 150–250 words total, each with a reason grounded in actual tracker
  records and a next-period check. It considers every tracker without generating a
  numerical recap. Validation requires 1–5 nonempty suggestions and known, distinct
  evidence keys. No app quota or cooldown is added. Existing saved v2 reviews show
  only their priorities; v1 shows its suggestion. Original saved payloads remain
  intact, with supporting numbers from their original snapshots. The existing
  tracker table, encrypted persistence and owner access rules are unchanged.

### Weekly AI insights and personal keys — 2026-10-17

- Saved-review follow-up: regression tests cover successful encrypted persistence,
  restore after Redis expiry, owner-only latest/history/by-ID reads, duplicate task
  delivery, failed attempts preserving the last success, account export and cascade
  deletion. Frontend tests restore without generation and select older reports using
  their original evidence. `metrics.0013_weekly_ai_review` adds the history table.
  Three real successful reports were recovered from the synced account's temporary
  cache without re-generating or fabricating data. Tiny streamed low-reasoning probes
  returned Nemotron content at 1.7s; GLM/DeepSeek returned no headers within 45s.
  Those results do not prove a particular cause inside NVIDIA infrastructure.
  Final validation: 119 relevant backend/account checks and all 603 frontend checks,
  lint/build/Ruff/mypy pass; migration drift check is clean. A real browser using
  the synced account restored the newest review after reload and opened an older
  saved review: three recovered reports, zero generation requests, no page errors
  or horizontal overflow on desktop/390px phone. No provider/output fixtures were
  used for this browser history check.

- Application AI quota/cooldown removed at the user's explicit request. Regression
  tests seed an exhausted legacy daily counter and active legacy cooldown, then
  submit three successive model requests; all return 202. Repeated real transport
  mocks also reach the provider immediately. No replacement limiter is introduced.

- Model selector/concise suggestions follow-up: 87 relevant backend checks and all
  601 frontend checks pass. Tests prove unsupported IDs reject before queue, all
  three requested model IDs survive queue → provider → result metadata, Nemotron
  3.5 thinking is disabled, frontend selected-model submission and API payloads.
  Lint/build/Ruff/mypy pass. Live catalog lists all three requested IDs. Nemotron
  3.5 produced 508 words, six sections and three suggestions on actual account data
  in 35.5s. Small DeepSeek and GLM calls timed out at 25s; no silent fallback.
  Review generation remains independent per request; conversation memory is not
  implemented. Models are not represented as unlimited/free regardless of quota.

- Comprehensive v2 review: tests cover actual food names/groups and weekly counts,
  owner isolation, completed workout sets in unfinished sessions, separate kg/lb
  load volumes, excluded notes/comments, metric observed-day ranges and dated
  within-week changes. Contract validation requires all six tracker sections and
  permits honest absent-log discussion; connections require distinct current data.
  Frontend checks all six sections, overview, connections, priorities and legacy
  cached report rendering. Empty planned workouts cannot advance last completed-set
  dates. Final relevant backend suite: 83 checks; full frontend suite: 600 checks.
  Lint, build, Ruff and mypy passed. Live v2 calls returned six-section reports,
  with the final prompt producing approximately 823 words in 31 seconds. A queued
  v2 job also reached ready. The initial browser run hit a local proxy socket
  hang-up while polling and timed out before displaying that job; its actual saved output was replayed for desktop/390px presentation
  checks, which showed six sections, no page errors and no horizontal overflow.
  Provider prose can still contain factual mistakes; schema validation verifies
  structure/evidence references, not sentence-level accuracy. No synthetic records
  or replacement production reports were introduced.


- Follow-up timeout investigation isolated DeepSeek: the saved key receives a
  response from Nemotron Super in under a second, whereas even an eight-token
  DeepSeek request stalls. With `NVCF-POLL-SECONDS:5`, DeepSeek returns HTTP 504;
  there is no asynchronous request ID to poll. A full real-data Nemotron review
  with thinking disabled passed schema/evidence validation with three observations
  in 4.5s. Local configuration now uses Nemotron explicitly; model identifiers are
  displayed with previews/reports. The actual queued endpoint subsequently returned
  a ready report with three observations and the Nemotron model identifier. New
  regression tests cover gateway errors, non-thinking requests and model metadata.

- `tests/test_ai_insights.py` covers actual owned local-date summaries, missing
  days, median/source selection, platform totals versus duplicate raw records,
  logged diet and finished workout counts, JWT/Pro boundaries, explicit consent,
  invalid timezone/unknown fields, missing configuration, no data, evidence-key
  validation, provider failure, repeated generation despite legacy quota/cooldown, background jobs and encrypted
  write-only personal key save/read status/delete/isolation. Provider transport
  is mocked in automated tests; those tests never call a real LLM. User-facing
  summary generation has no synthetic-data fallback.
- Frontend AI route tests cover preview before generation, affirmative action,
  observed-day evidence, configured/unconfigured state, password-key save/clear
  and removal. API tests cover owner token headers and asynchronous polling.
- Apply `users.0005_user_ai_api_key_encrypted` locally and restart Celery after
  adding its task. Verify on an existing synced account without printing keys
  or raw health records. Background generation prevents the default 30s Gunicorn
  request timeout from killing slow provider calls. Tests/E2E cannot inherit a
  real developer NVIDIA key. A live model success and exact checks run must be
  reported separately from mocked automation success.
- Local verification: 72 relevant backend checks passed after remediation,
  including 18 AI checks; five focused frontend API/route checks, lint, build,
  Ruff and mypy passed. All 599 frontend tests passed before this follow-up.
  Desktop and 390px phone render checks used the real synced account and confirmed
  actual summaries/saved-key status, no JavaScript errors and no page overflow.
  DeepSeek's repeated live timeouts remain an external model-service issue;
  Nemotron has succeeded with actual data through the configured queue/poll path.
  The latest temporary key remains encrypted on the account and the shared
  fallback stays empty. The last diagnostic API request's cooldown was cleared
  and its single quota use refunded so the user can immediately try the fix.

### Respiratory rate and skin temperature change — 2026-10-17

- Physical-device verification completed on 2026-10-17: 22 respiratory-rate and
  19 skin-temperature records were read and imported from the connected phone;
  replays skipped every entry without imports/updates. Both daily endpoints
  returned seven days and the user confirmed both displayed correctly. The
  complete app runner subsequently passed from an empty v5 cursor, finishing
  209 upload batches in about 35 seconds. These checks use real existing data,
  never fabricated Health Connect readings. A lost USB reverse mapping caused
  one diagnostic connection failure; restoring port 8000 resolved that failure.

- `test_respiratory_skin_temperature.py` covers definition seeding, arbitrary
  writer uploads, negative deltas, replay/corrections, daily medians, account
  isolation, authentication and invalid timezone. Shared HRV regressions cover
  the reused daily-median implementation's day filters and limits.
- Android VitalsReader tests cover pagination, respiratory units, skin record
  delta means with/without baseline, empty-record skipping, identity/time/version
  preservation and feature-dependent permission sets. Planner/payload tests
  preserve arbitrary writers and split batches at 100 entries. Existing metric
  coordinator and permission tests remain applicable.
- Frontend vital tests cover daily endpoint selection and display precision;
  dashboard/detail suites cover daily graph routing. `VitalsDeviceTest` is an
  opt-in physical-device upload/replay check (`-e vitalsAcceptance true`), requires
  existing app sign-in, connection and permissions, and never writes fabricated
  Health Connect data. Empty actual data is reported as empty, not fabricated.

### Personal info and estimated BMR — 2026-10-16

- `test_personal_info.py` covers authenticated encrypted profile roundtrip,
  partial edits/clearing, atomic validation, field ownership, reference male/female
  Mifflin–St Jeor results, completed birthday age, latest owned nonfuture system kg
  weight, custom/other-user exclusion, weight corrections/deletion, missing inputs,
  under-18 handling and account export. Existing account lifecycle tests retain
  deletion and credential exclusion checks with the additive profile export.
- Profile frontend tests cover API authorization/validation-safe errors, explicit
  saves, clearing and estimate cache refresh, retry and preservation of a failed
  save's draft. Dashboard tests verify the separate derived card, formula, Settings
  link and absence of an entry-add control; Settings/metric mutation regressions
  verify existing flows. Profile reads poll every minute while active for phone
  weight syncs; entry create/update/delete invalidate the profile query.
- Run the focused profile/account suites, then relevant metric/auth frontend and
  backend tests, lint/type checks and the frontend build. Use the isolated E2E
  runtime for browser checks; never seed made-up personal details into a real
  user's profile.

### Stretch catalog visibility preferences — 2026-10-13

- Backend tests cover default visibility, account-private hide-all and
  per-exercise hiding/restoration, and preservation/export of past check-offs.
  Frontend tests cover the management dialog and preference requests.
- Custom-stretch coverage verifies owner-private creation, owner-only edit/archive,
  preserved check-off history, image normalization/storage outside PostgreSQL,
  failure-safe edits, and owner-only image reads through the authenticated API.
- Frontend editor tests verify that choosing to remove an image clears a pending
  replacement file before submission.
- Production must return an unavailable response for image writes until the private
  image bucket is configured; tests use temporary local media storage, not AWS.
- Run `backend/tests/test_stretching.py` and focused stretching frontend tests
  before broader suites. Database-backed pytest needs PostgreSQL from Compose or
  a configured `DATABASE_URL`.

## Shared UI foundation — 2026-10-05

`frontend/e2e/layout.spec.ts` includes fixture-only browser regressions for native
custom-metric create/deactivation focus containment, Escape/opener restoration,
backdrop dismissal versus clicks inside dialog padding, locally loaded fonts,
square Dashboard icon targets, and consistent date/toolbar/card-heading alignment.
The tracking controls run across Diet, Recovery, and Workouts in all three themes
at 320/390/1440 px. Assertions cover 44 px field/action height, 16 px field text,
checkbox proportions, viewport containment, and screenshot evidence. Existing
page/auth/dialog layout checks remain relevant through 1920 px.

Run focused browser cases first, then the full layout suite and frontend tests,
lint, build, formatting, and whitespace checks. Browser mocks intercept account
and domain calls; these tests do not validate real backend entitlement behavior.
Keep generated screenshots local and ignored. Do not weaken pixel assertions to
hide native control sizing or mobile specificity differences. An ignored pointer
probe diagnosed default mouse focus movement after native-dialog dismissal;
preventing that movement preserves restored focus. jsdom's dialog shim covers
component open/close behavior, not browser-native focus containment.

Verification: 543 frontend tests, lint, production build, formatting and whitespace
checks pass. The complete 47-case fixture layout suite passed; the final date-width
refinement was then checked by all 15 focused foundation cases across the three
themes. Screenshot inspection includes mobile Dashboard/Library and desktop
tracking layouts. No backend changes, account-data writes, commit, or deployment.

## Workout tracking — 2026-10-01 backend slice

Combined cardio goals (2026-10-05): `test_workout_combined_goals.py` covers inclusive
raw thresholds, near-boundary progress below 100, separate-bests rejection, no pace
extrapolation, single supporting set/chronological ties, planned/missing/future
exclusion, frozen type/both-unit partitions, independent ownership, archive/edit,
partial targets, strict shape/bounds/whole seconds, SQL invalid-shape rejection,
shared cap, export, target-only deletion and account cascade isolation. Existing
metric/strength goal suites check compatibility. Zero set duration is already
forbidden in SQL: tests assert that rejection rather than store an impossible row;
missing nullable quantities exercise read guards separately. An ignored read-only
probe inspects the duration and combined-goal constraints.
Frontend tests cover creation with minute/second conversion, saved-unit/type editing,
retained failed inputs, actual source navigation and empty-source progress without
a guessed single best value. Live 320/390/1440px workout flows create a combined
goal, verify 83.3% against a 5 km/30-minute set, edit to 30 minutes, reload achieved
status, open the source and remove only the target. Editor/card screenshots and
viewport containment accompany the flow. Migration drift checks accompany 0011;
normal local and isolated E2E databases apply it. No route renames or deployment.

Combined-goal verification: 39 new backend cases, 848 full backend tests and
543 frontend tests pass. All nine workout browser flows pass at 320/390/1440px.
Ruff, focused mypy, ESLint, production build, formatting and migration drift pass.
Editor/progress screenshots inspected. An ignored read-only SQL/input probe
confirmed an initial browser failure was a test-entry race, not incorrect SQL:
the second input was overwritten by the first save's form reset. The flow now
waits for each persisted set row before entering the next values, and checks
the actual 5 km/1800-second source instead of relying on matching pace alone.

Bulk history correction (2026-10-05): `test_workout_bulk_sets.py` covers cross-session
updates/deletes, preservation of comments/order/snapshots, JWT/both ownership paths,
missing IDs, stale previews, finished/reopened sessions, strict bounded input,
mixed saved units, invalid combined values and correction-driven goal/statistics
recalculation. Compare independent-session sets by ID, not insertion order: their
display orders can tie. Start with this file and basic workout/goal regressions.
`bulk-set-dialog.test.tsx` covers selection, duplicate occurrences, preview-only and
cancel without writes, numeric/comment/completion payloads, mixed partitions,
finished rows, pending locks, retained failures/explicit refresh and the 100-row cap.
Screen/overview tests cover both entry points and exactly one open training dialog.
`workout-bulk-live.spec.ts` exercises real-Django update/reload, a second-writer stale
rejection, refresh, cancelled/confirmed deletion and finished-row preservation at
320/390/1440px, using only the isolated E2E database. No production fixtures.
No migration or route renames; the new endpoint is `/api/v1/workouts/sets/bulk/`.

Bulk verification: 22 focused backend cases, 102 bulk/basic-workout/goal regressions,
809 full backend tests and 540 frontend tests pass. Nine responsive browser flows
(six real-Django, three fixture) pass at 320/390/1440px; update/deletion preview
screenshots inspected. Ruff, focused mypy, ESLint, TypeScript/Vite build and whitespace
checks pass. A minimal ignored browser probe confirms exact nested-label matching
includes select option text; E2E controls use combobox role/accessible name instead.
No migration or deployment. Back-to-selection draft retention is covered; the
training fallback excludes the bulk dialog so only one dialog opens.

Selective-copy tests (`test_workout_copy_selection.py`) cover subsets, duplicate
occurrences, source order, empty exercises, planned resets, frozen units/groups,
archived/finished sources, full-copy compatibility, strict bounded input,
ownership (including inconsistent ORM links), and atomic invalid-ID rejection.
Dialog/API/screen tests cover exact subset payloads, read-only preview/cancel,
Home/History/calendar entry points, empty selection, back/edit/select-all, pending
locks and retained subset/date after errors. Live flows copy only one set at
320/390/1440px and verify the saved subset after reload. Start focused before
broader workout/account lifecycle coverage. An ignored serializer probe confirms
nested DRF items lack `initial_data`; unknown nested keys reject during parsing.

Selective-copy verification: 12 focused backend cases, 54 subset/basic-workout
regressions, 736 full backend tests and 497 frontend tests pass. Ruff, targeted
mypy, ESLint, production build, migration-drift and whitespace checks pass.
Three real-backend responsive flows verify selection/preview/confirmation and
subset persistence after reload; screenshots inspected for phone/desktop layout.
Checkbox labels use explicit workout-screen specificity and browser checks for
side-by-side alignment. No migration, commit or deployment in this slice.

Adjacent ordering coverage: `test_workout_ordering.py` checks persisted exercise
and set moves, tied orders, both directions/boundaries, performance preservation,
JWT/foreign ownership, strict input and finished/reopened sessions. Component
tests cover keyboard activation, disabled boundaries/locked state, pending-click
protection, retryable errors, Home refetch and keeping the selected training
occurrence. Real-backend flows cover set and exercise moves/reloads at
320/390/1440px, with viewport containment and screenshots. Run focused ordering
and workout-screen/group tests first, then the broader relevant suites.

Ordering verification: 8 focused ordering backend cases, 50 ordering/basic-log
regressions, 724 full backend tests, 490 frontend tests and three real-backend
browser flows pass. Ruff, targeted mypy, ESLint, production build, migration-drift
and whitespace checks pass. Phone set ordering and desktop exercise ordering
screenshots were inspected; no horizontal overflow. No migration or deployment.

Exercise overview/goal scenarios: completed-only distinct-session totals, inclusive
cutoff and old history, frozen types/units, foreign/unauthorized access, actual
strength goals with at-least/exact rep rules, immutable units after catalog
changes, uncompletion/deletion recomputation, target validation and account
export/cascade isolation. Frontend checks cover the overview link parser,
statistics and first/last navigation without writes, selected-exercise history,
all-time records without raw history loading, goal supporting lifts, failed-save
input retention, and confirmed goal deletion. Start with `test_workout_overview.py`
and overview/goals component tests before broader workout coverage.

Overview/goals verification: 17 focused backend cases, 716 full backend tests,
482 frontend tests, lint, mypy (22 source files), production build and migration
drift checks pass. Normal local and isolated E2E databases apply migration 0008.
Three live browser flows at 320/390/1440px cover overview navigation/statistics,
history/graphs/records, goal create/edit/reload/source navigation/removal, and
no accidental workout creation. Screenshots were inspected. Browser goal-form
and graph selectors use accessible roles to avoid option-text label collisions;
an ignored isolated browser probe confirmed the issue. Cardio Records tests
ensure the strength-only personal-record selector stays explicit rather than
silently showing a different metric.

Daily-use preferences coverage: default reads without row creation, authenticated account-isolated persistence, bounded inventories and duplicate-size rejection, favorites/default-graph validation, completed-only session hints, unchanged logged sets, account export and deletion isolation. Frontend tests cover saved equipment loading and explicit save (without set creation), blank-bar rejection, favorite filtering, tokenized search and library hints. Run focused `test_workout_preferences.py` plus catalog regression tests before the wider workout suite.

Verification: 699 backend tests, 474 frontend tests, lint, mypy, production build,
migration drift and three live browser flows at 320/390/1440px pass. Browser flows
verify persisted timer/equipment/favorites after reload and no accidental workout
creation from library browsing. Preference checkbox assertions wait for server
confirmation, rather than requiring an optimistic DOM change. Aggregated catalog
queries explicitly preserve library ordering (covered by regression tests).

### All-time exercise summaries — 2026-10-02

- `test_workout_progress.py` covers old dates, inclusive cutoff, planned exclusion,
  JWT/owner isolation (including inconsistent raw ORM cross-owner links), archives,
  frozen type/unit partitions, every metric, same-day session totals, duplicate
  occurrences, estimated-1RM eligibility/source, ties, bests per rep count, strict
  improvement history, pagination, validation, and recomputation after edits/deletes.
- Frontend coverage checks summary pagination without following arbitrary URLs or
  downloading raw workouts, unit-separated records, records-only reads, incomplete
  page errors, all-time selection, PR-history pagination/error/retry and source navigation.
- Real-Django responsive flows at 320/390/1440px switch to All time, inspect the
  records dialog/source and graph, and check viewport containment. Only isolated
  E2E fixtures are written; existing account workouts are not changed.
- Verification: 689 backend tests, 468 frontend tests (88 focused workout checks),
  and three real-Django browser flows pass.
  No schema migration required. Ruff, mypy, ESLint, TypeScript/Vite and whitespace
  checks pass; phone/desktop screenshots inspected. No commit or deployment.

- `backend/tests/test_workouts.py` covers private once-only samples, concurrent
  PostgreSQL row-lock seeding, catalog search/management/archive, owner isolation,
  multiple sessions/day, immutable snapshots, type-specific set fields, partial
  edits, planned/completed counts, finished-session reopening, ordering/deletion,
  copy reset, date bounds/pagination, JWT and full account export/deletion.
- Tests use PostgreSQL through an explicit host DATABASE_URL; Docker hostname
  `db` is not resolvable from host-run uv. Django creates a disposable test DB;
  no tests run against the application's live tables.
- Model/migration drift and focused lint checks accompany the backend slice.
  Frontend basic logging/dashboard coverage was added on 2026-10-02 (below).
  Calculator acceptance remains pending; first routine coverage is recorded below.
  The standalone HTML prototype
  is not production UI coverage.
- See `47-workout-tracking.md`; local testing is not staging/deployment acceptance.
- Verified: 42 workout checks within the full **646-test backend suite**, and
  **108 relevant regression checks** for Workouts/Diet/Recovery/account lifecycle.
  Focused lint, mypy (10 source files with a writable temporary cache), migration
  drift and whitespace checks passed. Local migrations `workouts.0001–0003`
  applied; unauthenticated runtime catalog smoke returned `401` as expected.
  The existing mypy cache was read-only; a temporary cache resolved its crash
  without changing dependencies or ownership of the old cache.

### Workout frontend basic slice — 2026-10-02

#### Browsing, removal and history UX follow-up

- Progress analysis tests cover graph maxima, valid/invalid 1RM estimates, exact rep
  filters, exercise-specific workout totals, duplicate occurrences, separate same-day
  sessions, frozen unit/type isolation and cardio measures. Progress UI tests cover
  the eight strength choices, estimates, rep-filter empty states, windowed records,
  single-point details/navigation, bodyweight defaults and numeric axes. Responsive
  real-Django flows switch every strength graph and inspect point details.
  1RM follow-up covers the graph's 1–10-rep cutoff without excluding high-rep sets
  from other graphs, winning-source retention across lower/tied same-day sets, and
  source weight/reps plus the estimate/RIR caveat in point details. Live responsive
  flows assert source attribution and the caveat against real backend data.
  Follow-up verification: 79 focused workout tests, 459 frontend tests and three
  real-backend responsive flows pass; lint/typecheck/build/format/whitespace pass.
  A narrow-container component test and live SVG-width assertion guard mobile axis
  readability. Verification: 76 workout component/pure checks, 456 frontend tests,
  three real-backend and three fixture browser flows pass; lint/typecheck/build pass.

- Calendar-copy screen tests cover open/cancel without writes, cross-month source
  selection, multiple sessions including plans, preserved destination, pending locks,
  explicit failed-copy retry, failed-month retry and empty-day/empty-session handling.
  Real-Django responsive flows additionally choose a source calendar date and verify
  the copy response retains the destination and resets all set completion flags.

- Screen tests cover read-only library details, explicit session creation,
  failed-add retries without creating another session, opening existing occurrences,
  clearing context via All exercises, confirmed/cancelled/failed removal and
  finished-session protection. History includes current data and collapses navigation
  to one link per workout; progress explains exercise-specific planned-only dates.
- Real-Django responsive flows additionally assert zero session/occurrence POSTs
  while browsing or reopening an existing exercise, current-session history, and
  cancelled/confirmed removal retaining the library exercise. Only the isolated
  E2E user's fixtures are removed. Existing real account rows are not cleaned up.
- Exercise-name selectors are anchored to avoid matching new accessible Remove
  controls. REST routes/backend/schema are unchanged; no migration required.
- `workout-progress.test.tsx` checks zero-based 10 kg tick labels for 70/75/80 kg,
  decimal/large/all-zero ranges, bounded tick counts and finite plotted coordinates.
  Live responsive flows assert visible kg tick labels on the real chart.
  Axis verification: 58 focused workout checks, 438 total frontend checks,
  three live responsive flows, lint and production build pass; inspected desktop/
  phone screenshots. The 35 fixture checks belong to the preceding UX run.
- Verified: 54 focused workout and 434 full frontend checks, 35 fixture browser
  checks and three real-Django responsive flows at 320/390/1440px. Lint,
  TypeScript/Vite build, formatting and whitespace pass. Screenshots were inspected.
  An initially misplaced removal check ran before creating its exercise; moving
  it to the end fixed test sequencing. No production/user data was removed.

- API/navigation tests cover bearer auth, partial updates, nested errors, 204
  deletion, safe pagination, invalid date/UUID links and month boundaries.
- Component tests cover start → selection → training, saved snapshot fields,
  comments, blank planned sets, failed completion, reopening finished sessions,
  editing within archived categories, today-anchored history and dashboard counts.
  Logout coverage includes private workout catalog/session caches.
- `e2e/workouts.spec.ts` uses isolated intercepted API fixtures for the real React
  UI: create, log, edit, plan/delete, finish, copy, reload and responsive containment.
  This proves browser/UI integration, not live Django-to-browser end-to-end behavior.
- Fixture-only checks can run without Docker:
  `npm run test:e2e -- --config=playwright.fixture.config.ts` (port 5175).
  The standard E2E config remains for tests that need isolated Django/database.
  Its initial run encountered a stale Docker network reference in `db-e2e`; no
  database containers were deleted or data repaired as part of this UI slice.
- jsdom exposes `formNoValidate` but suppresses a blank planned submission before
  the submit handler. A small ignored `playground/workout-form-validation.mjs`
  reproduced it. Explicit completed-set `reportValidity()` with a noValidate form
  preserves validation and makes planned submission deterministic; Chromium checks
  exercise both populated completed sets and blank plans.
- Final local verification: **398 frontend tests**, **35 Chromium fixture checks**
  (including workout workflows at 320/390/1440px and shared layout/theme regressions),
  ESLint, TypeScript/Vite production build and whitespace checks passed. Backend
  source/schema was unchanged in this frontend slice; the previously recorded
  646 backend tests were not rerun here. The live-backend E2E boundary remains
  unverified because of the stale Docker network reference noted above.

### Routine preview and carry-forward — 2026-10-03

Metric goals (2026-10-05): focused API tests cover bodyweight reps, all four cardio
metrics, lower-is-better pace, positive same-set rate guards, plans/future exclusion,
saved type/units after archive/edit, foreign nested ownership, corrections, target
shape/type/ranges, immutable metadata, limit, export and target-only deletion.
Near-threshold rates must not achieve from rounded labels or show 100% prematurely.
Component checks cover bodyweight creation without weight, pace minutes/seconds,
saved-unit/type editing after catalog changes and supporting-source navigation.
Legacy strength tests remain in the regression suite.
Verification (2026-10-05): 787 backend and 532 frontend tests pass. Three fixture
and three real-backend browser flows at 320/390/1440px pass; live flows cover pace
create/edit/reload/source and bodyweight create/reload, with inspected screenshots.
Both local databases have migration 0010. Lint/build/migration drift, touched-file
formatting and focused mypy with a temporary cache pass. An initial E2E startup
timeout was resolved by starting only the isolated test containers without deleting
database volumes. Unchanged rounded pace inputs preserve the original API precision.

Workout timing tests: server checks explicit start, null versus zero, persistent
reads, repeated start/pause, finish/reopen, correction/clear, bounds, clock rollback,
foreign/anonymous requests, read-only timestamp spoofing, copy reset and account
JSON export. Frontend checks server-clock calibration, ticking/remount, correction
of finished logs, clear, failed pause and pending locks. Live browser flows cover
start/reload/pause/correct/finish/reopen and mobile layout. Whole seconds are used;
subsecond portions are truncated at pause, and stored totals cap at seven days.
Verification: 766 backend tests and 528 frontend tests pass. Three real-backend
and three fixture flows at 320/390/1440px pass; live checks include start/reload/
pause/correction/finish/reopen and inspected mobile screenshots. Migration 0009
is applied locally and in isolated E2E PostgreSQL; migration drift, frontend lint/
build and touched-file Python/TypeScript formatting pass. Focused mypy over models,
serializers and account export passes with a fresh temporary cache; the default
existing cache produced an internal mypy crash (no cache deletion was performed).

Selected-workout export: unit checks cover frozen precision/units, CSV escaping and
formula neutralization, notes opt-in, planned/empty/duplicate entries, cardio/time
values and object-URL cleanup after failed download clicks. Component checks cover
read-only Home entry, opt-in preview, clipboard denial/manual-copy fallback and retry.
Fixture browser flows exercise download and mobile preview at 320/390/1440px.
This slice changes no backend/API contract.
Verification: 522 frontend tests, three fixture browser flows with downloaded CSV
content assertions at 320/390/1440px, lint, build and touched-file formatting pass.
No new backend or real-backend browser run is claimed for this UI-only slice.

Calendar-filter follow-up (UI-only): component checks cover same-occurrence combined
filters, matching-set rather than unrelated completion, unique-session counting,
planned-only/empty drafts, reset, intact source objects, saved-label retention across
months, busy/read-pending locks, read failure versus no matches and explicit retry.
Full frontend suite: 508 tests pass. Live flows at 320/390/1440px cover shared picker
filters with unchanged destination, exercise/category/status calendar controls and
reset. Existing backend/API contracts are untouched; the previous 757 backend
verification is not a new backend run for this UI-only slice.

Cardio rates follow-up: progress API tests cover completed paired values, daily
fastest-set selection, lower-is-better pace, null quantity exclusion, frozen units,
cutoffs, source IDs, ownership/authentication, non-cardio exclusion, saved defaults
and recomputation after uncompletion. Frontend checks cover window/all-time minima,
separate km/mi units, planned/missing/nonpositive input exclusion, pace clock-format
rounding, saved defaults and graph point display. Full suites: 757 backend and 505
frontend tests pass; lint, type checks and build pass. Three real-backend browser
flows at 320/390/1440px verify cardio entry, clock-formatted pace, speed, point details
and all-time results; three existing fixture flows also pass. Screenshots were
inspected. An isolated browser probe reproduced the new test's exact-label lookup
failure; using the combobox's accessible name fixed it without application changes.
Touched-file formatting and whitespace checks pass. No migration required.

Routine UX component checks additionally cover plan/template terminology and counts,
empty-template Start guidance and Add exercises, direct entry into the exercise
editor after confirmed template creation without creating a workout, and accessible
exercise/set order descriptions. Browser flows follow the direct setup transition
and renamed Add workout template / Edit template actions.
UI-only follow-up verification: 501 frontend tests, all six workout browser flows
at 320/390/1440px, lint and build pass. No backend or contract changes in this follow-up.

`test_routine_carry_forward.py` covers read-only preview, fixed/zero quantities,
completed-only history strictly before the target date, type/unit boundaries,
ordered positions without compressing planned gaps, duplicate ambiguity, per-field
provenance, strength/bodyweight/cardio/duration fields, selective independent starts,
groups, planned/comment-free output, template/source preservation, required tokens,
stale template/performance rejection and explicit refresh, invalid IDs and ownership.
Focused verification: 34 backend cases including existing routines; 10 frontend
cases cover carry mode, preview-only opening, selection/cancel/read errors, pending
controls, stale retry requiring refresh, and server-confirmed navigation.
Live browser coverage at 320/390/1440px additionally checks carry from earlier completed
history rather than the destination's planned copy, and verifies template blanks remain
unchanged after starting. See current slice verification in the workout domain doc.

Final slice verification: 753 backend tests, 500 frontend tests, three real-backend
browser flows and three mocked workout flows pass. Frontend/backend lint, TypeScript
build, mypy, migration drift and whitespace checks pass. Touched frontend files pass
formatting. Global Prettier still flags unchanged `features/auth/account-api.test.ts`,
`features/subscriptions/subscriptions-api.test.ts` and
`features/subscriptions/use-current-subscription-query.ts`; these were left untouched.
An initial desktop browser failure was traced to Django auto-reloading formatted
backend files mid-request; rerunning after writes settled passed without application
retry changes. A tied-order test assumption and the fixture's missing copy-preview
step were corrected before the final green runs.

### Routine templates — 2026-10-02

- Direct editor tests add empty-day creation, exercise/set CRUD and ordering,
  no synthetic Workout creation, independent started copies, frozen units,
  JWT/foreign-owner/archive denial and planned partial quantity validation.
- Group tests cover local labels, bounds and copying/capture/start independence.
  Frontend checks cover group cycling, deadline catch-up/explicit auto-start,
  month boundaries and planned/completed distinction, frozen-unit progress partitions,
  Epley/percentage arithmetic, non-greedy exact finite plates and planned-only
  calculator submission with visible retry errors.
- `playwright.workout-live.config.ts` uses a dedicated :5176 Vite server proxying
  isolated Django :8001 and `workout-live.spec.ts` (no intercepted workout API).
  E2E CSRF defaults trust this origin only in E2E settings. The isolated containers
  were recreated with their named volume retained to fix the missing network.
  Do not reuse normal Vite :5173 accidentally; do not delete database volumes.
- Latest convenience/analysis verification: **663 backend**, **415 frontend**,
  **35 Chromium fixture checks** and **three real-Django flows** at 320/390/1440px.
  Live flows include two-date SVG charts, completion-only records, direct template
  editing/copy isolation, timer/group navigation, planned calculator outputs,
  finite plate loading, month navigation/compact cell heights and reload.
  Lint, TypeScript/build, mypy (16 files), migration drift and whitespace pass.

### Session group editor — 2026-10-02

- `backend/tests/test_workout_groups.py` exercises atomic colour/membership saves,
  rename/unlink/delete preservation, invalid IDs/colours, owner/session boundaries,
  finished-session rejection, deferred active-library additions and independent
  workout-copy/routine capture/start colours. Uses disposable PostgreSQL tests.
- `workout-groups.test.tsx` covers generated names/current selection, colour/member
  editing, joining/unlinking, confirmed deletion, cancellation without writes,
  combined library additions, retained failed drafts and confirmed-only cycling.
- The existing real-Django responsive flow now creates a coloured group through
  the picker/editor and adds its second exercise from the library in the same save;
  automatic cycling defaults on and wraps after its second completed set.
  Group-editor screenshots join the ignored playground artifacts. This is browser
  verification, not a claim of native/mobile background alert support.
- Group-editor verification: **672 backend tests**, **424 frontend tests**, and
  **35 fixture browser checks** plus **three real-Django responsive flows** pass.
  Focused lint, mypy (17 source files),
  TypeScript/Vite build, migration drift and whitespace checks pass. Migration
  `workouts.0006_group_colours` is applied to normal local and isolated E2E databases.
  Local normal/E2E migration `workouts.0005_exercise_groups` is applied. Live
  artifacts/screenshot output is isolated under ignored `playground/`, not the
  fixture output directory. Probe scripts reproduced summary `<output>` click
  behavior and artifact-path collisions; regression checks guard those fixes.

- `test_workout_routines.py` covers private catalogs, names/archives, own source
  validation, cross-owner denial, authenticated routes, immutable snapshot units,
  planned independent starts, replacement/deletion preserving old sessions,
  source deletion independence, bounded inputs, shared model quantity validation,
  full account export and account cascade deletion.
- Frontend tests cover capture, retained routine IDs after partial failure, modal
  errors, failed reads, and selected-date start only after confirmed server success.
- Workout browser fixtures extend the real app workflow through routine capture,
  selected-date start, archive/restore, day rename, reload and Light/Sand layout
  containment at 320/390/1440px. They remain intercepted API tests, not live backend
  integration. PostgreSQL API tests exercise the real routine views separately.
- Final verification: **660 backend tests** (14 routine checks), **402 frontend
  tests**, and **three updated Chromium workout/routine flows** at 320/390/1440px
  pass. Ruff, targeted mypy (15 source files), ESLint, TypeScript/Vite build,
  migration drift and whitespace checks pass. `workouts.0004_routines` is applied
  to normal local PostgreSQL; the live unauthenticated routine-list endpoint returns
  `401`. No cloud migration/deployment or repair of the separate stale E2E Docker
  network was performed.

## Diet tracking — 2026-10-01 local slice

- `backend/tests/test_diet.py`: empty catalog, unrestricted creation, JWT,
  cross-owner isolation/validation, scoped case-insensitive names, immutable food
  section, archive/restore, bounded history, retry-safe check-offs, export/deletion.
- `frontend/src/features/diet/*.test.*`: bearer/body/error contracts, empty state,
  section creation, selected-day saves, today-anchored seven-day history, failed
  save behavior and dashboard counts (including archived foods).
- `e2e/layout.spec.ts`: isolated API fixtures at 320/1440px verify creating a
  section/food, daily save/undo, dates, rename/order, archive/restore, reload,
  dashboard integration and horizontal containment. These do not prove live API
  integration or physical-device behavior.
- See `46-diet-tracking.md`; local verification is not staging acceptance.
- Verification for this slice: **604 backend tests**, **380 frontend tests**, and
  **17 selected Chromium checks** passed (Diet/Recovery flows and shared responsive
  pages). Ruff, mypy (125 source files), ESLint, frontend build, migration-drift
  detection and `git diff --check` passed. Diet ERD rendering verified 13/16 cards,
  exactly three new green tables, and no clipped field labels. No staging writes.

## Recovery tracking — 2026-09-30 local slice

- `backend/tests/test_recovery.py`: JWT, exact Table 1 estimates, private-tool
  ownership, Pro-only creation, idempotent daily save/undo, bounded date ranges,
  archive/history, downgrade preservation and account export/deletion cascades.
- `frontend/src/features/recovery/*.test.*`: API bearer/body/error contracts,
  research labels, selected calendar dates, saved/failed check-offs, Pro creation
  and custom-tool archiving. Tests do not equate activity counts with recovery.
- `backend/tests/test_stretching.py`: authentication, the two ordered starter
  phases, idempotent account-scoped daily check-offs, and export/deletion.
- `frontend/src/features/stretching/*.test.*`: bearer/range API contract,
  phase navigation, and daily check-off requests.
- Browser layout fixtures exercise recovery at phone and desktop widths.
  Isolated E2E resets restore all six shared recovery tools after flush.
- Logout regression coverage confirms metric, subscription and recovery caches
  are erased after successful logout; failed logout still preserves the session.
- See `45-recovery-tracking.md`; local verification is not staging acceptance.

## Account lifecycle — 2026-09-30 local slice

- `backend/tests/test_account_lifecycle.py` covers Free-plan full JSON export,
  owner isolation including archived definitions, sync and billing history,
  credential exclusion, authentication, and independent per-user export limits.
- Deletion coverage proves password-required validation preserves the account on
  failure, explicit handling of protected metric/checkout dependents, user/metric/
  connection/receipt/subscription/refresh-token removal, preservation of other
  users and shared defaults, cleared web refresh cookie, and `401` for old access
  and refresh tokens. Paid-account cases prove confirmed immediate cancellation,
  open checkout expiration, subscriptions created before webhook delivery,
  redacted provider failures, partial-failure retries, and fail-closed ownership
  and missing-receipt handling. No test performs live Stripe cancellations.
- Regression coverage includes multiple historical customers from owned
  checkouts before webhook delivery, plus rejection of a different session owner,
  another account's customer mapping, and a mismatched subscription customer.
- `test_account_deletion_concurrency.py` uses committed PostgreSQL transactions
  and separate thread connections to prove deletion waits for an in-flight
  checkout to save its receipt, then expires the resulting link. Checkout tests
  preserve failed-attempt rows and session IDs returned without redirect URLs.
- `account-api.test.ts` covers bearer transport, password body, authenticated JSON
  download and object-URL cleanup, and preservation of the session on failure.
  `account-panel.test.tsx` covers password plus checkbox confirmation, download
  completion, and failure/cancel behavior. Settings route coverage proves Free
  export, successful deletion navigation to Login, and cleared private query data.
- These tests do not call live Stripe, erase a real account, or establish staging
  acceptance. The local feature is not yet deployed; broader provider/backup
  erasure and live staging acceptance remain outstanding.

## Responsive frontend layout checks

- Run from `frontend`: `npm run test:e2e -- --config playwright.layout.config.ts`.
- The dedicated Vite server uses port 5187 and does not reuse an unrelated dev
  server. API fixtures intercept all requests; no Docker or database is needed.
- `e2e/layout.spec.ts` checks shared page edges, heading sizes and overflow at
  320, 390, 640, 768, 1024, 1440 and 1920 CSS pixels across all signed-in route
  types, including weight, sleep and a long custom metric title.
- Separate cases cover Login/Register, entry/create/export/confirmation dialogs
  at narrow, tablet and desktop sizes, and navigation from an unknown URL.
- Selected widths save screenshots under `frontend/test-results/layout` for
  visual inspection. These checks complement component tests; mocked fixtures
  do not validate live backend behavior or physical mobile browsers.
- Appearance coverage includes Light and Sand layouts at 320/768/1440px, their auth and
  dialogs at 320/1440px, switching across routes and reloads, and startup/switching
  with unavailable browser storage. Theme unit tests cover keyboard use, saving
  all three preferences and cross-tab storage events. Sand persistence is checked
  across reloads and both authentication pages. A chart component test proves an
  already mounted canvas chart redraws with the newly selected palette.

## Use When
- Load this when you need the testing pyramid, tool choices, CI expectations, or coverage targets.

## Source
- Derived from `reference_docs/knowledge/planning.md` section 6.

| Type | Tool | What | When |
|---|---|---|---|
| **Unit** | pytest + pytest-django | Models, services, serializers, validators | Every PR (CI) |
| **Integration** | pytest + DRF `APIClient` | Full API endpoint flows (auth → create metric → query analytics) | Every PR (CI) |
| **Sync Contract** | pytest + fixture payloads | Wearable upload idempotency, dedupe, sync cursors, replay requests | Every PR during R2/R3 |
| **Mobile** | Android unit/instrumented tests | Permission flow, Health Connect reads, upload retries, sync state | Every R2/R3 change and pre-release |
| **E2E** | Playwright | Login → log metric → see on dashboard → export data | Pre-release |
| **Performance** | Locust | Load test: 100 concurrent users, metrics CRUD + analytics queries | Pre-R3 launch |
| **Security** | pip-audit + bandit | Dependency vulnerabilities + code security patterns | Every PR (CI) |

For the Android limited-distribution pilot, `testPilotUnitTest` verifies the
registered application ID, non-debuggable build, and HTTPS API origin. Run
`assemblePilot` with the real hosted origin, then verify the APK with Android
SDK `apksigner verify --print-certs` and compare its SHA-256 certificate digest
to the public certificate registered in Android Developer Console. The console must show
the package registration as complete before any user install. A phone without
`adb` must complete device authorization, browser APK install, sign-in,
Weight/Steps sync, and a same-key update before expanding the pilot. On
2026-09-18, the owner reported the first four on authorized `ultra 17`; the
sync followed use of the background-sync control. An unattended WorkManager
run and a same-key update still need independent verification.

On 2026-09-22, pilot 1.3 (version code 4) passed the focused version-contract
test, the complete pilot and debug JVM suites, debug instrumented-test
compilation, and signed APK assembly. Package inspection found the registered
`com.viridiandome.longevity.pilot` identity, and `apksigner` found the same
SHA-256 signing-certificate fingerprint as pilot 1.2:
`ffcc75055452336e85f0f997071decef5df05067cd8024e87626858b4788e5e9`.
The build embeds `https://staging.syncvitals.space/`. ADB subsequently installed
pilot 1.3 over pilot 1.2 on the authorized phone. The package version changed
from code 3 to code 4, its original installation timestamp remained unchanged,
and Weight, Steps, and Sleep Health Connect permissions remained granted. This
closes the same-key in-place update and permission-retention checks; an app-open
session and sync check remains user-visible acceptance.

The diagnostic pilot APK (version code 2) records the latest automatic worker
attempt separately for times when the Activity was visible and away. It keeps
only local start times and success/retry/failure/cancelled/crashed outcomes;
no health values, user IDs, tokens, or connection IDs are recorded. JVM tests
cover separate foreground/background evidence and worker result recording;
the debug unit suite, instrumented-test compilation, pilot unit suite, APK
build, package/version inspection, and signing-certificate comparison passed.
The owner has now reported
the v2 panel on the phone: no worker attempt while the app was away and one
successful attempt while visible at 12:26 on Sep 18. This does not by itself
prove why Android deferred the work or whether v2 was installed over v1 without
uninstalling. The pilot phone was a Xiaomi 17 Ultra, and the app was away for
approximately 30 minutes; do not attribute this result to the earlier Honor
`FCP-N49` phone.

**Coverage target**: 80%+ via `pytest-cov`, enforced in CI.

Current backend production-runtime checkpoint:
- focused pytest contracts verify that the Docker image defaults to Gunicorn,
  selects `config.settings.prod`, and defines explicit worker, timeout,
  graceful-shutdown, and stdout/stderr logging behavior
- those tests also protect the local/E2E Compose override that continues to use
  Django's development server
- backend CI builds the real image and runs
  `scripts/smoke_prod_image.sh`, which proves the final stage is non-root,
  excludes `uv`, pytest, Ruff, mypy, `tests/`, and local runtime artifacts, makes
  the explicit Django migration command available, and asks Gunicorn to import
  the production WSGI application with deterministic non-secret values
- that image-only check deliberately does not connect to a database; the
  separate production-like deployment smoke described below owns migration,
  startup, and health-gated orchestration

Current staging-runtime configuration checkpoint:
- `tests/test_staging_runtime.py` protects the canonical 14-key production
  inventory in dependency-free `runtime_contract.py`, shared by Django and the
  host-side deployment loader, plus PostgreSQL's bootstrap password
- focused tests reject malformed or non-object JSON, missing keys, blank
  values, and non-string values, while unexpected keys are omitted
- AWS CLI calls are stubbed; tests prove one `AWSCURRENT` retrieval, EC2
  instance-role-only credential discovery, and redacted retrieval failures
- the loader fetches exactly one secret snapshot per deployment attempt and
  passes values only through the child process environment, never by appending
  them to command arguments or writing an `.env`
- CLI tests prove one load feeds one deployment command and that expected
  configuration or child-process failures return controlled nonzero statuses
  without Python tracebacks or secret values
- backend CI discovers this file through `pytest tests`; the mypy target list
  includes `scripts`, so the host-side deployment module is type-checked too
- no focused loader test contacts AWS or starts Docker; the production-like
  smoke supplies inert local values through the same validation/injection
  boundary

Staging review regression coverage added 2026-09-10:
- `tests/test_staging_safety.py` resolves the actual staging/smoke Compose models
  with dummy values through `docker compose config` (no daemon needed), verifies
  production settings for both migration and API, executes the readiness probe
  with a stubbed HTTP transport and real Django Host validation, checks bounded
  log settings, and rejects missing/unpinned/wrong-repository images before any
  secret retrieval. The real host loader rejects incorrect database destinations.
- `tests/test_staging_storage.py` tests absent/wrong/read-only filesystems,
  redirected/missing directories, failed/invalid `findmnt` responses, and a valid
  expected volume. It verifies the Docker mount dependencies and runs
  `systemd-analyze verify` against temporary units when systemd tools are present.
  The verifier needs ordinary local socket permissions; run outside a restrictive
  sandbox when required. It never installs a unit or mounts a disk.
- `tests/test_staging_bundle.py` extracts the allowlisted host archive and runs
  its CLIs with Python `-S`, without the application tree or site packages, and
  checks every bundled Python file against Python 3.12 syntax for the EC2 host.
- The production image smoke imports the new shared contract from the actual
  rebuilt image. The migration/API smoke still owns a disposable database and
  cleans up its containers/network after checking both health endpoints.
- Local regression evidence is not proof of the EC2 boot sequence. Installing
  the Docker override, rebooting, and verifying the mounted UUID on that host
  remain explicit manual provisioning gates.
- Verification on 2026-09-10: all `390` backend tests passed against a disposable
  local PostgreSQL database; Ruff and mypy (`96` source files) passed. The rebuilt
  production image smoke and actual migration/API deployment smoke passed, as
  did the systemd unit verifier. No EC2 installation or AWS deployment was made.

Current production-like deployment checkpoint, completed 2026-08-26:
- `tests/test_production_deployment.py` proves migration runs before API
  promotion, migration failure blocks promotion, migration and API receive the
  same frozen environment object, and Compose waits for API health
- `tests/test_production_deployment_smoke.py` protects the executable lifecycle,
  external liveness/readiness requests, redacted failures, and cleanup attempts
- `docker-compose.production-smoke.yml` uses one production image for the
  temporary migration container and long-running Gunicorn API, plus a
  disposable PostgreSQL/Timescale database
- the real local smoke applied every migration, started a healthy production
  API, passed host-side liveness and readiness checks through loopback port
  `18000`, and removed all containers, networks, and disposable storage
- backend CI runs the same executable smoke with a ten-minute timeout after the
  image-only smoke; the pushed GitHub Actions run passed
- CI also provisions PostgreSQL 16 for the full pytest suite because the token,
  metric-limit, and subscription-transition concurrency tests require real
  row-lock behavior that SQLite cannot provide
- the complete PostgreSQL-backed backend suite passed `340` tests locally on
  2026-08-26 before the corresponding GitHub Actions run passed

Current health-contract checkpoint:
- focused endpoint tests prove liveness returns `200` without requesting a
  database cursor
- a PostgreSQL-backed integration test proves readiness returns `200` after a
  real query
- a simulated database failure proves readiness returns a fixed redacted `503`
  without leaking exception text
- route coverage proves the obsolete `/health/` contract returns `404`

Current frontend testing checkpoint:
- Focused CSV export coverage proves the authenticated browser request,
  metric/from/to query serialization, object-URL download, and URL cleanup.
  Settings route coverage proves that metric and local-calendar date filters
  reach the export helper as UTC boundaries, inverted ranges are rejected,
  Free sees a Pro explanation, Pro can export, and backend failures render a
  generic retry message without leaking private error detail.
- The September 21 UI refinement uses shared entry-dialog tests on Dashboard
  and Metric Detail for numeric/Sleep saves, validation, failure feedback, and
  successful dismissal. Settings tests also cover opening export from Data &
  Privacy, full-history export, success feedback and restored focus. Dashboard
  tests assert export controls are absent from Recent Entries.
- Browser visual exploration uses synthetic API responses for desktop/mobile
  layout checks, priority ordering, actual native modal focus containment and
  Escape, CSV download, and the Free restriction. Browser screenshots are local
  ignored artifacts in `playground/`; they contain synthetic health records.
- Real-backend Playwright regression covers registration/login/settings/logout,
  manual entry from Dashboard, custom metrics, archive/reactivate, and detail
  entry editing/deletion/addition. The local review uses Vite on port 5175 and
  the isolated E2E backend/database on 8001, with a temporary E2E-only trusted
  origin override. It does not repoint the user's dev server on port 5173.
- Backend export integration coverage proves authentication, per-user
  isolation, stable headers and columns, Sleep interval/context preservation,
  cumulative metric/date filtering, malformed-date rejection, and spreadsheet
  formula escaping. They also prove the server-owned `csv_export_enabled`
  entitlement returns `403` for Free and permits Pro. The export tests run
  against PostgreSQL in the Compose web container because the test settings use
  the Compose-only `db` hostname.
- the frontend now has a basic Vitest test harness
- the current setup uses:
  - `Vitest`
  - `jsdom`
  - `@testing-library/react`
  - `@testing-library/jest-dom`
  - `@testing-library/user-event`
- `src/test/setup.ts` configures shared frontend test setup
- dashboard route tests now prove protected-route behavior at `/`
- route-level tests also now cover the login route shell:
  - heading
  - email input
  - password input
  - submit button
- a focused component test now covers `LoginForm` submission behavior with typed values
- a focused component test now covers the current empty-submit guard for the login form
- route-level tests now also cover the current login orchestration behavior:
  - `/login` submits credentials to `loginWeb(...)`
  - route-level error message renders when `loginWeb(...)` rejects
  - login button disables while the route is awaiting the async login request
  - a previous login error clears after a later successful submit
  - successful login redirects to `/`
- a focused session test now covers the in-memory auth session layer:
  - access token can be stored
  - access token can be read back
  - access token can be cleared
- a focused `getMe()` helper test set now covers the current-user API helper contract:
  - uses the stored access token
  - sends the bearer token to `/api/auth/me/`
  - throws when there is no access token in session
  - preserves backend auth `detail` when the endpoint returns an auth error
  - falls back to a generic current-user error when no usable detail exists
- a focused `useMeQuery()` hook test set now covers the first TanStack Query-backed authenticated-user state:
  - returns the current user when `getMe()` succeeds
  - exposes an error state when `getMe()` fails
- a focused `restoreWebSession()` helper test now covers the initial web session bootstrap success path:
  - bootstraps CSRF through `/api/auth/csrf/`
  - refreshes the web session through `/api/auth/web/refresh/`
  - sends `X-CSRFToken`
  - relies on cookie transport with `credentials: 'include'`
  - stores the returned access token
  - concurrent callers share one CSRF-plus-refresh sequence
  - Web Locks serialize refresh-cookie rotation across browser tabs when supported
- a focused `logoutWeb()` helper test set now covers the web logout helper contract:
  - posts to `/api/auth/web/logout/`
  - sends `credentials: 'include'`
  - sends `X-CSRFToken`
  - preserves backend error detail when logout fails
  - clears the in-memory access token after successful logout
- `AuthBootstrapGate` tests now cover startup-gate behavior:
  - children do not render while session restore is pending
  - loading UI is shown during bootstrap
  - children still render when session restore fails

Recommended frontend test progression from this checkpoint:
- keep using route-level tests to prove TanStack Router behavior
- keep route-level tests narrow and structural:
  - correct route renders for the current URL
  - expected screen-level elements are present
- keep form behavior tests at the reusable component boundary:
  - typed values propagate correctly
  - invalid empty submit is blocked
- add visible validation-message tests next so the form does not fail silently
- introduce `MSW` when frontend tests begin exercising auth API requests
- keep Playwright for later end-to-end verification of the complete login flow

Current frontend test classification:
- route tests are frontend integration/component tests, not pure unit tests
- `LoginForm` tests are component behavior tests
- `auth-api` tests are frontend API helper contract tests
- these tests verify UI structure and local user interaction behavior before backend integration exists
- real backend-connected frontend tests have not started yet

What the current frontend tests are proving:
- route tests prove that the correct routed screen renders for the active URL
- route tests also prove that expected screen-level elements exist, such as headings, inputs, and submit buttons
- `LoginForm` tests prove local component behavior:
  - typed values are captured
  - submit passes the expected values to the component boundary
  - invalid empty submit is currently blocked
- `auth-api` tests prove the frontend helper contract for the backend web login endpoint:
  - correct endpoint path
  - correct HTTP method
  - cookie-aware request transport with `credentials: 'include'`
  - access-token response parsing
  - backend `detail` preservation when available
  - generic fallback error when the response is unsuccessful and has no usable detail
- `getMe()` tests prove the frontend helper contract for the backend current-user endpoint:
  - reads the current access token from the session layer
  - sends `Authorization: Bearer <token>`
  - parses the authenticated user payload
  - rejects when session state is missing
  - rejects with backend error detail when available
  - rejects with a sane fallback error when detail is unavailable
- `useMeQuery()` tests prove the first Query-backed authenticated-user boundary:
  - the hook reaches success state when `getMe()` resolves
  - the hook exposes the current user payload through Query state
  - the hook reaches error state when `getMe()` rejects
- `restoreWebSession()` tests now prove the first frontend auth-bootstrap contract:
  - frontend bootstraps the CSRF cookie first
  - frontend then calls the web refresh endpoint with `X-CSRFToken`
  - access token restoration still relies on browser cookie transport for the refresh token
  - successful refresh stores the new access token in the session layer
  - one tab uses a single in-flight promise, including under React `StrictMode` effect replay
  - browser tabs request the same `longevity-auth-refresh` Web Lock before rotating the shared cookie
- `logoutWeb()` tests now prove the frontend web logout helper contract:
  - frontend does not read the refresh token directly
  - frontend relies on cookie transport plus `X-CSRFToken`
  - successful logout clears the in-memory access token
  - unsuccessful logout surfaces backend error detail when present
- `registerWeb()` tests now prove the frontend web registration helper contract:
  - frontend posts registration values to `/api/auth/register/`
  - unsuccessful registration surfaces backend `detail` when present
  - unsuccessful registration falls back to a generic registration error when needed
- login route tests now prove route-level orchestration behavior:
  - route calls `loginWeb(...)`
  - route surfaces async auth errors
  - route disables re-submit while pending
  - route stores the returned access token before continuing the success path
  - route redirects after successful login
  - after the successful redirect to `/`, the protected dashboard `beforeLoad` fetches the current user through `getMe()`
- register route tests now prove route-level registration behavior:
  - route renders email and password inputs plus a submit button
  - route calls `registerWeb(...)` with typed values
  - route redirects to `/login` after successful registration
  - route surfaces backend registration errors
  - route disables the register button while pending
  - route clears previous registration errors after a later successful submit
- password-reset API helper tests prove the request and confirm endpoint paths, methods, and JSON field mapping
- forgot-password route tests prove the email form submits through `requestPasswordReset(...)` and displays the same generic completion message regardless of account existence
- reset-password route tests prove a link carrying `uid` and `token` renders both password fields, submits the link credentials plus the new password, and shows the completed state
- backend password-reset integration tests prove existing-account delivery, unknown-account non-disclosure, provider-failure non-disclosure and redacted logging, one-use tokens, Django password-policy enforcement, refresh-token revocation, and the three-requests-per-hour per-worker throttle; they do not claim a cross-worker global limit
- tests use Django's in-memory mailbox and simulated provider failures; production-setting contract tests separately prove the Amazon SES backend, Frankfurt region, verified sender, HTTPS reset URL, and absence of static AWS credentials
- settings route tests now prove the first protected-route behavior:
  - unauthenticated/error state redirects to `/login`
  - authenticated state renders settings content and the current user email
- settings route tests now exercise the router-native auth guard:
  - `getMe()` is mocked at the API-helper boundary
  - the route uses the shared `requireAuthBeforeLoad` helper
  - the helper uses the router `queryClient` context
  - failed current-user resolution redirects before settings content renders
  - successful current-user resolution allows settings content to render
- settings route tests now also cover the frontend subscription UI:
  - authenticated Settings renders the current subscription plan returned by `getCurrentSubscription()`
  - active paid plan prices returned by `getSubscriptionPlans()` are listed as upgrade options
  - default/free plans are excluded from the Available Plans upgrade region
  - clicking an Upgrade button calls `createSubscriptionCheckout({ priceId })` with the internal `SubscriptionPrice.id`
  - successful Checkout creation redirects through the mocked `redirectToCheckout()` browser-boundary helper
  - `checkout=success` and `checkout=cancelled` query params show informational messages without implying entitlement changes
- dashboard route tests now prove the protected dashboard behavior:
  - unauthenticated/error state redirects to `/login`
  - authenticated state renders the dashboard at `/`
- dashboard route tests now also prove startup integration:
  - the protected dashboard waits for auth bootstrap before rendering
- protected-route route tests now exercise router-native auth for both `/` and `/settings`
- both protected routes delegate to the same `requireAuthBeforeLoad` helper, so behavior stays centralized while still being covered through route tests
- the older `RequireAuth` component guard has been removed, so there is no separate component-guard test target
- logout-flow route tests now prove the routed UI orchestration:
  - authenticated user can reach `/settings`
  - startup bootstrap is mocked so routed logout behavior is isolated
  - clicking `Logout` calls `logoutWeb()`
  - successful logout redirects to `/login`
  - failed logout keeps the user on `/settings` and shows the error
  - revisiting `/settings` after successful logout is blocked when the mocked auth state changes to unauthenticated
- current logout-flow route tests are now stronger than a pure hook mock:
  - `getMe()` is mocked
  - the real `useMeQuery()` hook still runs
  - a real `QueryClient` is used in the test render
  - the test router receives the same `context: { queryClient }` shape used by production router setup
  - tests that only need an already-authenticated route seed `queryClient.setQueryData(['me'], { email: 'user@example.com' })`
  - tests that need to prove router re-check behavior avoid seeding the cache so `beforeLoad` must call `getMe()`
  - post-logout route protection is therefore exercised through real query-hook behavior rather than a fully mocked `useMeQuery()`
  - revisiting a protected route after logout causes a fresh `getMe()` call, proving the `me` query is re-checked rather than only relying on the earlier redirect

What the current frontend tests are not proving:
- no real backend requests are being made yet
- no real frontend-to-backend auth request is being executed yet; the network boundary is still mocked
- no app-wide authenticated user bootstrap lifecycle is covered yet
- startup bootstrap is covered at the gate/component and route-integration level, but not yet as a full app-wide auth lifecycle with real backend responses
- only the success path of `restoreWebSession()` is covered so far
- logout route tests still mock the network/auth boundary through `getMe()` and `logoutWeb()`, so they are not full end-to-end Query invalidation proofs, but they are stronger than the earlier fully mocked `useMeQuery()` approach
- focused auth browser coverage exists for the main happy path plus key negative auth paths; broader non-auth browser journeys still need E2E coverage later

Current browser-level E2E checkpoint:
- Playwright auth smoke coverage now exists for the real browser happy path:
  - register
  - redirect to `/login`
  - login
  - reach dashboard
  - render backend-provided default metric definitions on the dashboard
  - submit a real Resting Heart Rate metric entry through the dashboard form
  - verify the metric-entry input clears after the backend mutation succeeds
  - verify the saved metric entry is visible in the dashboard as a unit-formatted value such as `58 bpm`
  - select the dashboard metric filter and verify the saved metric entry remains visible through the filtered read path
  - create a custom metric through `/metrics`
  - verify the custom metric is visible in the metrics catalog
  - verify the custom metric becomes loggable from the dashboard
  - log a value for the custom metric and verify the saved custom metric entry appears on the dashboard
  - deactivate a custom metric from `/metrics`
  - show archived custom metrics and verify the archived marker
  - reactivate the archived custom metric
  - verify the reactivated metric returns to the active catalog and dashboard logging flow
  - visit `/settings`
  - logout
  - redirect back to `/login`
  - reload an authenticated dashboard and restore the session through the real
    Vite `/api/*` proxy
  - verify the refresh request carries `csrftoken`, `refresh_token`, and
    `X-CSRFToken`
  - verify Django's rotated refresh token returns through `Set-Cookie` and the
    browser remains authenticated
- Playwright auth negative-path coverage now exists for:
  - failed login staying on `/login` and showing the backend invalid-credentials error
  - duplicate registration staying on `/register` and showing the backend duplicate-email error
- the current Playwright setup starts both the frontend dev server and the dedicated E2E backend runtime
- the frontend dev server proxies `/api/*` requests to Django on the E2E backend during E2E
- the current Playwright auth flow does not mock frontend network requests or backend auth behavior
- the current Playwright auth flow writes to `db-e2e/longevity_e2e`, not the live local development database
- the `web-e2e` process and `config.settings.e2e` both replace developer Stripe
  values with fixed inert values; `STRIPE_OUTBOUND_API_ENABLED=False` also
  blocks Checkout and Customer Portal clients before any outbound call
- the subscription browser flow mocks the Checkout endpoint and hosted Stripe
  page; a real Stripe sandbox smoke belongs in a separate opt-in suite
- Playwright calls `POST /api/testing/reset/` before the auth smoke test, so deterministic emails can be reused
- the E2E reset endpoint flushes mutable E2E state and then reseeds required system rows, including default metric definitions used by the dashboard
- the E2E reset endpoint is mounted only by `config.settings.e2e` through `ENABLE_E2E_TESTING_API=True`

What the auth E2E slice exposed that mocked tests did not:
- missing backend runtime wiring for `PII_ENCRYPTION_KEY`
  - the failure only appeared when a real browser registration request triggered encrypted email persistence in the running Django app
- missing Django `CSRF_TRUSTED_ORIGINS` configuration for the Vite frontend origin
  - the failure only appeared when the real browser issued `POST /api/auth/web/logout/` from `http://127.0.0.1:5173`
- a refresh cookie with hardcoded `Secure=True` could not be stored by the
  HTTP-only `127.0.0.1` E2E origin
  - `REFRESH_TOKEN_COOKIE_SECURE` is now false in shared local/E2E settings and
    explicitly true in production settings, so browser E2E can exercise cookie
    transport without weakening public HTTPS deployments
- missing local runtime/process assumptions
  - E2E also exposed port drift and backend availability issues that mocked unit and route tests cannot see
- reset-state behavior for seed data
  - the dashboard metric-definition check exposed that `flush` removes migration seed rows too, so E2E reset must restore default metrics after clearing user-created data

Practical lesson from this auth slice:
- mocked route/component/helper tests are good for frontend behavior and request-shape contracts
- backend API tests are good for endpoint logic in isolation
- neither layer proves that the real browser, Vite proxy, Docker-backed Django runtime, env wiring, cookies, and CSRF origin checks all work together
- that integration gap is exactly what the Playwright smoke test closed

Current auth test-layer distinction:
- frontend Vitest route/component/helper tests are still mostly mocked
  - route tests mock helpers such as `registerWeb()`, `loginWeb()`, `getMe()`, or `logoutWeb()`
  - helper tests often mock `fetch()` to prove request shape and error handling
- backend Django tests exercise real backend code paths, but inside the Django test environment
  - they do not prove the browser, Vite proxy, local Docker runtime, or dev-environment cookie/CSRF behavior
- Playwright E2E now covers the real integrated path
  - real browser
  - real frontend
  - real API requests
  - real Django app
  - real cookie and CSRF behavior
  - real database writes

Why mocks are still used heavily outside E2E:
- they are faster and more deterministic
- they isolate one behavior at a time
- they make TDD practical during implementation
- they keep failures narrow and easier to interpret
- they avoid making every frontend test depend on backend startup, database state, cookies, and CSRF configuration

Best-practice testing shape for this project:
- unit and focused frontend tests should keep using mocks/fakes where persistence is not the behavior under test
- backend integration/API tests should use a real test database
- browser E2E tests should use the real stack against the isolated E2E environment and database rather than the everyday local dev database

Current backend metrics testing checkpoint:
- `tests/test_metric_definitions.py` covers the first metrics API slice.
- The list endpoint requires JWT authentication.
- Authenticated users receive active system default metric definitions, including the seeded `steps` activity metric.
- Authenticated users also receive their own active custom metric definitions.
- Other users' custom definitions and inactive definitions are not returned by the default active-only list.
- `include_inactive=true` list tests prove the API includes the authenticated user's inactive custom metric definitions without leaking another user's inactive definitions or inactive system defaults.
- Authenticated users can create custom metric definitions.
- Custom metric-definition creation requires authentication.
- Custom metric-definition creation rejects duplicate slugs for the same user.
- Custom metric-definition creation rejects slugs already used by system default metrics.
- Custom metric-definition creation rejects invalid ranges where `max_value <= min_value`.
- A free-plan user is rejected when creating a fourth active custom metric.
- A Pro-plan user with limit 10 can create a fourth active custom metric, proving enforcement is plan-backed rather than globally hard-coded.
- Subscription model tests verify that plan entitlement fields persist, a subscription associates a user with a plan, and migrations seed the canonical free plan.
- The free-plan seed test reads `code="free"` from the migrated test database; independent model tests use other codes so they do not collide with the plan's unique code.
- Subscription service tests resolve current plans and ignore cancelled historical subscriptions.
- Subscription service tests prove a transition succeeds only when its expected subscription ID still identifies the current subscription, and that stale requests make no writes.
- Subscription service tests prove paid transitions store the selected price, reject inactive and cross-plan prices, and require a price for non-default plans.
- The same service suite proves a downgrade to the default Free plan succeeds with `price=None`, and all rejected transitions preserve the previous current subscription.
- `tests/test_subscription_concurrency.py` uses separate database connections and a controlled PostgreSQL row-lock race to prove two transitions based on the same Free subscription cannot both succeed; Free is replaced by Pro and the stale Premium request is rejected.
- `tests/test_current_subscription.py` proves the current-subscription endpoint requires authentication, returns the caller's subscription and plan entitlements—including server-owned automatic-sync policy—and does not leak another user's plan. The seeded Free response fixes one wearable slot, automatic sync disabled, and a 30-minute manual cadence.
- The current-subscription API tests also prove `PATCH` returns `405`, so an authenticated client cannot self-assign a paid plan through the read endpoint.
- `tests/test_subscription_plans.py` proves the public plan catalog returns the seeded Free plan and active paid plans while excluding inactive or retired plans.
- The plan-catalog response test fixes the public entitlement fields, deterministic default-first ordering, nested active price shape, and exclusion of inactive prices.
- Subscription model tests cover multiple billing prices per plan, selected price persistence, positive amounts, active-option uniqueness, and rejection of a selected price belonging to another plan.
- Registration tests prove an active free subscription is created and that user creation rolls back when the free plan is unavailable.
- The database constraint test proves a user cannot hold multiple current subscriptions.
- `tests/test_backfill_free_subscriptions.py` proves the local repair command supports dry-run mode, creates active Free subscriptions for users without a current subscription, and does not duplicate users who already have one.
- Custom metric-definition tests prove inactive archived custom metrics do not count toward the active custom metric limit.
- Authenticated users can partially update their own custom metric definitions, including inactive custom definitions for reactivation.
- Custom metric-definition update requires authentication.
- Users cannot update another user's custom metric definition; the API returns `404` because the detail queryset is user-scoped.
- Users cannot update system default metric definitions.
- Custom metric-definition slugs remain immutable during update, while still writable during create.
- Custom metric-definition update rejects invalid ranges where a submitted bound conflicts with the existing stored bound.
- Custom metric-definition tests cover soft deactivation and reactivation through `is_active`.
- Custom metric-definition tests prove reactivation is blocked at the active custom metric limit, while metadata updates to an already-active custom metric remain allowed at the limit.
- `tests/test_metric_usage.py` proves the authenticated usage endpoint returns the caller's active custom metric count and current plan limit for both free and Pro subscriptions.
- `tests/test_metric_definition_concurrency.py` uses real PostgreSQL transactions, separate thread connections, real authenticated API requests, and controlled synchronization to prove two concurrent creates cannot both claim the final active custom metric slot.
- The same concurrency module proves two concurrent archived-metric reactivations cannot both claim the final slot.
- These free-plan concurrency tests assert both the HTTP outcome (`201/400` for create, `200/400` for reactivation) and the database invariant of exactly 3 active custom metrics.
- The concurrency tests patch only synchronization points around the real usage/validation functions; URL resolution, JWT authentication, DRF views/serializers, ORM writes, transactions, and PostgreSQL row locks remain real.
- `tests/test_metric_entries.py` now covers the first metric-entry write slice.
- Authenticated users can create a manual metric entry for an active default metric definition by sending the metric slug.
- Metric-entry creation requires authentication.
- Metric-entry values must stay within the selected metric definition's min/max range.
- Users can create entries for their own active custom metric definitions.
- Users cannot create entries for another user's custom metric definitions.
- Inactive metric definitions cannot be used for new entries.
- Metric-entry list tests cover newest-first ordering.
- Metric-entry list tests prove users only see their own entries.
- Metric-entry list tests cover filtering by metric slug.
- Metric-entry list tests cover `from` and `to` recorded-at bounds.
- Metric-entry list tests cover explicit positive `limit`, invalid `limit`, and the backend default limit of `50`.
- Metric-entry detail tests cover updating an authenticated user's own entry.
- Metric-entry detail tests prove users cannot update another user's entry; the API returns `404` because the detail queryset is user-scoped.
- Metric-entry detail tests cover deleting an authenticated user's own entry.
- Metric-entry detail tests prove users cannot delete another user's entry; the entry remains persisted.
- Metric-entry update tests prove value range validation still applies during partial updates.
- Metric-entry cursor pagination remains uncovered because it is not yet
  implemented. `test_weight_steps_analytics.py` now covers the implemented
  Pro analytics query: daily latest weight, daily summed steps, Free denial,
  authentication, supported ranges, user isolation, empty-period output, and
  exclusion of same-slug custom metrics. It also proves the response contains
  every selected UTC calendar date and computes the seven-day rolling Weight
  average from available daily-latest observations.
- `test_sleep_insights_analytics.py` covers complete seven-day UTC output,
  daily-latest Sleep selection, null missing nights, the 7h30m default and
  bounded target override, shortfall and factual summaries, authentication,
  Pro authorization, user isolation, and same-slug custom metric exclusion.
  It also proves a missing query override uses the saved account target while
  an explicit analytics override does not persist.
- `test_sleep_target_preference.py` covers the 7h30m default, authenticated
  GET/PATCH behavior, persistence, integer/range validation, caller ownership,
  and unauthenticated denial.
- `test_consistency_analytics.py` covers complete seven-date UTC output,
  duplicate-entry day collapse, the current-window streak, latest entries that
  predate the window, active/inactive custom definitions, empty metrics, future
  exclusion, authentication, Pro authorization, and cross-user isolation.

Current Stripe testing boundary:
- Standard unit, service, and backend API tests must mock the Stripe network boundary and use fake test-setting credentials.
- Valid Stripe sandbox credentials are reserved for a small, explicitly enabled integration suite and must never be loaded by the default `pytest` run.
- Sandbox tests verify functional provider integration only; they must not be used for load, stress, soak, or high-concurrency testing.
- Load tests exercise our application with a configurable Stripe fake that simulates latency, provider failures, `429` responses, timeouts, and webhook retries.
- See `reference_docs/knowledge/38-stripe-testing-and-load-testing.md` for the complete policy and official Stripe references.

Current Stripe Checkout testing checkpoint:
- Duplicate-purchase regression tests cover open-session reuse, completed but
  unconfirmed payments, existing paid plans/remote subscriptions, missing receipts,
  expired-session replacement, price switching, unconfirmed expiration, ownership
  failures, and repurchase after cancellation. All provider calls are mocked.
- `test_checkout_concurrency.py` uses separate PostgreSQL connections to prove
  simultaneous requests serialize and return one provider session with one receipt.
- `tests/test_subscription_checkout.py` proves Checkout requires authentication and rejects missing, inactive, default-plan, duplicate-current-price, active-Stripe-subscription plan changes, and no-current-subscription inputs.
- The same suite proves successful Checkout calls the service and returns only the hosted Stripe URL.
- Service-level Checkout tests mock `StripeClient`, assert subscription mode, server-owned Stripe price IDs, metadata, and `CheckoutAttempt.id` as the Stripe idempotency key.
- Checkout service tests cover both customer branches: first-time users send `customer_email`, while users with a Stripe `BillingCustomer` send `customer` and omit `customer_email`.
- Checkout service tests prove each `CheckoutAttempt` stores the user's current subscription as `expected_subscription`.
- Service-level failure tests prove a provider failure marks the local `CheckoutAttempt` as `failed` while the API layer returns a generic `502`.
- No default checkout test contacts Stripe; sandbox coverage should remain opt-in and small.

Current Stripe Customer Portal testing checkpoint:
- `tests/test_subscription_portal.py` proves the portal endpoint requires JWT authentication and rejects users without a Stripe `BillingCustomer`.
- `tests/test_current_subscription.py` proves `billing_portal_available` is false without a Stripe `BillingCustomer` and true when the authenticated user has one; it also proves Free subscriptions expose null billing fields and paid subscriptions expose price, period, and cancellation state.
- The endpoint orchestration test mocks the portal service and proves the API returns only the hosted portal URL.
- The service test calls the real `create_customer_portal_session` function while mocking `StripeClient`; it verifies the stored Stripe customer ID and server-controlled return URL are sent to `billing_portal.sessions.create`.
- Provider-failure coverage proves Stripe details are not exposed and the endpoint returns a generic `502`.
- Default portal tests never contact Stripe and use fake credentials from test settings.

Current frontend subscription Checkout and Portal testing checkpoint:
- `subscriptions-api.test.ts` proves the frontend helper contracts for `GET /api/v1/subscriptions/current/`, including billing state fields, `GET /api/v1/subscriptions/plans/`, `POST /api/v1/subscriptions/checkout/`, and `POST /api/v1/subscriptions/portal/`.
- The checkout API helper test proves the frontend sends the internal `price_id` selected from the catalog and surfaces backend validation detail when checkout is rejected.
- `use-current-subscription-query.test.tsx` proves the current-subscription TanStack Query wrapper uses the `['current-subscription']` boundary.
- `use-subscription-plans-query.test.tsx` proves the plan catalog TanStack Query wrapper loads active plan prices.
- `use-create-subscription-checkout-mutation.test.tsx` proves the mutation forwards the selected internal price ID to the checkout API helper.
- `use-create-subscription-portal-mutation.test.tsx` proves the portal mutation delegates to the authenticated portal API helper.
- `settings-route.test.tsx` proves Settings renders current plan state, hides billing management without a Stripe customer, handles portal pending and error states, and redirects successful Checkout and Portal responses without contacting Stripe.
- Checkout-return tests prove two-second polling promotes the banner and plan to
  confirmed Pro, stops on confirmation or after sixty seconds, offers a safe
  retry, and disables repeat upgrades while unresolved. Ordinary/cancelled visits
  do not poll. Mocked layout browser tests cover Free-to-Pro confirmation at
  320px and 1440px without real payments or database changes.
- `settings-route.test.tsx` also proves Settings renders paid subscription billing amount/interval plus renewal and scheduled-cancellation dates from the current-subscription response, and labels Free as manual 30-minute sync versus Pro automatic 15-minute sync.
- `settings-route.test.tsx` proves Stripe-managed subscriptions hide Checkout upgrade buttons and direct billing changes through **Manage subscription** instead.

Current Stripe webhook testing checkpoint:
- Missing Stripe signatures return `400` and do not process events.
- `tests/test_subscription_webhooks.py` proves invalid Stripe signatures return `400` and do not process events.
- Signature-verification coverage uses a real `stripe.Event` shape and proves the SDK object is recursively normalized to a plain dictionary before reconciliation; dictionary-only mocks would not catch this production boundary mismatch.
- Valid verified events are handed to `process_stripe_webhook_event`.
- `checkout.session.completed` confirms the matching local `CheckoutAttempt`, cancels the previous current subscription, and creates the replacement paid subscription.
- Duplicate Stripe event IDs are idempotent: a retried event is acknowledged without creating extra subscription history.
- Endpoint-level duplicate coverage proves an already-recorded provider event still receives `200` and does not create a second `StripeWebhookEvent`.
- Service-level duplicate coverage processes the same `checkout.session.completed` event twice and proves the subscription upgrade occurs only once.
- Missing Checkout metadata and mismatched provider Checkout Session IDs are recorded as seen webhook events but do not confirm attempts or change subscriptions.
- Cross-plan price metadata is recorded as a seen webhook event but does not confirm attempts or change subscriptions.
- Stale Checkout completions are recorded as seen webhook events but do not overwrite newer active subscriptions.
- Billing-customer conflict tests prove webhook completion cannot replace a user's existing Stripe customer or claim a provider customer already owned by another local user.
- Subscription-update coverage proves scheduled cancellation stores Stripe `cancel_at`, normalizes period-end cancellation into local `cancel_at_period_end`, updates the billing period, reconciles recognized Stripe item price changes, warns on unknown Stripe prices without changing the local price, and preserves the active paid plan.
- Subscription-update ownership coverage proves a matching provider subscription ID cannot be updated when the event's Stripe customer differs from the user's `BillingCustomer`.
- Subscription-deletion coverage proves a verified terminal Stripe cancellation replaces the ended paid subscription with an active Free subscription while retaining the paid row as history.

Practical test-level guidance for the current frontend slice:
- use route tests for screen presence and router wiring
- use focused component tests for local form behavior
- use small API helper contract tests for `fetch`-based backend wrappers
- do not jump to mocked API or real backend integration until the local screen and form contract are stable
- once auth submission behavior is ready, add mocked-network integration tests with `MSW`
- once the full auth flow is stable, add Playwright end-to-end coverage for the real user journey

Current frontend metrics testing checkpoint:
- `metric-definitions-api.test.ts` covers the metric-definition API helper request shape and error behavior, including `includeInactive` query-string generation and conversion of backend `non_field_errors` into a useful frontend error message.
- `use-metric-definitions-query.test.tsx` covers the TanStack Query wrapper for metric definitions, including passing `includeInactive` through to the API helper.
- `metric-usage-api.test.ts` covers the authenticated `GET /api/v1/metrics/usage/` request and response contract.
- `use-metric-usage-query.test.tsx` covers the TanStack Query wrapper and `['metric-usage']` cache entry.
- `use-create-metric-definition-mutation.test.tsx` covers custom metric-definition mutation and invalidation of metric-definition and metric-usage queries.
- `use-update-metric-definition-mutation.test.tsx` covers custom metric-definition update mutation and invalidation of metric-definition queries.
- `use-deactivate-metric-definition-mutation.test.tsx` covers custom metric-definition soft archive mutation and invalidation of metric-definition, metric-entry, and metric-usage queries.
- `use-reactivate-metric-definition-mutation.test.tsx` covers archived custom metric reactivation and invalidation of metric-definition, metric-entry, and metric-usage queries.
- `metric-entries-api.test.ts` covers `createMetricEntry()`, `getMetricEntries()`, `updateMetricEntry()`, and `deleteMetricEntry()` request shape, auth-token requirements, the nullable `period_start` response contract, backend failure behavior, filter query-string generation including `limit`, and backend validation-detail preservation for entry updates.
- `use-metric-entries-query.test.tsx` covers the TanStack Query wrapper for metric entries.
- `use-create-metric-entry-mutation.test.tsx` covers manual metric-entry mutation and invalidation of metric-entry list queries.
- `use-update-metric-entry-mutation.test.tsx` covers manual metric-entry update mutation and invalidation of metric-entry list queries.
- `use-delete-metric-entry-mutation.test.tsx` covers manual metric-entry delete mutation and invalidation of metric-entry list queries.
- `metric-trend-chart.test.tsx` covers the Chart.js-backed trend component contract: accessible chart region, empty state, summary text, latest-entry-per-local-day aggregation before chart config is built, and body-weight float-noise formatting.
- dashboard route tests cover the first metric-entry form behavior: submit, input clearing after success, and visible error on failed save.
- dashboard route tests prove manual Sleep uses Bedtime/Wake time inputs,
  previews the calculated duration, sends ISO interval bounds without `value`,
  and blocks reversed intervals before mutation.
- dashboard route tests also cover rendering logged metric entries in the `Recent Entries` section with user-facing metric names, unit-formatted values, and readable timestamps.
- dashboard and metric-detail route tests prove a stored body-weight value such as `83.5999984741211` displays as `83.6 kg`, including latest cards, entry rows, trend statistics, and a computed `-3.4 kg` delta; this does not assert that persistence was rounded.
- dashboard route tests cover that metric-card latest values use an independent unfiltered `useMetricEntriesQuery({ limit: 50 })` read, so recent-entry filtering does not hide card values for other metrics.
- dashboard route tests cover selecting a metric filter and passing the selected metric slug into `useMetricEntriesQuery({ metric, limit: 5 })`.
- dashboard route tests cover the default recent-entry read limit with `useMetricEntriesQuery({ limit: 5 })`.
- dashboard route tests cover metric-card links and recent-entry links to `/metrics/$slug`.
- dashboard route tests cover subscription-aware Pro insights: Free users see a locked upgrade prompt, while Pro users with `analytics_enabled=true` see metric coverage and latest-update summaries.
- dashboard route tests also prove the Consistency & Coverage link appears only
  in the entitled Pro Insights actions and that its preview uses the backend
  summary even when the bounded dashboard entries imply another day count.
  An active Consistency query refetches after a successful entry mutation.
- dashboard route tests continued to pass after the responsive visual foundation work, so the UI restyle did not change the dashboard behavior contract.
- metrics route tests cover protected-route behavior, metric catalog rendering, catalog-row links to `/metrics/$slug`, custom metric creation submit payload, form clearing after success, visible backend validation errors, custom metric metadata updates, custom metric deactivation, visible deactivation errors, include-inactive catalog reads, archived custom metric separation, archived row non-link behavior, archived status markers, archived custom metric reactivation, and visible reactivation errors.
- metrics route tests prove the usage indicator renders backend-provided `used` and `limit` values independently of the loaded definition list, exposes an accessible status, and switches to the limit-reached warning state when `used >= limit`.
- metric detail route tests cover protected-route behavior, dynamic slug route rendering, metric-definition lookup, styled summary rendering, chart-backed trend overview rendering, metric-entry history rendering, inline entry update/delete orchestration, local edit validation for empty/non-numeric values, preserving the edit form on failed update, visible update failure errors, empty-state rendering, bounded `useMetricEntriesQuery({ metric, limit: 50 })` calls, range-filtered `useMetricEntriesQuery({ metric, from, limit: 50 })` calls, and stable range filter query keys.
- Weight × Steps frontend tests cover the authenticated API request and safe
  entitlement error, loaded comparison summaries, range changes, empty data,
  loading announcements, Free denial, and the Pro-only Body Weight link. The
  chart configuration test proves calendar gaps remain in the dataset and
  Steps bars, raw Weight points, and the rolling Weight line stay separate.
- Sleep Insights frontend tests cover its authenticated API request and safe
  entitlement error, protected-route loading/error/empty/loaded states,
  recalculation after an editable target change, factual summary rendering,
  and Pro-only discovery from both Dashboard and Sleep Duration detail. Sleep
  target tests cover authenticated preference reads/writes, initialization from
  the saved value, explicit saving, and accessible saving/saved/error feedback.
- Consistency frontend tests cover its authenticated API request, safe backend
  error, loaded summary and per-metric presence rendering, metric-detail links,
  date-specific tracked/missing cell links, factual attention messaging, and
  accessible loading, error, and empty states. Metric-detail route tests prove
  a valid `date` search value produces exact UTC `from`/`to` entry filters, a
  visible selected-date state, a clear-date link, and a date-prefilled manual
  entry dialog. For daily HRV, a non-UTC viewer still receives the clicked UTC
  day's raw rows and daily summary using the same UTC bounds and timezone.
- Metric-entry hook tests mock the API helper but use a real `QueryClientProvider`, so they verify Query behavior without requiring a running Django backend.
- Playwright E2E now submits a real metric entry through the browser against the isolated E2E backend/database, verifies the saved value appears in the dashboard flow, and exercises the metric filter dropdown.
- Playwright E2E now also creates a custom metric through `/metrics`, verifies it appears in the catalog, verifies it appears on the dashboard, and logs a custom metric entry.
- Playwright E2E now covers the custom metric archive/reactivate lifecycle: create custom metric, deactivate it, reveal archived metrics, verify the `Archived` marker, reactivate it, and verify it becomes loggable from the dashboard again.
- Playwright E2E now opens a metric detail page from the dashboard and verifies the detail URL, summary, latest value, entry-history heading, editing a saved entry, and deleting that entry back to the empty state.
- Playwright E2E continued to pass after the dashboard restyle, so the browser flow selectors still match the accessible labels/headings.

Latest local verification checkpoint:
- `npm run test` passed after adding active custom metric usage and limit-message coverage.
- `npm run build` passed with the active custom metric usage indicator.
- `npm run test:e2e` passed with 8 Playwright tests against the isolated Docker-backed E2E runtime, including same-origin reload restoration and refresh-cookie rotation.
- On 2026-07-16, `docker compose exec web uv run pytest -q` passed with `195` backend tests, `uv run ruff check` passed, and repository-wide `uv run mypy` passed across `79` source files.
- On 2026-07-27, the `MetricEntry.source_connection` foreign-key, external-record uniqueness, isolated wearable entry/batch validation, and strict receipt-input slices passed all `223` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `81` source files, migration-drift detection, and `git diff --check`.
- On 2026-07-28, duplicate external IDs within one wearable batch are rejected; all `224` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `81` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, `SyncRun.payload_hash` storage and its backward-compatible empty default were added; all `225` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `82` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, versioned canonical wearable payload hashing and non-finite value rejection were added; all `230` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `83` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, the isolated atomic wearable-ingestion happy path was added; all `231` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, exact wearable-upload retries became idempotent inside the ingestion service; all `232` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, conflicting wearable-upload identity reuse and legacy blank-hash receipts gained explicit domain rejection; all `234` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-28, identical external wearable records from a new upload became successful skipped entries instead of uniqueness failures; all `235` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-29, mixed wearable batches gained direct imported/skipped counter coverage; all `236` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-29, changed content under an existing wearable provider-record ID gained explicit domain conflict handling; all `237` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, and `git diff --check` passed.
- On 2026-07-29, normalized wearable ingestion was wired into the authenticated upload endpoint with synchronous `201`, exact-retry `200`, and safe conflict `409` responses; all `240` backend tests, repository-wide Ruff, the configured `uv run mypy` gate across `84` source files, migration-drift detection, stale-reference grep, and `git diff --check` passed.

Frontend test code hygiene:
- route tests may start with repeated setup such as:
  - setting the URL with `window.history.pushState(...)`
  - creating a router with `createRouter({ routeTree })`
  - rendering `RouterProvider`
- that repetition is acceptable at first while the pattern is still being learned
- once several route tests share the same setup, extract a small helper so the tests stay readable without hiding intent

Current frontend coverage state:
- frontend coverage is not wired yet
- `vitest run --coverage` currently fails because `@vitest/coverage-v8` is not installed
- coverage should be added after the initial auth slice has a few more stable behaviors worth measuring

Current CI quality gate for the backend:
- GitHub Actions backend workflow is now in place
- the workflow currently runs:
  - `ruff`
  - `mypy`
  - the complete `pytest` suite against a healthy PostgreSQL 16 service
  - the production-image smoke
  - the production-like migration/API deployment smoke
- backend-related pushes remain path-filtered, while every pull request runs
  backend CI so the `backend` check can be required without leaving any pull
  request permanently pending
- the current backend CI workflow is green as of 2026-09-23

Current CI quality gate for the frontend, established 2026-08-26 and
reverified 2026-09-23:
- frontend-related pushes remain path-filtered, while every pull request runs
  `.github/workflows/frontend-ci.yml` so the `frontend` check can be required
  without leaving docs-only pull requests permanently pending
- the workflow pins `ubuntu-24.04` rather than following the changing
  `ubuntu-latest` image
- `actions/checkout` v7.0.1 and `actions/setup-node` v7.0.0 are pinned to
  immutable full commit SHAs
- the workflow uses Node.js 24 and executes the same deterministic gates used
  locally:
  - `npm ci` installs exactly the versions recorded in `package-lock.json`
  - `npm audit --audit-level=high` rejects high and critical dependency
    advisories
  - `npm test` runs the Vitest suite
  - `npm run lint` runs ESLint as a read-only check; it does not rewrite files
  - `npm run format:check` asks Prettier to verify formatting without rewriting
  - `npm run build` type-checks and builds the production Vite assets
- Prettier 3.8 with its default rules is the canonical frontend formatter;
  `npm run format` deterministically rewrites supported files, while
  `npm run format:check` is the non-mutating CI equivalent
- the initial formatting baseline rewrote `78` accumulated files because the
  formatter had existed as an optional script but had not been enforced in CI;
  those changes were mechanical formatting, not hand-authored behavior changes
- `.prettierignore` entries must not contain leading whitespace; `dist`,
  `node_modules`, and generated `src/routeTree.gen.ts` are excluded
- TanStack Router owns `src/routeTree.gen.ts`; builds may regenerate it, so
  authored-source formatting must not modify or reject that generated output
- `src/test/frontend-ci-contract.test.ts` protects the workflow commands and
  the generated-route formatting exclusion
- the completed local gate passed `306` Vitest tests, ESLint, Prettier, the
  production build, a clean lockfile install, and an npm audit with zero known
  vulnerabilities

Current frontend-delivery contract checkpoint, corrected 2026-09-01:
- `frontend/deployment/cloudfront-delivery-contract.json` is the intended
  delivery contract; `frontend/src/test/cloudfront-delivery-contract.test.ts`
  protects it as design-time configuration data
- presentation staging routes uncached `/api/*` requests to HTTPS Nginx on the
  single public EC2 host, not to the superseded Application Load Balancer
- the private-S3 OAC grant requires the exact CloudFront distribution
  `AWS:SourceArn`; it does not invent an additional `AWS:SourceAccount`
  requirement absent from AWS's documented OAC bucket-policy pattern
- contract tests do not prove deployed AWS state; verify CloudFront, OAC, S3
  bucket policy, DNS, encryption, versioning, logging, and metrics through
  read-only AWS inspection before calling each provisioning checkpoint complete

MyPy gate repair completed on 2026-07-14:
- The full CI command exposed `16` errors that smaller focused checks had not shown. Run the same repository-wide `uv run mypy` command used by CI before calling the type gate green.
- Stripe Checkout parameters now use Stripe's `SessionCreateParams` instead of `dict[str, Any]`. Because hosted Checkout still types `session.url` as optional, the service explicitly marks the local attempt failed and raises when Stripe returns no redirect URL; a regression test covers this behavior.
- Historical migration callbacks now type the migration registry as `Apps` and the schema editor as `BaseDatabaseSchemaEditor`; empty migration dependency lists receive an explicit element type.
- DRF `post()` handlers type requests as `Request`, and empty authentication-class declarations specify `list[type[BaseAuthentication]]` so MyPy does not have to infer from an untyped empty list.
- Serializer values originating from generic `validated_data` are narrowed to their known domain type before model attributes are accessed. Serializer `create()` methods declare their model return type.
- Login callers explicitly verify the invariant that a successful authentication result contains a non-null user before accessing it.
- Django `TextChoices` values passed to helpers expecting plain strings are converted explicitly when Django's generated choice typing is ambiguous.
- These fixes and the subsequent Health Connect provider/lifecycle plus `SyncRun` receipt work were verified with the complete backend gate: `ruff`, repository-wide `mypy`, `195` pytest tests, migration drift check, and `git diff --check`.

### Wearable Sync Test Focus

Immediate next wearable slice:
- The normalized wearable ingestion endpoint is implemented synchronously end to end: active owner scoping, strict nested validation, canonical hashing, atomic persistence, terminal counters, exact retry reuse, upload conflicts, record skips, and record conflicts.
- The thin Android companion app has completed its first physical-device vertical slice: live mobile authentication, connection registration, Health Connect weight permission/read, and a real Samsung-originated upload into Django and the React metric history.
- Model tests should prove provider/status choices, ownership, nullable `last_synced_at`, optional `last_error`, and timestamp behavior.
- API tests should prove authentication is required, list and status-detail responses expose only the caller's active connections, creation stores `request.user`, disconnect deactivates only the caller's connection and releases its slot, re-registration restores the same UUID, and invalid provider/server-managed values are rejected. Later trusted ingestion-service tests should cover sync-state updates.
- API tests now prove that the connection collection rejects unauthenticated requests, lists only the caller's connections, assigns new connection ownership from the JWT user, rejects `samsung_health` as a direct provider, and rejects creation when the plan limit is exhausted.
- Free-plan single-bridge creation, generic zero-limit rejection, active duplicate-provider, and client-supplied status/activation rejection are covered. New registration starts `pending`. Disconnect coverage proves authentication, owner-only soft deactivation, cross-user `404`, harmless repeated disconnect, same-UUID reactivation into `pending`, stale-error reset, and entitlement-slot reuse. List/status coverage hides inactive history. Additional server-managed-field cases remain on the immediate API test list.
- `SyncRun` model tests prove duplicate `(wearable_connection, upload_id)` rejection, allow the same upload UUID on another connection, verify the initial `received` state, timestamps, zero counters, and empty error/metadata values, and prove payload hashes are stored while receipt-only rows default to an empty hash.
- Upload API tests prove authentication, owner/active scoping, malformed UUID and missing-entry rejection, synchronous normalized Weight persistence, Steps interval/count persistence, Sleep duration/session persistence with `period_start < recorded_at`, Fitbit resting-heart-rate and HRV persistence, an exact retry with `200`, both conflict types with safe `409` detail, and cross-upload identical-record skipping with terminal counters.
- Daily Steps API coverage proves intervals on different UTC dates but the same requested local date are summed into one presentation value; Fitbit wins an overlapping Fitbit/Samsung day, while Samsung-only and manual-only days remain visible. A same-slug custom definition cannot contaminate the system total, a midnight-crossing interval is attributed in full to its local end date, timestamp bounds select complete local dates, empty timezone input returns `400`, each row exposes the grouped `local_date`, newest dates are returned first, and raw records remain unchanged.
- Daily HRV API coverage proves samples are grouped by requested local date and an even sample count uses the midpoint median; Fitbit wins an overlapping Fitbit/Samsung day, while Samsung-only and manual-only days remain visible. A same-slug custom definition cannot contaminate the system median, each row exposes the grouped `local_date`, newest dates are returned first, and raw records remain unchanged.
- Metric-entry relationship tests prove wearable entries reference a real connection, deleting an entry preserves its connection, direct hard deletion of a referenced connection is restricted, and user deletion cascades the user's connection and entry together.
- Metric-entry deduplication tests prove a repeated non-null `(source_connection, external_source_id)` pair is rejected, the same external ID is allowed on different connections, and manual null-source entries remain unconstrained.
- Wearable-entry serializer tests prove normalized instantaneous `body_weight`, `resting_hr`, and `hrv` acceptance, configured range and finite-number enforcement, active supported system-definition lookup, Fitbit and legacy Samsung Health source acceptance, timestamp parsing, and required nonblank external IDs. Steps and Sleep coverage proves `period_start` is required and must be earlier than `recorded_at`. This serializer is the live nested-entry boundary.
- Wearable-batch serializer tests prove one valid nested entry is normalized, `entries` is required and nonempty, the MVP maximum is `100`, unknown top-level or nested-entry fields are rejected, and one external source ID cannot appear twice in a batch. This serializer is the live upload request boundary.
- Canonical payload-hash tests prove entry ordering and equivalent timezone representations do not affect the digest, while changing a value or adding an entry does. They also verify the SHA-256 result is 64-character lowercase hexadecimal.
- Ingestion-service tests prove one validated new batch atomically stores its canonical hash, creates its `MetricEntry`, marks the `SyncRun` succeeded with one imported entry, and moves the connection from pending to connected with `last_synced_at`. An exact retry returns the original terminal `SyncRun` without another write. Changed content and a legacy blank-hash receipt both raise `WearableUploadConflictError` without replacing the original receipt or creating metric data.
- A cross-upload record-deduplication test proves a different `upload_id` containing the same normalized `(connection, external_source_id)` record receives a distinct successful `SyncRun` with `entries_imported=0` and `entries_skipped=1`, while only one `MetricEntry` remains.
- A mixed-batch test proves one new record plus one identical stored record produces one successful `SyncRun` with `entries_imported=1` and `entries_skipped=1`, leaving exactly the two distinct metric records stored.
- Changed-record tests prove an existing `external_source_id` with a newer `source_record_modified_at` updates the stored metric and reports `entries_updated=1`; an older version cannot overwrite newer content; and a timestamped record can upgrade one legacy null-version row. Missing/stale conflicting versions still raise `WearableRecordConflictError`, preserve the stored value, and roll back the new `SyncRun`.
- The authenticated upload API test proves version-aware updates return `201` with separate `entries_imported`, `entries_updated`, and `entries_skipped` counters. Canonical hashing includes the optional source modification timestamp while leaving legacy timestamp-free payload hashes unchanged.
- Upload API coverage proves omitting required `entries` returns `400` and creates no `SyncRun`.
- Metric-entry detail tests prove manual entries remain editable/deletable while provider/import-owned entries reject `PATCH` and `DELETE` with `409` and preserve the stored record.
- The metric-detail route test proves a Samsung Health entry renders its source label without manual Edit/Delete controls.

Current Android testing checkpoint — 2026-08-17:

- On 2026-09-28, a privacy-safe physical-device origin probe confirmed that
  `com.fitbit.FitbitMobile` supplies Weight, Steps, and Sleep records through
  Health Connect. The probe logged package names and counts only, not health
  values, timestamps, record IDs, or credentials. The active planners now
  select only this Fitbit origin to avoid double-counting phone-derived Steps.
- On 2026-09-28, the operator also confirmed the complete local physical path for Fitbit Resting Heart Rate and HRV/RMSSD: both appeared in authenticated web history after Android sync. HRV's approximately five-minute sample cadence led to the daily-median presentation contract; raw samples remain the ingestion source of truth.
- The Gradle debug build succeeds against `compileSdk 37.1`, `targetSdk 36`, and `minSdk 28`.
- On 2026-08-31, the staging build contract added focused JVM tests proving the
  isolated `com.viridiandome.longevity.staging` application ID, non-debuggable
  behavior, and injected API origin. Gradle validation rejects a missing origin,
  cleartext HTTP, and non-root URLs before APK assembly. A valid placeholder
  HTTPS origin assembled successfully for artifact inspection; the manifest
  disables cleartext traffic and the APK uses the Android debug certificate only
  for the first direct-device smoke. The combined debug and staging JVM suites pass.
- On 2026-09-18, the release build contract added a JVM test for the production
  application ID, non-debuggable build, and HTTPS API origin root. Gradle rejects
  a missing or HTTP release origin before release tasks run. The release and
  staging JVM suites pass with placeholder HTTPS origins; these tests do not
  prove production API availability or Play signing.
- Local JVM tests cover login form state, login and mobile-refresh request/response/error serialization, safe diagnostic strings, ViewModel success/failure/session-checking/session-restoration/logout state, and the HTTP repository contract. Refresh-contract tests prove the request contains exactly `refresh`, the response requires `access`, rotated `refresh` is optional, and neither token appears in diagnostic strings.
- MockWebServer and repository tests prove the repository sends `POST /api/auth/mobile/login/` with the exact Django JSON body and stores both tokens before returning success. Startup-restoration coverage proves a readable stored pair restores locally without networking or token replacement. Explicit refresh coverage proves `/api/auth/mobile/refresh/` replaces access, retains or rotates refresh correctly, skips networking without stored tokens, clears tokens after `401`, and preserves tokens across transient network failure. Logout coverage proves the client posts the stored refresh token to `/api/auth/mobile/logout/`, clears locally after successful revocation, and retains tokens after a server failure so revocation can be retried.
- `AuthenticatedApiClientTest` proves product requests use the stored access token as a Bearer credential, a `401` refreshes and retries exactly once with the replacement access token, missing/rejected sessions do not send an unauthenticated retry, and a token already replaced by another request is reused without a second rotation.
- `HealthConnectWeightSampleTest` proves the SDK-independent weight domain object preserves the record ID, kilograms, timestamp, and source package required for later upload mapping; redacts all values from diagnostics; and exposes a reader contract with an explicit time window.
- `HealthConnectStepsSampleTest` proves the SDK-independent interval object preserves the record ID, `Long` step count, period start/end, and source package; redacts all values from diagnostics; and exposes a Steps reader contract with an explicit time window.
- `HealthConnectSleepSampleTest` proves session duration falls back to start/end when stages are absent and subtracts explicit awake, awake-in-bed, and out-of-bed stages when present.
- `AndroidHealthConnectSleepReaderTest` proves `SleepSessionRecord` and stage mapping through an explicit ascending read window. `AndroidHealthConnectInstantMetricReaderTest` proves `RestingHeartRateRecord` bpm and `HeartRateVariabilityRmssdRecord` milliseconds map into separate normalized metric samples. `AndroidHealthConnectMetricAccessTest` proves Weight, Steps, Sleep, resting-heart-rate, and HRV grants are all required by the supported metric permission set.
- `AndroidHealthConnectStepsReaderTest` proves `StepsRecord` mapping, explicit read-window requests, ascending page-token traversal, permission-race translation, and retryable provider-I/O translation. The existing Android access adapter implements both Weight and Steps reader boundaries.
- `AndroidHealthConnectMetricAccessTest` proves connection permission resolution requires both `READ_WEIGHT` and `READ_STEPS`: either partial grant remains `PermissionRequired`, while the complete permission set becomes `Granted`.
- `AndroidHealthConnectWeightReaderTest` constructs real AndroidX `WeightRecord` values and proves the adapter uses the requested instant window, requests ascending records, converts mass to kilograms, maps record identity/timestamp/data origin, follows page tokens without dropping later pages, and translates revoked permission versus operational read failure into separate domain exceptions.
- Both Health Connect adapter tests prove SDK `Metadata.lastModifiedTime` reaches the device-neutral sample. Upload-contract and HTTP repository tests prove Weight and Steps serialize it as `source_record_modified_at`, while receipt tests decode `entries_updated` with a backward-compatible zero default.
- `AndroidHealthConnectBackgroundAccessTest` proves unsupported background reads remain unavailable even if a stale permission string is present, while a supported feature maps missing permission to `PermissionRequired` and an existing grant to `Granted`.
- `InitialWeightSyncPlannerTest` proves the first sync requests a deterministic 30-day window, accepts only the exact Fitbit source package, preserves record order, splits 101 records into backend-safe batches of 100 and 1, and produces no empty upload batch when no Fitbit records are available.
- The incremental Weight, Steps, Sleep, resting-heart-rate, and HRV planner tests prove cursor lookup is scoped by connection, a stored watermark receives a 24-hour safety overlap, a missing watermark falls back to exactly 30 days, metric types remain separate, and only ordered Fitbit records are returned in backend-safe batches.
- `IncrementalStepsSyncPlannerTest` proves the same incremental window and Samsung-origin filtering for interval-based Steps records, including chronological ordering and `100 + 1` batching at the backend limit.
- `IncrementalSleepSyncPlannerTest` proves the same shared cursor window and Samsung-origin filtering for complete sleep sessions.
- `WearableUploadRequestTest` proves selected Fitbit Weight, Steps, Sleep, resting-heart-rate, and HRV samples serialize with truthful `fitbit` provenance and stable record-type-specific Health Connect external identities, and that request diagnostics expose neither health values, timestamps, nor provider record IDs.
- Frontend API, dashboard-query, chart, and metric-detail tests prove HRV presentation reads use `/api/v1/metrics/entries/daily-hrv/` with the viewer's IANA timezone while Steps continues using its daily-total endpoint. Consistency deep links use the clicked UTC day for both daily and raw reads; unlinked multi-day ranges begin at local midnight, end at the current local day's last instant, and request their matching number of daily values; the 366-day option is labeled `1y` and has both bounds on initial load and reselection; a local-midnight timer advances an open page's range; `America/Santiago` daylight-saving tests cover a skipped midnight both after the selected end date and on the selected start date, checking the daily and raw bounds; navigating between raw and daily metric slugs resets range state before the first new query; charts and dashboard preview counts honor the API's explicit `local_date`; duplicate metric slugs schedule only one dashboard query; editable history independently reads a bounded 50-record recent slice so synthetic aggregates never supply mutation IDs; and non-daily dashboard previews request up to 50 newest records so multi-entry days are retained without hiding an older latest reading.
- `SyncRunResponseTest` proves Android decodes every field in a terminal Django upload receipt and accepts null processing/finish timestamps for a future `received` lifecycle state.
- `HttpWearableUploadRepositoryTest` proves the shared authenticated client posts the exact normalized batch and maps `201` new work plus `200` exact retries to typed receipts, `409` to conflict, `400`/`404` to rejection, missing credentials to no-session without a request, and malformed or server responses to retryable unavailability.
- `WeightSyncCoordinatorTest` proves the coordinator accepts the planner boundary without Health Connect, one planned batch receives one generated identity, no-data creates neither an identity nor a request, 101 records upload as ordered `100 + 1` batches with distinct UUIDs, and a later failure stops processing while retaining earlier committed receipts. Permission loss and Health Connect read unavailability stop before upload and produce distinct recovery outcomes.
- `StepsSyncCoordinatorTest` proves successful Steps batches reach the Steps upload boundary and permission loss stops before UUID generation or network access.
- `SleepSyncCoordinatorTest` proves a planned sleep session reaches the sleep upload boundary. The HTTP repository test proves its exact `sleep_duration` JSON contract, including session bounds, decimal-hour duration, stable record ID, and provider modification timestamp.
- `AllMetricsSyncRunnerTest` proves one action runs Weight before Steps, combines both receipt sets, ignores metric-specific no-data outcomes, and preserves already committed receipts while preventing later metric runners after an interruption.
- Frontend formatter coverage proves `sleep_duration` decimal hours display as rounded hours and minutes (`7.5` becomes `7h 30m`) without appending a duplicate `hours` unit. It also proves a Sleep interval renders its start, wake time, and wake date in an explicit viewer timezone. Metric-detail route coverage proves one record is labeled `1 entry`, multiple records use `entries`, Sleep history renders the interval window, the summary omits redundant `hours`, manual Sleep edits use interval bounds, and non-Sleep history does not show a sleep window.
- Backend metric-entry tests prove manual Sleep creation and update derive duration
  from bedtime/wake time, missing or reversed bounds fail, and non-Sleep manual
  entries still require `value` while rejecting `period_start`.
- On 2026-09-19, the operator locally verified the complete manual Sleep UI:
  Bedtime/Wake time entry, calculated duration preview, successful persistence,
  singular entry count, non-redundant duration, local sleep-window display, and
  Bedtime/Wake time editing all behaved as expected against the local Docker
  backend and local React runtime.
- `IncrementalWeightSyncRunnerTest` proves a completed or valid no-data run advances the caller-owned connection watermark to the timestamp captured before reading, while an interrupted run leaves the watermark unchanged for safe retry.
- `WeightSyncWorkResultMapperTest` proves completed/no-data outcomes map to WorkManager success, temporary Health Connect/server/network failures map to retry, and permission/session/domain-repair outcomes map to failure without automatic backoff loops.
- `IncrementalWeightSyncWorkerTest` uses WorkManager's instrumented worker builder on the physical phone to prove the injected worker forwards its `connection_id` to the incremental runner and returns the runner's scheduler mapping. Missing input fails without invoking the runner.
- `CurrentSyncPolicyResponseTest` and `HttpSyncPolicyRepositoryTest` prove Android reads the nested server-owned policy through the authenticated current-subscription endpoint, ignores unrelated billing fields, does not issue a request without a session, and rejects an automatic interval below WorkManager's 15-minute minimum.
- `SyncPolicyViewModelTest` proves the authenticated policy result becomes UI-safe scheduling/cooldown state without exposing HTTP details to Compose.
- `SubscriptionAwareWeightSyncRunnerTest` proves a Pro automatic policy delegates to incremental sync, while a Free/manual-only policy stops before device data is read. Temporary policy failure remains retryable through the worker result mapping.
- `WeightSyncSchedulerTest` proves each periodic request carries the caller-owned connection ID, requires a connected network, uses the server-provided valid interval, and receives the stable weight-sync tag. It also proves scheduling uses a connection-scoped unique name with `ExistingPeriodicWorkPolicy.UPDATE`; disconnect cancels only that unique name, while logout/downgrade cancellation targets all weight-sync work through the stable tag.
- `WeightSyncScheduleActionTest` proves startup session checking does not erase durable work, a confirmed logged-out session or disabled automatic policy cancels it, and only an authenticated Ready connection with granted background access and enabled policy is scheduled. The scheduled action carries the server interval; unresolved policy/connection and missing background access leave existing work unchanged.
- `WearableConnectionViewModelTest` proves background access is optional capability state on an otherwise-ready foreground connection; grant/denial updates do not create another backend registration request. Disconnect becomes visibly in-flight, returns to Idle only after success, and retains the Ready connection with a safe retry error after temporary failure.
- `HttpWearableConnectionRepositoryTest` proves Android sends the owner-scoped `DELETE` path, maps `204` and stale `404` to terminal disconnect, avoids a request without a session, and preserves server failure as retryable unavailability. `DisconnectingWearableConnectionRepositoryTest` proves confirmed server success cancels only the connection's unique work and removes only its cursor; failed server calls perform no local cleanup.
- `SharedPreferencesWeightSyncCursorStoreTest` runs against Android private storage and proves cursors survive store recreation, remain isolated by connection ID, return `null` when missing, remove wrong-typed corrupted values safely, and remove one disconnected connection's cursor without touching another.
- `InitialWeightSyncViewModelTest` proves unconfigured/cooling-down foreground sync cannot run, the latest durable device/backend successful timestamp starts the plan cooldown, availability returns at the exact boundary, completed/no-data outcomes start a new cooldown, interrupted work remains retryable, repeated taps do not overlap, and logout clears previous-user state.
- Isolated `LoginScreen` Compose tests cover session-checking, blank, submitting, safe-error, authenticated-success, logout-click, password visibility, the metric-neutral **Sync now** action, a disabled cooldown action, the optional Pro background-permission action, honest approximate automatic-sync wording, visible last-successful-sync status, and forwarding the Ready-state Disconnect action. Free/manual-only and unsupported background access hide the unusable background action.
- `MainActivityTest` clears any real stored token pair at class setup, then launches the Activity, types both credentials, observes ViewModel-backed Compose state updates, proves Sign in becomes enabled, and proves in-memory credentials survive Activity recreation without saved-state persistence. This keeps the logged-out tests deterministic on both clean CI devices and developer phones with an existing session.
- A physical-device token-store test proves access/refresh tokens round-trip through Android Keystore AES-GCM encryption, raw preferences contain neither plaintext token, and clearing removes the session.
- The focused `LoginScreenTest` suite contains 14 tests and passes on the physical `FCP-N49` phone. It includes the cooling-down action test, which proves a disabled manual-sync button cannot forward another callback, and automatic-sync presentation coverage that avoids promising exact Android execution timing.
- Android Studio preview coverage exists through `LoginScreenPreview`; preview is developer tooling rather than a behavioral test.
- Device tests require an authorized, awake, unlocked phone. A dozing device behind the lock screen was diagnosed to prevent Activity launch and produce “No compose hierarchies found”; rerunning unlocked passed both tests.
- The HTTP repository uses a local fake server in JVM tests, the production token store is verified independently on-device, and the real Activity-to-ViewModel wiring is covered on-device. Manual physical-device runs prove live Django login, encrypted JWT persistence, local startup restoration, server-revoking logout, subsequent login after restoring the temporary `adb reverse` mapping, Health Connect permission grant, a complete Samsung Health weight sync, and owner-scoped Health Connect disconnect. On 2026-08-06, the two latest Samsung-originated weight records were read through Health Connect, uploaded through `adb reverse`, stored by Django, and displayed in the React metric history. On 2026-08-17, the Android Disconnect action successfully soft-deactivated the live backend connection and returned the app to its disconnected state. Foreground periodic execution also synced successfully. A stronger process-death test proved the unique WorkManager request survived `adb am kill`, reached `READY`, retained satisfied timing/network/quota constraints, and remained registered without an app process; Honor OS nevertheless deferred actual dispatch beyond six minutes after the 15-minute minimum. A later normal-Home test remained queued roughly ten minutes beyond the minimum and produced no Django state until Longevity was reopened; reopening triggered a successful run that imported the pending 84.8 kg record. Therefore background ingestion remains unproven on this phone and exact 15-minute execution must not be asserted.
- On 2026-08-18, the version-aware provider-record slice passed `24/24` connected tests on the physical `FCP-N49` phone. A subsequent live `adb reverse` sync successfully updated the existing mutable Samsung-originated Steps record after additional walking and imported a newly added Weight record; both current values appeared through Django in the React frontend. This verifies the real Health Connect `lastModifiedTime` mapping, Android request contract, Django newer-version upsert, new-record insertion, and combined Weight-plus-Steps synchronization path.
- Physical-device tests remain a local/pre-release gate. CI should run JVM Android tests first; emulator/instrumented CI can be added when the client behavior warrants its cost.

When testing Samsung-sync behavior:
- Use canned Samsung / Health Connect fixture payloads in backend tests. Do not depend on live Samsung services in CI.
- Verify `upload_id` idempotency, `external_source_id` deduplication, cursor advancement, and replay behavior.
- Keep at least one manual device validation pass in the release checklist because full Samsung Health behavior is not realistically reproducible in CI.

### Task-Triggering Endpoint Tests

When testing Django endpoints that enqueue Celery tasks:
- mock `.delay()` at the import path used by the view
- do not depend on a live Redis broker or running Celery worker
- verify HTTP response shape and that `.delay()` was called correctly

### Encrypted-At-Rest Field Tests

When testing fields that should be encrypted in the database:
- do not rely only on ORM reads, because model field conversion may deserialize or decrypt values before assertions run
- use a raw database cursor and direct SQL to inspect the literal stored column value
- assert that plaintext is not stored directly in the database row
- keep deterministic test-only crypto settings in Django test settings instead of depending on developer-local `.env` values

What this proves:
- the persisted database value is not plaintext

What this does not prove by itself:
- key management is correct
- the encryption scheme is production-ready
- decryption paths work correctly in every application flow

Use this pattern for sensitive fields where storage-at-rest behavior matters, such as encrypted email storage on the custom user model.

### Custom User Foundation Checks

Before moving from the custom user model slice into auth endpoints, keep the following covered and green:
- creating a user normalizes email and populates the lookup hash
- the stored email column is encrypted at rest
- manager lookup by plaintext email resolves through the lookup hash
- Django authentication resolves through the custom backend with email + password
- superuser creation sets the required admin flags
- `makemigrations --check` reports no drift after model changes

For this project, test-only crypto settings should live in `config/settings/test.py` so the suite does not depend on a developer's local `.env`.

`config/settings/test.py` is the active Django settings module for pytest because `pyproject.toml` sets:
- `DJANGO_SETTINGS_MODULE = "config.settings.test"`

That means automated tests should rely on explicit test settings overrides instead of assuming local development settings or local shell environment state.

Current test database policy:
- `config/settings/test.py` currently inherits `DATABASES` from `base.py`.
- GitHub Actions explicitly sets a host-reachable PostgreSQL 16 `DATABASE_URL`;
  Django creates and destroys its separate test database through that service.
- Concurrency tests that assert `select_for_update()` blocking must run against
  PostgreSQL. SQLite lock errors or timing behavior are not evidence for those
  production concurrency contracts.
- Host pytest without an explicit `DATABASE_URL` may still use the local SQLite
  fallback for fast non-concurrency work. A full CI-equivalent local run must
  supply a host-reachable PostgreSQL URL.
- Docker Compose and E2E settings retain their separately isolated database
  contracts; neither reuses the CI database.

### Why These Were Integration Tests

The custom user foundation should be tested mostly at the integration level, not as isolated unit tests.

Why:
- the main risk is framework wiring, not just helper correctness
- the slice depends on Django model lifecycle hooks, database persistence, custom field behavior, auth backend configuration, and migration state all working together
- pure unit tests would miss failures such as using the wrong user model, not encrypting at the persistence boundary, or not actually wiring the custom backend into `authenticate()`

Use integration-heavy tests here to prove:
- Django is using the custom user model
- manager methods persist the intended state
- encrypted fields store ciphertext in the real database
- authentication resolves through the configured backend
- schema and migration state remain aligned

Use unit tests instead for small pure helpers or validators where framework wiring is not the main source of risk.

### Auth Endpoint Testing Notes

Auth endpoint tests in this project are API integration tests.

They should prove:
- routing reaches the intended endpoint
- DRF request parsing and response shaping work correctly
- serializer validation preserves the API contract
- view, serializer, model, and auth backend wiring all cooperate correctly

When refactoring auth endpoints:
- keep existing endpoint tests green while moving validation from views into serializers
- prefer DRF views for JSON API endpoints so `request.data` is available naturally
- treat serializer adoption as an internal refactor, not an excuse to drift the public API contract unless the tests are intentionally updated first

For JWT-based auth tests:
- keep a sufficiently long test `SECRET_KEY` in `config/settings/test.py`
- otherwise HS256 signing may emit insecure-key-length warnings
- fixing the warning in test settings is better than normalizing weak signing keys in the test environment

Current auth endpoint coverage includes:
- register happy path, duplicate email, required fields, invalid email, and Django password validation
- mobile login happy path JWT issuance, invalid credentials, and required fields
- web login returns only `access` in JSON and sets a `refresh_token` cookie
- csrf bootstrap endpoint sets the CSRF cookie
- mobile refresh succeeds with refresh token in request body
- mobile logout succeeds with refresh token in request body
- mobile refresh happy path for a valid refresh token
- mobile refresh invalid-token rejection
- web refresh happy path for a valid `refresh_token` cookie
- web refresh returns only `access` in JSON so frontend JavaScript cannot read the rotated refresh token
- web refresh rotates the `refresh_token` cookie
- web refresh rejects cookie-based refresh attempts without CSRF
- web refresh succeeds with `refresh_token` cookie plus `X-CSRFToken`
- `me` happy path with bearer authentication
- `me` unauthenticated protection
- mobile logout blacklists a refresh token and prevents reuse at the mobile refresh endpoint
- mobile logout requires the `refresh` field and rejects missing input with `400`
- mobile logout rejects malformed refresh tokens with `400`
- web logout accepts the refresh token from the `refresh_token` cookie
- web logout clears the `refresh_token` cookie on success
- web logout rejects cookie-based requests without CSRF
- web logout succeeds with `refresh_token` cookie plus `X-CSRFToken`

For the login slice specifically:
- keep input validation in `LoginSerializer`
- keep the view focused on orchestration: validate input, call `authenticate(...)`, mint JWTs, and shape the HTTP response
- prefer serializer-based required-field handling over manually branching on missing keys in the view

For the refresh slice specifically:
- keep SimpleJWT token validation inside `TokenRefreshSerializer`
- keep the custom project views focused on transport and security rules for the explicit web/mobile split
- test the public refresh endpoint contract rather than re-testing the library internals at a lower level
- `tests/test_auth_refresh_concurrency.py` uses two committed PostgreSQL connections and a controlled blacklist-check race to prove the same mobile-body or web-cookie refresh token produces exactly one `200` rotation and one `401` replay rejection
- the concurrency test exercises the real URLs, DRF views, shared rotation service, SimpleJWT blacklist tables, transaction, and row lock

Current auth foundation status:
- the backend suite now covers the explicit web/mobile auth transport split
- generic login, refresh, and logout aliases have been removed
- logout refresh-token revocation, cookie clearing, csrf bootstrap, and web csrf enforcement are covered
- current backend suite status at this checkpoint: `242 passed`

Frontend test harness note:
- route tests use `window.history.pushState(...)` to set the active URL before mounting `RouterProvider`
- `render(...)` from React Testing Library mounts the routed React tree into jsdom so assertions can target user-visible DOM output

Settings re-subscription regression coverage:
- Backend tests cover missing confirmed receipts and old completed sandbox
  receipts: replacement only after saved-customer subscription verification.
  Active subscriptions, missing customers, recent/failed attempts, live legacy
  receipts, ownership mismatches, provider outages and unrelated errors block
  replacement without retiring the receipt.
- New Free accounts and former-Pro Free accounts with a retained Stripe customer
  can start checkout. Former customers retain portal access for billing history.
- Active, trialing, past-due and incomplete Stripe-managed Pro plans hide checkout
  upgrades and use the portal. Portal availability alone is not a paid entitlement.

Recovery UI regression coverage:
- Dashboard component tests cover today's tool names, distinct recorded days,
  empty/loading/error states and the tracking link. Phone/desktop checks save on
  Recovery, inspect the dashboard summary, then navigate back to tracking.
- Component tests cover daily save/undo, date arrows/history/Today navigation,
  separate custom tools, expandable evidence, modal cancellation/focus restoration,
  creation errors retaining input, and load errors.
- Regression tests keep history anchored to today after selecting older dates
  and preserve its counts independently of the selected day's entries.
- Phone/desktop browser checks cover persistence, custom creation/archive/restore
  and horizontal overflow. API permissions and research estimates are unchanged.

Logging visibility note during tests:
- normal pytest output captures logs by default
- to see logs live during a focused run, use `-s --log-cli-level=INFO`
- this is useful when verifying newly added auth or request logging without waiting for a failure case

Refresh implementation note:
- a custom refresh view is justified once refresh-token transport must support `HttpOnly` cookies
- keep SimpleJWT token validation in `TokenRefreshSerializer`; customize only the transport/orchestration layer
- refresh-token rotation should be tested at the HTTP contract level by asserting the response updates the `refresh_token` cookie, not by reimplementing serializer internals in the test
- explicit CSRF enforcement may be needed in the custom view because a naive `@csrf_protect` attempt on the DRF function-based refresh endpoint did not produce the expected failing test behavior

Removed public Celery diagnostic regression:
- `tests/test_task_ping.py` proves `/tasks/ping/` returns `404`
- `common.tasks.ping` and its HTTP view no longer exist because no product flow
  uses them
- `tests/test_celery.py` continues to protect Celery application and broker
  configuration without exposing a public queue-producing route
- `tests/test_prod_runtime.py` protects the `celerybeat-schedule*`
  Docker-context exclusion; Git's own `check-ignore` verifies repository ignore
  behavior for schedule, `.db`, `.dat`, `.bak`, `.dir`, `-shm`, and `-wal`


### Distance and active-calorie coverage (2026-10-16)

- `backend/tests/test_distance_calories.py` covers shared definitions and units,
  arbitrary Health Connect origins, interval persistence, retry skipping, newer
  corrections, immutable origin, origin-sensitive upload hashes, negative and
  nonfinite values, invalid/missing intervals and package identifiers, daily
  timezone grouping, cross-user and same-slug-custom isolation, raw-row
  preservation, authentication and invalid daily filters.
- Android activity reader tests cover SDK unit normalization, pagination,
  timestamps and metadata. Coordinator and upload-contract tests cover all
  origins, bounded initial reads, backend-sized batches, and exact normalized
  JSON for both record types.
- Frontend tests cover the daily API endpoints, dashboard query selection and
  daily detail-chart queries. Existing raw history/mutation tests remain the
  regression boundary for synthetic daily IDs.
- Physical-device acceptance results must be recorded separately from unit
  tests; a passing JVM suite does not prove Health Connect permission grants or
  live phone-to-Django ingestion.


Physical acceptance on 2026-10-16: updated debug app installed on the authorized
Xiaomi 17 Ultra with `adb reverse tcp:8000 tcp:8000`. Device instrumentation
confirmed local readiness HTTP 200 and real reads of both new types. After the
operator signed in to the local debug account, all three explicit acceptance
tests passed. Replaying the same fixed-window import skipped 5,994 Distance
records and 1,912 Active Calories records with zero imports/updates on replay.
The test logs counts only. `ActivityMetricsDeviceTest` requires the explicit
instrumentation argument `activityMetricsAcceptance=true`; ordinary connected
test runs skip these real-health-data acceptance cases.


### Platform-prioritized activity totals and total energy follow-up

`test_health_connect_activity_aggregates.py` reproduces the alphabetical-source
bug and proves platform totals win without mixing raw writers, local midnight
closes the preceding day, snapshots stay out of raw history, replay/correction
and empty-bucket clearing work, invalid identities/buckets/versions reject, and
empty snapshots never create coverage days. CSV tests preserve raw-only export.
Total Calories Burned has its own shared definition and daily endpoint.

Android tests cover raw TotalCaloriesBurned mapping, normalized kcal, aligned
15-minute platform snapshots, partial final buckets, explicit empty buckets,
permission/transport failures and aggregate JSON without a false single writer.
The opt-in device acceptance test uploads raw records plus snapshots, replays
with no duplicate writes, then compares each daily API value with an independent
Health Connect aggregate request for yesterday using identical local boundaries.
Physical results are recorded after that test runs; previous acceptance figures
above describe the earlier raw-only implementation.


Physical follow-up acceptance on 2026-10-16 passed all three opt-in device tests.
For each of Distance, Active Calories and Total Calories, yesterday's daily API
value matched an independent Health Connect `aggregate` read over the same
Europe/Tirane day, within 0.000001 normalized units. Replay skipped 8,882 Distance,
4,793 Active Calories and 5,193 Total Calories raw/snapshot entries with zero new
imports or updates. These counts include empty reconciliation buckets and must
not be interpreted as numbers of health measurements. The 30-day physical test
took 216 seconds; two successful read/network tests alone are insufficient proof
of complete sync. Regression checks: 208 affected backend tests, 143 frontend
tests, and 187 Android JVM tests passed; web build/lint and backend static checks
also passed.


### Active Calories removal

The user chose Total Calories only. `test_retired_active_calories.py` verifies
that the shared Active Calories definition disappears from the catalog and
standard entry feed, previous entries remain stored, and new wearable uploads
reject. Current activity ingestion, reader, upload, frontend daily-query and
chart tests cover Distance and Total Calories. Prior three-metric physical
acceptance notes are retained as history; Active Calories is no longer supported
by the current Android permission set, runtime readers or daily endpoint.

### Staging AI runtime release — 2026-10-18

Staging Compose now includes pinned private Redis and an AI Celery worker sharing
the API image/environment. API startup depends on worker health. Regression checks
cover no public broker/worker ports, database dependencies, worker health, matching
images, and the existing migration-first deployment and bundle compatibility gates.

Release review regressions reproduce and fix queued jobs shifting the selected
week, non-object auth JSON, empty-only AI evidence, and exact birth-date bounds.
Production-settings subprocess tests verify shared Redis counters with separate
cache prefixes. Frontend fake timers verify polling survives a five-minute queue
wait. Provider execution bounds remain separate from the one-hour queue window.

### Steps activity detail — 2026-10-20

The frontend suite passes 629 tests across 103 files. Focused activity/detail
coverage checks default 30d, compact Steps actions and Pro gating, daily versus
Monday-based weekly bars, weekly totals/coverage tooltips, missing periods versus
measured zero, daily/source history separation, integer creation/editing, and
unchanged Distance behavior. Chart mocks include registered bar controllers and
elements alongside the existing line chart exports.

Read-only browser checks use the existing account at 320/390/768/1440px, checking
real Steps totals and all ranges, native dialog focus containment/return,
fractional-input rejection, UTC date links, history expansion, no horizontal
overflow, and unchanged HRV presentation. No API writes or page errors occurred.
Local verification scripts/screenshots remain ignored under playground and /tmp.

### Recovery compact checklist — 2026-10-20

All 633 frontend tests across 103 files pass, including four new Recovery checks:
date/history context before tools, collapsed bars and exact evidence, distinct
recorded-day counts including archived tools without inflating the active-tool
daily count, and disabled check-offs/loading copy during selected-day fetching.
Existing tests retain check-off/undo/error, Pro creation, downgrade restrictions,
archive/history, full date navigation and cancelled-dialog focus/draft coverage.

Real-account Light browser checks cover 320/390/768/1440px, actual past-day records,
the full date picker, context placement, no overflow, closed/open research, and
native modal focus containment/return. The 390px date controls fit on one row;
narrower controls may wrap. Browser verification makes no account writes. ESLint
and production build pass; no API, route or backend changes are included.

### Diet compact sections — 2026-10-20

All 637 frontend tests across 103 files pass. Four additional Diet component tests
cover context-before-checklist with archived-record undo, management menus and
edit-dialog focus/name/order payload, selected-day loading instead of zero, and
restoring a section before its food. Existing creation, selected-date/history and
failed-write tests remain green.

Focused Playwright checks cover 390px date control alignment and context order,
plus complete creation/edit/archive/restore/history/dashboard journeys at 320 and
1440px. The shared profile fixture now includes estimated_bmr; the Diet journey
uses Today's logs rather than the retired dashboard panel and waits for the actual
archived label before restoring. This fixes fixture drift, not production APIs.

Read-only real-account checks initially covered 320/390/768/1440px, 3/2/1 section columns,
19 existing foods, actual current/past-day counts, full date navigation, menu bounds,
cancelled creation/edit forms and modal focus. No API writes, page errors or
horizontal overflow occurred. ESLint and production build pass.

Two-column mobile follow-up: real-account responsive checks now assert three
desktop columns and two at 768/390/320px, including popup bounds in both columns.
Both 320/1440px creation/management journeys and production build pass. No account
writes or new page errors occurred.

### Stretching compact checklist — 2026-10-20

All 643 frontend tests across 103 files pass, including 21 Stretching tests.
Added behavior coverage verifies week navigation and hidden/archived record counts,
full date navigation beyond the strip, confirmed save/undo refreshing both daily
and week counts, independent history errors/retry, instruction expansion without
check-offs, grouped custom/archive management with restore/edit, and selected-phase
custom creation. Existing date-loading, failed-save, visibility and image tests pass.

Read-only real-account Light browser checks pass at 320/390/768/1440px: one/two-column
list behavior, side-by-side phases, full date selection, actual past-day counts,
instruction disclosure, image enlargement, management tabs and selected-phase forms.
No horizontal overflow, browser errors or tracker writes occurred. ESLint and the
production build pass. No backend or public API changes are included.

### Workouts Home compact session hub — 2026-10-21

All 650 frontend tests across 103 files pass; the Workouts slice has 176 tests.
New Home behavior coverage verifies collapsed exact sets without writes, deliberate
exercise management, deletion confirmation/cancel, duration correction from More
actions without starting timing, one empty-state creation action, existing-session
View/Continue navigation and the empty-session picker. Existing copy, export,
reorder/removal, status, errors and timing tests remain green. Tests now open the
Home menu/management mode before invoking the actions moved there.

The focused Playwright fixture journey passes at 320/390/1440px through logging,
editing, finishing, export/download, copying and routine creation; the fourth test
also preserves Training's logging-before-management order. Real-account Light
checks at 320/390/768/1440px cover actual finished/in-progress and multi-session
records, a real empty date, set disclosure, menu bounds, duration/export dialogs,
focus return and Training navigation. No horizontal overflow, browser errors or
tracker writes occurred. ESLint and the production build pass.


### FitNotes-inspired Home log A — 2026-10-21

The Home regression now verifies exact set values are immediately visible inside
an exercise target and navigating through it performs no set/session writes.
Additional coverage checks saved notes are visible and timing help opens from
the session menu without starting the clock. All 651 frontend tests, lint and
the production build pass. Real-account read-only browser checks at
320/390/768/1440px cover visible rows, menu bounds, timing-help focus return,
explicit management, Training navigation and the retained empty state, with no
overflow, browser errors or tracker writes.

The four mocked workout browser journeys pass at 320/390/1440px, covering
logging, editing, finish/reopen, export, copy and routine creation. The normal
E2E startup encountered port 5433 owned by the unrelated leet-anki database;
these API-mocked journeys were run with the existing frontend-only configuration
instead, without stopping that service. Their obsolete Home-title and notes-
disclosure steps were updated for the approved layout.


### Compact Training log — 2026-10-21

All 652 frontend tests pass. The new regression covers value-row editing and
explicitly enabled set management without writes; group-management coverage opens
the new disclosure. Existing set-save, edit, comment, ordering and completion
assertions use the compact columns. Four mocked workout browser journeys pass at
320/390/1440px, including save, edit, completion, export, copy and routine capture.
The mobile layout check verifies exercise selection before sets before entry.
Lint and production build pass. Read-only real-account checks inspect
320/390/768/1440px, row edit/cancel, comments, management and exercise selection.


### Minimal workout overview — 2026-10-21

The new component regression checks the overview omits visible timer/footer
controls and Time workout opens the existing timer without writes. Existing
correction/help tests no longer expect an inline clock or notes. All 653 frontend
tests pass. Real-account read-only checks at 320/390/768/1440px confirm minimal
cards, timing dialog, focus return and Training navigation without overflow,
errors or writes. A browser check caught CSS overriding the hidden timer flag;
controls are now conditionally rendered instead. Build and lint pass.
The four mocked workout journeys also pass, including notes opened through the
menu, export, copying and routine creation. Notes assertions use the textbox's
accessible name; the overview no longer exposes a permanent notes block.


### Workout entry-point regression — 2026-10-21

A new component test opens a saved training URL with an exercise UUID and verifies
both exercise cards appear without set-entry controls, then enters the second
exercise and returns without writes. Existing editor tests explicitly tap a card;
Home session opening now expects the log. All 45 screen tests pass. Real-account
browser checks at 320/390/768/1440px verify the exact training URL, exercise entry,
Back to workout and refresh, with no overflow, JS errors or tracker writes.
Final validation: all 654 frontend tests, the four mocked workout browser
journeys, ESLint and the production build pass. The editor's explicit library
selection, save/edit, copy/export and routine journeys remain covered.


### FitNotes-style exercise editor — 2026-10-21

All 655 frontend tests pass. The new regression steps weight up/down, increments
reps and clears the draft without writes. Existing save/edit/completion and comment
coverage remains. Read-only browser checks at 320/390/768/1440px verify input-before-
rows order, plus/minus, Clear, menu/comment access and History with no overflow,
JS errors or tracker writes. The phone menu stays within the viewport and supports
Close/Escape; planned-set submission closes it. Build and lint pass.
The four mocked workout browser journeys pass through Save, Clear, editing,
comments and planned entry via the menu, completion, copy/export and routines.


### Compact workout menu — 2026-10-21

The menu regression asserts exactly six actions and verifies management opens
without writes. Existing tests follow Manage workout into removal, cancellation,
failed-removal handling, ordering and routine capture/retry. Duration correction
and timing help are reached through Time workout; exercise cards open the editor
directly. All 656 frontend tests, four mocked workout browser journeys at mobile
and desktop widths, ESLint and the production build pass.

### Compact timing sheet and persisted timestamps — 2026-10-21

The timing component covers start/stop fields, hidden secondary options, help,
recorded timestamps, running/stopped state and the existing save/error controls.
The frontend suite passed 657 tests; the subsequent timestamp-display regression
also passes in the seven-test focused timing suite. All four workout browser
journeys, frontend lint/build and backend Ruff checks pass. Read-only real-account
checks at 320/390/768/1440px verify the light sheet, options/correction access and
no dialog overflow, JS errors or tracker writes. The 96-test backend workout,
routine and account lifecycle slice checks refresh/resume, repeat-safe stop,
finish, correction, read-only timestamps, copy reset and export. Migration 0012
is applied locally and makemigrations --check --dry-run reports no changes.

### Selective Share / Export sheet — 2026-10-22

All 660 frontend tests, four mocked workout browser journeys, ESLint and build
pass. Component checks cover selected-set filtering, mixed parent state, selecting
nothing, notes default exclusion, clipboard failure/manual copy and native-share
cancellation. Browser journeys cover Options, notes, CSV content and cancellation
at 320/390/1440px. Read-only real-account visual checks at 320/390/768/1440px verify
the collapsed checklist and expanded Options without overflow, JS errors or
tracker writes. Native sharing is mocked in tests; no external recipient is used.

### Share targets fallback regression — 2026-10-22

Share must not silently copy when Web Share is unavailable. Component coverage
checks the visible WhatsApp/Gmail/Email chooser, encoded selected summary without
notes by default, explicit copy, Back, native cancellation and non-cancellation
failure. Browser journeys force an unavailable native share API, verify app
choices and Back at 320/390/1440px, then exercise the CSV flow. All 662 frontend
tests, four workout browser journeys, lint and build pass. App links are inspected
without contacting an external recipient; the OS share sheet is mocked in tests.

### Compact Copy workout regression — 2026-10-22

All 663 frontend tests, four workout browser journeys, lint and production build
pass. Existing subset, full copy, exercise-only, selection/date retention, source
month navigation and failed-copy retry assertions follow the direct Copy flow.
The compact checklist test verifies secondary Edit/date access and one explicit
copy request. Calendar filters remain covered on the main Calendar page. Real
saved-workout checks at 320/390/768/1440px verify source calendar, selection,
Edit/date and return-to-calendar with no overflow, JS errors or tracker writes.

### Exercise selection and atomic drag order — 2026-10-22

The 667 frontend tests pass, including long-press suppression of editor opening,
selection extension, cancelled pointers, finished-session protection, confirmation,
failed deletion retention/retry and keyboard order snapshots. Six browser journeys
pass: the new 390/1440px journeys hold a card, drag its handle, verify one reorder,
cancel deletion, then confirm a selected deletion with mocked records. The 86-test
backend workout mutation slice checks ownership, authentication, finished state,
duplicate IDs, all-or-nothing deletion and stale-order rejection with set
preservation. Lint, Ruff and build pass. Real touch emulation at 320/390/768/1440px
checks long-press, multi-select and confirmation/cancel against saved workouts,
with no overflow, JS errors or tracker writes. No migration is required.

### Animated drag regression — 2026-10-22

Browser tests now reproduce the former static drag and assert that the dragged
card moves down and its neighbour moves up before release, with zero writes.
The six workout browser journeys pass. The frontend suite passes 668 tests;
the additional failed-drag rollback test passes in the six-test focused log suite.
Component checks include uneven heights, cancellation without saves, and rollback
without changing the saved sequence. Lint/build pass. Real touch checks at
320/390/768/1440px lift/drag a saved exercise and cancel before drop, observing no
overflow, JavaScript errors or tracker writes. No backend contract changes.

### Comment workout shortcut — 2026-10-22

All 50 workout screen tests pass, including the updated seven-action menu,
notes-only save, clearing, failed-save draft retention and cancellation without
another write. The 390px workout browser journey opens the shortcut and verifies
existing notes. Lint and build pass. No backend changes.

### Move open workout — 2026-10-22

All 51 workout screen tests pass. Move patches only performed_on, navigates to the
returned date, and never calls copy/create. Cancel causes no write, unchanged-date
submission is disabled, and a failed move retains the destination selection.
The 390px browser journey verifies the menu replacement, exact PATCH body and
exercise availability on the destination day. Lint and build pass. Existing
empty-day Copy previous and History copy tests remain green.

### Compact Training Screen toolbar — 2026-10-22

All 676 frontend tests and seven workout browser journeys pass. Shortcut coverage
opens rest and notes dialogs, switches exercises without writes and checks stats
access. A saved-set comment test verifies a comment-only PATCH. The timer dialog
test starts, closes, advances time and reopens without resetting the countdown.
The phone browser journey also verifies the full accessible exercise heading.
Final lint/build pass. Read-only real-account checks at 320/390/768/1440px verify
light layout, rest, notes, saved-set comments and exercise switching with no
overflow, JavaScript errors or tracker writes. The browser accessibility audit
caught and verified correction of a button label masking the exercise heading.

### Training navigation panel — 2026-10-22

All 679 frontend tests and eight workout browser journeys pass; lint/build and
`git diff --check` pass. Focused component checks cover panel shortcuts, group
creation with the current member, returning to the panel, Home, edge opening and
long-hold cancellation. Browser checks use actual Chrome touch events to open
from the edge, lift/move a row, and cancel without an ordering request. The same
journey creates a coloured group and switches editors through the panel.
Panel layouts are checked at 320/390/768/1440px and group drafts at 320/390px;
320px screenshots were visually inspected. These browser checks use mocked API
fixtures; the separate real-account probe did not reach a workout and provides
no validation evidence for this slice. Existing group cycling and ordering API
contracts are reused without backend changes.

### Rest timer alerts — 2026-10-22

All 682 frontend tests and eight workout browser journeys pass; lint/build pass.
Six timer tests cover deadline catch-up, explicit completion-only auto-start,
closing/reopening without reset, remembered per-exercise duration, changed-default
precedence, a single sound/vibration alert at the chosen gain, stopping before
expiry and disabling alerts. Audio/vibration APIs are mocked in unit tests;
hardware vibration and audible output on a physical phone remain unverified.
The Chrome workout journey adjusts seconds/volume, completes a one-second timer,
stops it and checks dialog overflow at 320/390px. The 320px dialog screenshot was
visually inspected. Browser background/locked-device delivery is not guaranteed.
No backend contract changes or backend test rerun are needed for this UI slice.

### Focused workout calculators — 2026-10-22

All 684 frontend tests, nine workout browser journeys and 123 focused backend
regression tests pass. Frontend lint/build, targeted backend Ruff checks,
`makemigrations --check --dry-run` and `git diff --check` pass. The additive local
`workouts.0013_exercise_bars` migration was applied to the development database.
No deployment was performed.

Calculator component tests cover 1–15RM output, optional rounding, failed planned
set retry, record/unit filtering, percentage presets, enabled paired inventory,
exercise-specific bars, list switching, failed equipment drafts, invalid blank
bar prevention and cancellation. Backend checks cover metadata round-trip,
owner isolation, export, invalid colours/IDs and duplicate exercise-bar rejection
without writes, alongside existing workout/record/account lifecycle coverage.

The new Chrome journey opens all three dialogs, uses an observed RM and percentage
preset, verifies the planned-set POST, edits bar/plate settings and reloads to
confirm persisted colours and overrides. Layout checks cover 1RM/set dialogs at
320/390px, equipment at 320px, and plates at 320/390/1440px. The 320px screenshots
were visually inspected. Browser API fixtures are mocked; real PostgreSQL API
integration tests independently verify account persistence and ownership.

### Compact Training history — 2026-10-22

All 694 frontend tests, 126 relevant backend tests and ten workout browser
journeys pass. Frontend lint/build, targeted backend Ruff and `git diff --check`
pass. No schema migration or deployment is required/performed for this slice.

Component checks cover comments, completed-only date totals, date navigation,
per-set estimates/volume, selected-only copy with failed-save retry, historical
editing without completion writes, current observed PR markers, pagination using
owned paths and finished-source edit restrictions. Separate stats tests cover
cardio speed/pace, rounded minute boundaries, unit partitioning and planned-total
exclusion. API tests assert the all-history query and exact copy IDs/body.

PostgreSQL tests cover all-time pagination/read-only access, range-validation
preservation, ownership and auth, appending plans without new workouts, invalid /
foreign / duplicate / excessive IDs, mismatched units, closed targets, source
preservation, repeated-occurrence ordering and no timing start. The initial
repeated-occurrence fixture used display orders 100 and 20; the diagnostic probe
confirmed the second occurrence correctly sorted first. Explicit 10/20 fixture
orders verify the intended source ordering without changing production ordering.

Chrome opens date and individual-set stats, edits an older set in place, copies
one selected set into the current occurrence and confirms rest did not start.
History overflow is checked at 320/390/1440px. The 320px flat list and both stats
dialog screenshots were visually inspected. Browser APIs use fixtures; backend
integration tests independently check persistence and transaction boundaries.

### Exercise analytics and unified overview — 2026-10-22

Validation: full frontend suite 700 passing tests; final graph/analysis/goal slice
42 passing tests after the source-link and card-label refinements. The backend
analytics/progress/statistics/metric-goal/combined-goal slice passes 106 tests.
All eleven workout browser journeys pass, and the analytics journey was rerun
successfully after the final source-link changes. Frontend lint/build, targeted
backend Ruff, migration dry-run and `git diff --check` pass. The additive local
`0014_strength_analytics_goals` migration is applied; no deployment was performed.

Coverage includes hidden-but-selectable graph points, previous/next navigation,
trend/zero-axis controls, observed/inferred record precedence (including equal
loads), 1–15 estimated RMs, remembered rep limits, all-time strict record baselines
before window filtering, month/date-filtered statistics, dated source previews,
newest-first PR history, completed cardio totals, owned workout filters and
scalar strength goals with unrounded estimated achievement. Existing completed /
planned, type/unit partition and goal correction tests remain in the relevant
backend suite.

Chrome verifies the complete graph → preview → exercise overview flow, trophy →
Actual / Estimated records, PR history → Rep Maxes graph, statistic month filters
and dated previews, goal creation and title-based editing. PNG export is tested
as a real browser download and checked for a PNG signature; native phone share
sheets are not exercised in this environment. Graph layouts are checked at
320/390/1440px; Actual/Estimated records, Stats and Goals at 320/390px. Phone
screenshots and workout/summary previews were visually reviewed. Browser APIs use
fixtures; PostgreSQL integration tests independently verify analytics contracts
and goal constraints.

### Routine management — 2026-10-25

Focused tests cover guided routine → day creation, searched/category-filtered
exercise selection, inline creation with attachment retry, independent copy,
confirmed template deletion preserving started workouts, complete-list day/exercise
ordering and stale/partial/foreign rejection. Component tests verify no writes
before order confirmation, no duplicate library creation on retry, and no workout
creation while building templates. Browser regression journeys exercise the new
actions menu when archiving/restoring and retain the routine preview/start checks.

Validation: 307 backend workout/account-lifecycle tests, 724 frontend tests,
15 existing workout browser journeys and three new routine journeys at
320/390/1440px pass. Frontend lint/build, targeted backend Ruff and the complete
backend mypy check (194 files) pass. New browser APIs use isolated fixtures;
PostgreSQL tests verify independent-copy and template-deletion persistence.

### Compact routines — 2026-10-26

Focused coverage checks compact browsing without a preamble/date navigator,
separate edit/picker/set/group dialogs, local preset drafts and cancellation,
null/zero retention, failed-save retry, named-group colour reuse, and existing
routine start selection/stale refresh. PostgreSQL tests cover atomic full preset
replacement, stale/invalid rollback, 1000-row bounds, performance-field rejection,
anonymous/foreign/archive guards, clearing and started-workout preservation.
Browser coverage and final validation results are recorded after the checks.

Final compact-routine validation: 310 workout/account-lifecycle backend tests
and all 730 frontend tests pass. The default parallel frontend rerun suffered
cross-feature timeouts under runner pressure; rerunning with `--maxWorkers=2`
passed without changing assertions or the 5-second test timeout. Focused routine
checks (23 tests) also pass without unhandled pointer errors. All 19 workout browser
journeys pass across the full 18-case run plus the added direct-row-ordering case;
the four routine cases were rerun successfully after the final refinements.
Frontend lint/build/format checks, backend Ruff and full mypy (194 files), and
`git diff --check` pass. No model changes or database migration were introduced.

Actual screens were captured in Light/Dark at 320/390/1440px, using fixture APIs.
Headers and action footers remain visible while dialog bodies scroll. The local
before/after gallery checks all six screen choices and image assets, both themes,
three source widths and phone/desktop gallery layout, including image enlargement,
with no page overflow or JavaScript errors. Native mobile keyboards are not part
of these desktop-Chrome viewport checks. No staging deployment was performed.

Routine group chooser refinement (2026-10-26): five component tests cover focused
creation, swatch selection, named-group joining and unlinking, cancellation/focus,
failed-save retry and duplicate-name rejection. Existing workout group tests also
run because both editors share the same palette. A PostgreSQL integration test
starts a day containing two group members, verifies both frozen labels/colours and
planned sets, then unlinks the template occurrence and checks the started workout's
exercise snapshots remain unchanged. The fresh response clock is intentionally not
part of that snapshot assertion.

Browser journeys create a group on Dips, link Flat Dumbbell Fly, check the member
list and pressed marker, verify adjacent same-colour rails, and start the planned
workout with copied groups. The flow runs at 320/590/1440px in Light/Dark and checks
44px swatch targets and page containment. Screenshot inspection includes the new
form, selected group and routine rails. An initial cold page-load timeout occurred
before UI interaction; a traced rerun completed without application changes.

Final group refinement validation: all 734 frontend tests pass with two workers
when run on their own. All 25 workout browser journeys pass sequentially (six
new group journeys plus 19 existing regressions), and 23 focused backend routine
tests pass. Lint, build, formatting, targeted backend Ruff and diff checks pass.
The simultaneous broad runs were interrupted after widespread unrelated timeouts
under measured shared-runner CPU/memory pressure; the isolated sequential reruns
passed without changing assertions or timeouts. New/group-selected/routine-rail
captures were inspected at phone and screenshot widths in Light/Dark. No migration
or staging deployment was performed.


### Calendar workspace — 26 October 2026

Focused coverage includes exact decimal comparisons and every operator, same-set
weight/reps matching, kg/lb separation, zero versus unknown, planned-set exclusion,
category Any/All within one session and matching-entry completion classification.
Dialog tests cover invalid numeric drafts, Apply/Cancel and recorded-unit defaults.
Component tests cover retained saved labels, full untrimmed preview/copy sources,
read errors versus empty data, disabled pending controls, local inspected-date
highlighting, explicit Home navigation, matching-day navigation, shared Month/List
filters, wide panel/phone popup and owner-keyed display preferences. Malformed or
blocked storage safely defaults. Twenty-one focused tests pass, including the
retained empty-date preview message.

The dedicated calendar browser fixture checks the month-first phone geometry,
combined filters, full-source previews, local date selection, matching-day navigation,
explicit Go to workout, wide panel/phone popup, Escape dismissal and month jump in
Light/Dark. Its route handler rejects any workout request other than GET. Existing
workout journeys also exercise logging, copying and source-preview drill-down.
Screenshots use synthetic data, not live account records. No backend code/schema
changed; browser reads use the existing owner-scoped API contract.

Calendar cleanup final validation: all 750 frontend tests across 115 files and
all 28 calendar/workout browser journeys pass. ESLint, the production build and
formatting checks pass. Visual fixtures cover Light/Dark at 320/390/1440px with
no page overflow or browser script errors. This is local verification only.


### AI Insights UI refinement — 27 October 2026

Ignored scenario list: `playground/ai-insights-cleanup-scenarios.md`. Focused tests
cover collapsed provider/new-review setup with a saved result, first-use and app-key
availability, empty data, explicit consent, model/period/preview consent resets,
pending and failed generation preserving the saved result, successful retry,
legacy review formats and original saved evidence. Date/number formatting covers
cross-month/year boundaries, saved timezone, missing versus zero and observed-day
coverage. The existing API-helper checks remain in the focused slice; 19 tests pass.

Nine dedicated browser journeys use intercepted fixture APIs, never NVIDIA. They
cover Light/Dark at 320/390/1440px, no implicit generation or key writes, distinct
saved/current evidence, model/timeframe changes, generation failure/retry/success,
result focus, initial key setup and clearing the credential after save, and saved-
read failure/retry. The read-error assertion allows the existing automatic retries
to finish; production retry policy is unchanged. No horizontal overflow or browser
script errors occurred. Current snapshots are in ignored
`.lavish/ai-insights-cleanup/assets/`. Final saved-review section starts at y≈510px
at 320px, 489px at 390px and 493px on desktop, versus the original fixture's
1625px at 390px and 1298px on desktop. Different fixture text does not affect this
above-result geometry. No backend/schema changes or real provider calls were made.

Final AI UI validation: all 757 frontend tests across 116 files pass, as do the
nine AI browser journeys, ESLint, Prettier and the production build. Validation
used synthetic API fixtures; there were no real provider requests or deployment.


AI minimal-copy follow-up (2026-10-27): a failing component test first reproduced
Remove key living outside the replacement form. It now checks the shared form,
disabled replacement, visible removal and absence of repeated provider/page copy.
Browser checks assert matched button top/height and compact widths, alongside the
existing consent, saved/current scope and retry checks. Nine main journeys plus two
560px theme cases pass. Copy changes preserve accessible control names; concise
visible labels do not change request payloads. Encryption/quota context and visible
sharing inclusion/exclusion context remain. No backend/API or provider call changes.

Final minimal-copy checks: all 758 frontend tests across 116 files pass, along
with 11 AI browser journeys, build, lint and formatting checks. Verification uses
synthetic fixtures with no real provider calls. Changes remain local.


### AI generation failure remediation — 27 October 2026

A mocked provider 404 first reproduced the generic message. Regression checks now
verify a model-specific Choose another model action and safe numeric-status logs.
Parameterized malformed-content and invalid-evidence cases reproduce the generic
format/validation failure paths and verify actionable messages and safe stage/type
metadata. Sentinel provider contents and credentials are absent from logs and UI.
The complete AI backend slice passes 49 tests; Ruff and focused mypy pass. Mypy first
failed while initializing its read-only SQLite cache; a fresh task cache at
`/tmp/longevity-ai-mypy` resolves the tooling issue without changing application code.

Read-only cache inspection found two generic failed jobs. A synthetic request to
the configured Nemotron 3 Super endpoint returned 404 although the live catalog
still listed it. Nemotron 3.5 returned 200 and passed strict validation with a
representative synthetic tracker fixture. No user health values were sent and no
review rows were created. Both reloaded local web and worker processes report the
new default; saved-review count remains seven. This is local remediation, not a
staging/production deployment or a claim that every provider/model is available.
The user's next actual review still requires their explicit sharing action in UI.

### Consistency UI verification — 27 October 2026

Six route tests cover summaries, exact UTC range, legend, initially collapsed
explanation, date-specific metric links, neutral recent-gap copy, loading/error,
and empty states. A browser check first reproduced the 32px day target; it now
passes with 64px day links. Eight focused browser cases cover 320/390/768/1440px
in Light and Dark, no horizontal overflow, seven day links, explanation disclosure,
and keyboard navigation to the correct metric/date. Production build, targeted
ESLint and Prettier checks pass. Synthetic API fixtures only; no backend or API
contract changes. The broader pre-existing cross-page check currently stops on
the Metrics page's obsolete Edit-button selector, before reaching Consistency.

### Sleep UI verification — 27 October 2026

Nineteen tests across the Sleep route, chart, insights API and target-preference
API pass. The route verifies exact UTC range and a collapsed editor when data
exists while retaining save, validation, pending/error, and empty-state checks.
The chart test verifies full dates in its accessible description.

Twelve focused browser checks pass: overview/disclosure/overflow at
320/390/768/1440px in Light and Dark, editor alignment at 390/1440px, target-line
geometry, and focus preservation through a delayed target recalculation. The
focus and geometry checks reproduced failures before the fixes. Sparse and
mixed recorded/missing-night fixtures avoid real health data. Build, targeted
ESLint, Prettier and diff checks pass. A final browser rerun needed unrestricted
local-server startup after the sandboxed test server failed to start; it passed.
No backend/API changes or provider calls were involved.

### Settings UI verification — 27 October 2026

Forty focused tests across Settings, PersonalInfoPanel and AccountPanel pass.
Personal info is initially hidden and must be expanded before editing; existing
save/clear/failure/retry checks remain. Settings error assertions now target their
regions rather than the old section order. Checkout, portal and confirmation-state
tests continue to pass after moving plan discovery ahead of data tools.

Twelve browser checks cover the overview at 320/390/768/1440px in both themes,
draft preservation, direct `#personal-info` access, CSV modal overflow/focus return,
Free-plan discovery at 320/1440px and account download/deletion at both widths.
The initial collapsed-state assertion reproduced the expanded form. The older
deletion fixture rejected personal-info GETs to `/api/v1/me/`; an ignored mocked
request probe confirmed GET and DELETE share that path. The fixture now falls
back for reads and still asserts deletion method/body and password-error retry.
All browser calls use synthetic fixtures. Build, targeted ESLint, Prettier and
diff checks pass; local Vite startup required running outside the sandbox.

### Compact tracking-date verification — 27 October 2026

Thirty-five focused component/screen tests pass across the shared date control,
Recovery, Diet and Stretching. Tests retain date-specific logging and the
today-anchored history checks. Shared-control tests cover initially hidden input,
older-date selection, focus return, Escape/outside dismissal and Today.

Nine browser checks cover all three views at 320/390/560/1440px in both themes
plus a focused Diet input check. They verify the absence of the old arrow row,
calendar focus and bounds, arbitrary dates, unchanged recent-week labels, strip
selection, Today and no horizontal overflow. Five Recovery/Diet browser logging
journeys also pass. Their older Recovery assertions had assumed checklist-first
order and a removed dashboard card; a local fixture-snapshot probe confirmed the
current date-first view and Today's logs link, and the assertions now target them.
Build, targeted ESLint, Prettier and diff checks pass. API fixtures are synthetic;
no backend contracts or data models changed.

### Current Plan layout checks — 27 October 2026

Thirty-three Settings tests pass, including an explicit Wearables label and
connection value, paid price/interval text, renewal/cancellation, portal and
checkout flows. Fourteen browser cases pass: the Settings overview at
320/390/560/768/1024/1440px in Light and Dark, plus two Free-plan cases. The
six-cell plan grid verifies matching desktop column positions. Build, targeted
ESLint, formatting and diff checks pass. An initial stalled concurrent run caused
unit and browser timeouts; separate reruns passed with the original timeouts.
No backend contracts or billing logic changed.

### Staging release verification — 27 October 2026

Release #56, runtime follow-up #58 and promotion #57 deployed staging commit
`8c576c70ebce55f946516713841be3d5f0753496` in successful workflow
https://github.com/elvisrepo/long/actions/runs/40534122364.
All 760 frontend tests passed after compatible undici/zod audit fixes, with zero
audit findings, lint, formatting and build passing. Backend full CI/type checks
and production smoke passed. A failing runtime-model regression then drove the
Compose correction; 42 focused deployment/runtime/bundle tests passed, followed
by successful full CI and host-bundle compatibility checks.

Independent post-release acceptance verified migration 0015, worker health, model
3.5 and seven GET endpoints inside a read-only database transaction. Public checks
verified eight SPA deep links, health, new UI assets, anonymous 401s and missing
asset/API handling. Seven browser journeys used the live staging assets with
synthetic API interception. No real-account browser sign-in or AI generation is
claimed. See EC2-041/042 for bundle, image, rollback and SSM evidence.

### SyncVitals branding — 2026-10-28

Browser-title, navigation, account-download, and workout-download expectations
use SyncVitals. Account JSON and metric CSV responses advertise
`syncvitals-account.json` and `syncvitals-metrics.csv`; browser workout downloads
use `syncvitals-workout-<date>.csv`. Password-reset tests check the branded
subject and body. Legacy browser storage and Android package/Keystore identifiers
remain unchanged for compatibility.

Validation: 760 frontend tests, lint, build, touched-file formatting, 48 focused
backend tests and Python lint pass. Android debug assembly and 193 JVM tests
pass; APK inspection confirms the SyncVitals label and unchanged package ID.
An additional 23 web/mobile authentication regression tests pass. On 2026-10-28,
ADB installed debug 1.4/code 5 over debug 1.3/code 4 on the authorized phone,
without uninstalling. Both APKs have the same signing certificate; package ID
`com.viridiandome.longevity` and original installation timestamp were retained.
The `tcp:8000` reverse tunnel is active and the app opens with SyncVitals branding.
Backend logs confirm phone requests reach local Django; the old refresh token
was rejected and the app presented login. After the owner signed in, mobile
login returned 200, subscription and wearable-connection reads returned 200, and
authenticated wearable uploads returned 201. These checks confirm accepted
uploads, not a comparison of every imported health value. No
instrumented Android UI suite was run. The temporary phone screenshot was removed
because the login form contained visible credentials. A browser
probe checks all four auth pages at 320/390/873/1024/1440px, with branded titles
and logos, no horizontal overflow, and no runtime errors. Both account
export/deletion browser checks pass. Six existing shared-control layout checks
fail on the Workouts 14px date field (expected 16px) and Diet management/date
alignment; the probe confirms identical measurements with both app names.
Those assertions were not weakened or changed by this branding slice.

The same day, staging assembly, vital lint, and 196 staging JVM tests passed with
`https://staging.syncvitals.space/` as the API origin. ADB installed
`app/build/outputs/apk/staging/app-staging.apk` over the existing staging app,
updating 1.3-staging/code 4 to 1.4-staging/code 5 without uninstalling. Package ID
`com.viridiandome.longevity.staging`, signing certificate, and original installation
timestamp were retained. The installed APK has the SyncVitals label and was
launched on the phone. Public staging readiness returned 200; a new authenticated
staging journey was not performed by the agent. Staging uses HTTPS directly and
does not depend on the local ADB reverse tunnel. The pilot variant was not updated.

README product previews were refreshed from the authenticated local web app on
2026-10-28. The gallery uses linked images displayed at 180px wide, with
original-resolution files opening on click. Image links use direct
`raw.githubusercontent.com` URLs pinned to the existing asset commit, bypassing
GitHub's internal file navigation and its `?raw=true` redirects. This opens the
browser's image viewer and survives deletion of the working branch. Update the
asset commit when replacing screenshots. Dashboard, Steps, Workouts, and AI
Insights share one row at the reviewed 838px content width, with aligned tops
and white gutters. Narrower viewports can wrap naturally. There is no separate
expandable AI section. This replaces the unreadably narrow 200px-high thumbnails.
Three curated JPEGs in
`docs/screenshots/readme/` use a 390 × 960px mobile viewport at 3× pixel density
(1170 × 2880px): Dashboard, Steps, and a recorded workout.
The AI Insights PNG is the owner's supplied 636 × 1069px capture,
copied without edits; it retains its historical logo. Body Weight and workout
progress previews, followed by Diet, Recovery, and Stretching previews, were
removed at the owner's request. The development-only Router badge is hidden in the capture
browser; app data is not mocked. Workout/date/graph selections are read-only, and
the capture guard observed no account mutations or runtime errors. The README
identifies the local captures and supplied AI capture separately. Raw capture
metadata stays under ignored `playground/`; the temporary authenticated browser
state is removed after capture. Do not store credentials in capture scripts.

### AI review models and validation — 2026-12-24

`test_ai_insights.py` covers the two-model allowlist and labels, retired model IDs
rejected before any provider call, per-model request settings (fast: thinking off;
thorough: `reasoning_budget` 3000) and timeouts (90/150 s), a timeout message naming
the model's limit, the Celery soft limit exceeding the slowest model by 15 s,
first-JSON-object parsing (stray brace, second object, plain/json fences, preamble)
and dropping unsupported suggestions while keeping supported ones. Unit tests mock
`urlopen`; live model checks are manual benchmarks with synthetic data recorded in
`50-ai-review-models.md`. A full-stack local check (API → Redis → Celery → NVIDIA
with the server default key) returned ready reviews from both models (6 s / 44 s).
`latest_record_on` tests cover the Berlin local-date boundary and ignore future,
foreign and unfinished-without-sets records; `emptyPeriodMessage` covers no
records, records ending before the period, and today-only records.

### Set drag ordering — 2026-12-24

Backend `test_workout_ordering.py` covers the atomic set reorder: preserved set
fields, stale `expected_order` 409 without writes, incomplete/duplicate/foreign IDs
400, unauthenticated 401, foreign occurrence 404 and finished workout 400. The
removed per-set move tests went with the endpoint.

`workout-screen.test.tsx` covers keyboard, handle drag, hold-to-lift without
opening the editor, a touch hold that survives the browser's `pointercancel`,
an uncancelable touchmove that drops the lift, rejected-save rollback and
disabled handles on finished workouts. The fixture Playwright journey reorders
sets by mouse handle, press-and-hold and keyboard at 390/1440px, and at 390px
dispatches real CDP touch input: a quick swipe still scrolls the page, and a
500 ms hold then drag reorders while the scroll position stays fixed.

Chrome marks a whole touch sequence uncancelable when it starts during a fling,
so touch tests must let a previous flick come to rest before holding. Set-entry
loops wait for each saved row (`recordSets`) because the entry form's post-save
reset can overwrite the next weight under parallel load.
