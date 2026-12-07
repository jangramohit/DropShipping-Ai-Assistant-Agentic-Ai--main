---
status: current
owner: unknown
last_verified: 2026-12-07
applies_to:
  - frontend/src
  - backend/app/main.py
  - backend/app/voice.py
---

# Main journeys

All actors below are the same unauthenticated local operator. API access itself is not an authorization boundary. See the [API inventory](../generated/api-reference.md) for exact routes.

| Journey / trigger | Preconditions and main flow | Alternate / failure paths | Result and evidence |
|---|---|---|---|
| Explore a product (`#discover`) | API running; live mode has a key or explicit demo selected. Enter niche/audience/region/language/cap → POST research → poll report → inspect dated signals and hypotheses | Unavailable RSS permits hypotheses with no fabricated evidence; missing key rejects creation; invalid output/citations fails saved report; operator retries failed record | `reports` contains input, sources, status and result; [MarketResearch](../../frontend/src/MarketResearch.js), [discovery](../../backend/app/discovery.py) |
| Turn an idea into ad drafts | Select saved idea → `#sell` query identifies report/idea → fetch saved report → carry name/audience/language → operator supplies confirmed facts, price, variable cost/platforms/budget → queue and poll campaign | Refresh rehydrates source from URL; unknown idea shows error; facts and price are not automatically confirmed; generation failure can retry; nonpositive economics warns | Saved `campaigns`, copy/JSON export; [SellingStudio](../../frontend/src/SellingStudio.js), [selling](../../backend/app/selling.py) |
| Listen to customers (`#voice`) | Own permitted review text; paste lines or load CSV → parser strips irrelevant columns/deduplicates → queue → poll list → inspect full original cited reviews | Wrong CSV shape/size or fewer than three unique reviews is rejected; unknown citations fail; demo explicitly illustrative; no findings is valid live output | Saved `voices` includes original reviews and finding counts; [CustomerVoice](../../frontend/src/CustomerVoice.js), [voice](../../backend/app/voice.py) |
| Convert a review finding into work | Successful voice report and existing launch plan → choose plan → add supplier check | Invalid index/non-success report conflicts; missing plan/report returns 404; repeated same finding adds no duplicate | Task with report/review IDs, `todo` state and launch-day deadline in `launches`; voice router owns transaction |
| Prepare a launch (`#launch`) | Product/date → create nine dated tasks → update statuses/notes → filter to-do, overdue, blocked or completed work → search within the selected view | Overdue shows unfinished tasks due before today in Asia/Kolkata (including blockers, excluding tasks due today); invalid task/status rejected; pre-launch dates can already be overdue; date suggestions are not readiness guarantees | Saved checklist survives reload; saving notes reflects server-trimmed whitespace and returns the control to Saved unless newer edits were made while saving; [LaunchPlanner](../../frontend/src/LaunchPlanner.js), [launch](../../backend/app/launch.py) |

Launch task search matches titles, descriptions, categories and saved notes, ignoring case and surrounding search whitespace. It combines with the selected status filter and shows a result count; Clear search preserves that filter. Selecting or creating another plan resets both controls. Search is local to the loaded plan and is not persisted.

The public landing page (`/`, `#landing`) links into workspace Overview (`#home`); Guide is `#guide`. Aliases in [App.js](../../frontend/src/App.js) include `research`, `selling-studio`, `customer-voice`, `launch-planner` and `performance` → `launch`.

Legacy API-only journey: create a catalogue run → worker executes research/source/propose → approve exact hash/version before expiry → record simulated order atomically → inject delay/delivered scenarios. Rejection places no order; changed/expired offers require review; policy failure becomes NEEDS_REVIEW. See [business rules](business-rules.md). The UI currently offers neither catalogue/order pages nor the README's former “Product lab”.
