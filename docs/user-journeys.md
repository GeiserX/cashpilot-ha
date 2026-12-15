# User journeys: what user testing found

## What was tested, and how

- **When:** the walks ran on 2026-12-15. Judging and fix reviews continued into 2026-12-16.
- **What:** this integration. The original walks used `main` at `7b2dc17` (v1.1.3 plus 18 commits). The re-walks used `7b2dc17` with the fix branches merged on top (see "Builds" below).
- **Who walked:** blinded agent walkers. Each one had a persona, a goal per journey and a budget of 40 actions per journey. They saw only the public docs and the product, never the source.
- **Where:**
  - A throwaway Home Assistant 2026.12 in a local container, set up from scratch by each walker.
  - A throwaway CashPilotClub 3.7.0 server in a local container, with no earners and no earnings data.
  - Headless Chromium for every walk.
  - The phone walk used a phone-size Chromium viewport (390 and 412 px wide). No Android emulator or real phone was used for this integration.
- **Scoring:** an independent scorer graded each walk from the transcript and screenshots only. An independent verifier then reproduced each finding on a clean install. A judge compared every re-walk with its original walk.

**How to read the outcomes.** "Done with help" mostly means the walker broke a method rule, not that the product blocked it. Examples are typing a deep URL instead of using the menu, or clicking something that was not in the last screenshot. The findings below say where the product itself got in the way.

### Builds

| Label | What it contains |
|---|---|
| main | `7b2dc17` |
| fix set 1 | main + `tau/fix-ha-form-keeps-input` up to `a7fb8b0` + `tau/fix-ha-device-name` `9286248` + `tau/fix-ha-docs` up to `253605e` |
| fix set 2 | fix set 1 + `cd288bd` (Developer tools path) |
| fix set 3 | fix set 2 + `b8ac4af`, `0238a90` (dashboard and button docs) |
| fix set 4 | fix set 3 + `8aff7d2` (Overview favourites docs) |

`c992c75` (form names the empty field) and `02825c1` (plain-words help text) came later. No walk ran on them.

## Surfaces and personas

- **W6, self-hoster A:** runs their own server, fresh Home Assistant, no HACS, at ease with a shell. Desktop browser and shell.
- **W7, self-hoster B:** the same persona, walked a second time by another walker. Desktop browser and shell.
- **W8, advanced user:** wants full control (admin key), a control and an automation from the docs. Desktop browser and shell.
- **W9, phone user:** the integration is already connected with a read-only key. They check it from a phone-size screen. Touch only, no shell.

## Journeys

D = done. M = done with a minor issue. H = done with help. Actions are the user actions in the journey; all stayed under the budget of 40. Time is from the start of the journey to the first useful result, with the time to the done condition in brackets.

| Journey | Persona | Walk | Outcome | Actions | Time to first useful result | Date | Build |
|---|---|---|---|---|---|---|---|
| J1 Set up Home Assistant | W6 | original | D | not counted | 34 s (396 s) | 2026-12-15 | main |
| J1 Set up Home Assistant | W6 | re-walk | D | 10 | 11 s (47 s) | 2026-12-15 | fix set 1 |
| J2 Install without HACS | W6 | original | H | not counted | 77 s (177 s) | 2026-12-15 | main |
| J2 Install without HACS | W6 | re-walk | H | 12 | 8 s (63 s) | 2026-12-15 | fix set 1 |
| J3 Connect to the server | W6 | original | M | not counted | 12 s (45 s) | 2026-12-15 | main |
| J3 Connect to the server | W6 | re-walk | H | 6 | 17 s (35 s) | 2026-12-15 | fix set 1 |
| J4 See it every day | W6 | original | M | not counted | 82 s (121 s) | 2026-12-15 | main |
| J4 See it every day | W6 | re-walk | M | 22 | 44 s (118 s) | 2026-12-15 | fix set 1 |
| J5 Wrong key, unreachable server, recovery | W6 | original | H | not counted | 26 s (106 s) | 2026-12-15 | main |
| J5 Wrong key, unreachable server, recovery | W6 | re-walk | H | 19 | 15 s (102 s) | 2026-12-15 | fix set 1 |
| J1 Set up Home Assistant | W7 | original | D | ~10 | 44 s | 2026-12-15 | main |
| J1 Set up Home Assistant | W7 | re-walk | D | 8 | 2 s (76 s) | 2026-12-15 | fix set 1 |
| J2 Install without HACS | W7 | original | H | ~15 | 25 s (111 s) | 2026-12-15 | main |
| J2 Install without HACS | W7 | re-walk | H | 12 | 20 s (98 s) | 2026-12-15 | fix set 1 |
| J3 Connect to the server | W7 | original | M | ~10 | 28 s (62 s) | 2026-12-15 | main |
| J3 Connect to the server | W7 | re-walk | D | 5 | 17 s (23 s) | 2026-12-15 | fix set 1 |
| J4 See it every day | W7 | original | H | ~20 | 81 s | 2026-12-15 | main |
| J4 See it every day | W7 | re-walk | H | 5 | 38 s (65 s) | 2026-12-15 | fix set 1 |
| J5 Wrong key, unreachable server, recovery | W7 | original | H | ~25 | 45 s (186 s) | 2026-12-15 | main |
| J5 Wrong key, unreachable server, recovery | W7 | re-walk | H | 21 | 39 s (132 s) | 2026-12-15 | fix set 1 |
| J1 Set up and connect with full control | W8 | original | H | ~31 (walker's count) | 52 s (157 s) | 2026-12-15 | main |
| J1 Set up and connect with full control | W8 | re-walk | H | 25 | 165 s | 2026-12-15 | fix set 2 |
| J2 Use a control | W8 | original | M | 8 (walker's count) | 12 s | 2026-12-15 | main |
| J2 Use a control | W8 | re-walk | H | 5 | 17 s | 2026-12-15 | fix set 2 |
| J3 An automation from the docs | W8 | original | H | ~13 (walker's count) | 116 s (150 s) | 2026-12-15 | main |
| J3 An automation from the docs | W8 | re-walk | H | 23 | 135 s | 2026-12-15 | fix set 2 |
| J4 Wrong key for the job | W8 | original | H | ~29 | 107 s (176 s) | 2026-12-15 | main |
| J4 Wrong key for the job | W8 | re-walk | H | 33 | 43 s (661 s) | 2026-12-15 | fix set 2 |
| J1 Earnings | W9 | original | H | ~17 | 19 s (53 s) | 2026-12-15 | main |
| J1 Earnings | W9 | re-walk | H | 11 | 19 s (36 s) | 2026-12-15 | fix set 3 |
| J1 Earnings | W9 | second re-walk | H | 7 | 18 s (40 s) | 2026-12-15 | fix set 4 |
| J2 Health | W9 | original | H | ~36 | 3 s (32 s) | 2026-12-15 | main |
| J2 Health | W9 | re-walk | H | 8 | 4 s (14 s) | 2026-12-15 | fix set 3 |
| J2 Health | W9 | second re-walk | H | 16 | 7 s (304 s, with 3.5 min of planned waiting) | 2026-12-15 | fix set 4 |
| J3 Keep it on the first page | W9 | original | H | ~35 | 63 s (81 s) | 2026-12-15 | main |
| J3 Keep it on the first page | W9 | re-walk | H | 20 | 90 s (98 s) | 2026-12-15 | fix set 3 |
| J3 Keep it on the first page | W9 | second re-walk | M | 23 | 89 s (129 s) | 2026-12-15 | fix set 4 |

All 17 re-walk journeys met their done condition. Times include agent think time, so they are only a rough guide.

## Findings

Severity is the independent verifier's. The re-walk verdict is the judge's: PROVEN, NOT PROVEN or NOT EXERCISED.

### Fixed

None of these branches is merged yet.

| Id | Severity | What the user saw | Root cause | Fix (branch, SHA) | Re-walk verdict |
|---|---|---|---|---|---|
| B (W6-10, W7 CF-11) | minor | After "Invalid or insufficient API key." or "Failed to connect…", the form reset the URL to the add-on address and emptied the key. | The flow showed the form again with its defaults, not with what was typed. | `tau/fix-ha-form-keeps-input` `6f70318`, `a7fb8b0` (head `c992c75`, approved in review) | PROVEN. Both errors kept the typed URL and key; the walkers changed only the URL. |
| W7 CF-05 (HI-1) | minor | The API key showed in clear text on the setup form. | The key field was a plain text field. | `tau/fix-ha-form-keeps-input` `6f70318`, `a7fb8b0` | PROVEN on the setup form. Re-authenticate form: NOT EXERCISED (unit test only). |
| (no walk id) | — | Blank credentials gave "Invalid username or password" although nothing was sent. | The form had no check for empty fields. | `tau/fix-ha-form-keeps-input` `c992c75` | Not re-walked. |
| D (W6-05, W7 CF-06, W8 CF8, W9 F-6) | minor | The device was named "CashPilot", the old brand. | Device and entity names still used the old brand. | `tau/fix-ha-device-name` `9286248` (approved in review) | PROVEN for the name. It made tile titles worse; see Open. |
| W6-01 | minor | The README Quick start asked for a username and password, not an API key. | The Quick start predated API-key setup. | `tau/fix-ha-docs` `1e96b6a` | PROVEN |
| G (W6-02, W7 CF-01) | minor | The manual install said "copy the folder" but not how to get it. | The docs gave no clone command or download. | `tau/fix-ha-docs` `f9f9dd0`, `253605e` | PROVEN. All three walkers cloned with the documented command. |
| G (W6-03, W7 CF-02, W8 CF12) | minor | `custom_components/` did not exist on a fresh Home Assistant. | The docs assumed the folder existed. | `tau/fix-ha-docs` `f9f9dd0` | PROVEN |
| G (W7 CF-03) | minor | The docs did not say how to restart Home Assistant. | The docs said only "Restart Home Assistant". | `tau/fix-ha-docs` `f9f9dd0` | NOT EXERCISED end to end. Walkers typed the System URL. The power-icon step then worked. |
| E (W6-06, W7 CF-07, W8 CF7) | minor | Fleet sensors appeared although the docs said "only if fleet mode is configured". | The server counts itself as a worker, so the sensors appear; the docs said otherwise. | `tau/fix-ha-docs` `dfbdad3` (docs explain it) | PROVEN. Walkers read the new explanation. The sensors still appear. |
| W8 CF3 | minor | The automation examples could not be pasted as written. | Each example had a top-level `automation:` wrapper and no place to paste it. | `tau/fix-ha-docs` `872ddd5` | PROVEN. Pasted into "Edit in YAML" and saved with no edits. |
| W8 CF4 | minor | The example failed with "Action notify.mobile_app_phone not found". | The example named a phone notifier with no note to replace it. | `tau/fix-ha-docs` `872ddd5` | PROVEN for the replacement. No fallback is offered for users without the companion app. |
| H (W7 CF-08, W9 F-1, F-7) | minor | No figures on the Overview after setup, and no docs on how to add them. | The docs had no dashboard guidance. The first fix (`b8ac4af`) sent people to "Add to a dashboard", which needs a dashboard you have taken control of. | `tau/fix-ha-docs` `b8ac4af`, then `8aff7d2` (approved in review) | NOT PROVEN with `b8ac4af`: dead end "please take control first". PROVEN with `8aff7d2` on the automatic Overview. The route for an owned dashboard is NOT EXERCISED. |
| W9 F-5 | minor | The README image showed a Collect earnings button that a read-only key never gets. | The image shows an admin-key setup and the text did not say so. | `tau/fix-ha-docs` `b8ac4af`, `0238a90` | PROVEN for the alt text. The image itself is unchanged. |
| HI-7 | minor | The connect form's help text used environment-variable names and an HTTP endpoint. | Developer wording in the form strings. | `tau/fix-ha-connect-wording` `02825c1` (approved in review) | Not re-walked. |

### Open, and NEEDS-FIX with an owner

| Id | Severity | What the user sees | Status |
|---|---|---|---|
| Device-name tile regression | minor (made worse by a fix) | With the new name, every desktop Overview tile reads "CashPilotClu…", so the six tiles cannot be told apart. Before, they read "CashPilot Tot…", "Tod…", "Mo…", "Act…". At phone width, Total and Today differ only in "Tot…" and "Tod…". | NEEDS-FIX, owner decides: shorter entity names, or drop `9286248`. Keep the branch separate until then. |
| A (W6-08, W6-09, W7 CF-10, W8 CF2) | major | No way to change the key or URL of a working entry. "Add hub" for the same server stops with "This CashPilotClub server is already configured." without checking the key. The only route is Delete, which warns that devices and entities "will be permanently deleted". | Open by decision. Entity IDs and history survive a re-add; the device ID changes. Seen again in every re-walk. |
| W8 CF1 (HI-11) | minor | A read-only key with "Read-only key" unticked is accepted silently. The entry gets no controls, and no form, log or repair says why. | Open by decision. |
| C (W6-04, W7 CF-13, W8 CF10) | minor | The URL field is pre-filled with the add-on's address, also for people without the add-on. | Open by decision. The docs do mention it. |
| F (W6-07, W7 CF-09, W9 F-2) | minor | Earnings read "Unknown" and nothing in Home Assistant says it means "no readings yet". Only `docs/usage.md` says so. | Open by decision. |
| W9 F-3 | minor | No way to see when the integration last fetched data. "Last updated" moves only when a value changes. | Open. No fix attempted. |
| H follow-up | minor | `8aff7d2` was proven on the automatic Overview only. | The owned-dashboard route is untested. |
| R-W7 CF3 | minor | "Invalid or insufficient API key." does not say which of the two it is. | New in the re-walk. Open. |
| Residual from G | minor | The manual install gives SSH or Samba as examples but no literal copy commands. | Open. |
| HI-2 | minor | Home Assistant connects to a server that has not finished first-run setup and shows 0 and "Unknown" with no hint. | Noted. The first-run state came from the test setup. |
| S-6 | minor | The integration ships in English only. | Owner. |
| HI-25 | cosmetic | The public repo root lists `.beads`, `.claude`, `AGENTS.md`, `CLAUDE.md` next to the user docs. No bead data is published. | Owner. |

### Cosmetic or reported only

- **W7 CF-04:** the docs say the old name was used "up to version 1.1.3", but 1.1.3 already shows "CashPilotClub". Still present in the re-walks.
- **W8 CF6:** the example notification reads "Today: $unknown Month: $unknown Total: $unknown" on one line. Still present.
- **W8 CF5:** two examples use Honeygain entities that exist only once Honeygain is deployed.
- **W6-11, W7 CF-12:** after deleting the only entry, the page header still says "6 entities" until a reload. This is the Home Assistant frontend; nothing is orphaned.
- **W8 CF9:** pressing Collect earnings shows no toast, only an Activity entry. This is standard Home Assistant button behaviour.
- **W8 CF13:** "Run actions" shows no toast. Home Assistant core.
- The server's own page still says "Welcome to CashPilot". That is the server, not this integration.
- At phone width the Usage table on GitHub clips its descriptions.
- **Not reproduced by the verifier:** W6-12, W8 CF11, W9 F-4, F-8, F-9.
- **Home Assistant core, not ours:** HI-12 to HI-29 (onboarding map, restart dialogs, picker layout, translation spelling and similar).

## What held up

- Onboarding a fresh Home Assistant: done in every walk.
- With the fixed docs, all three desktop walkers installed without HACS using only the documented clone, folder and copy steps.
- Connecting with the read-only key went straight to "Name and assign" with one device and six sensors.
- Both error messages appear in the form on Submit, and with the fix the form keeps what was typed.
- An admin key with "Read-only key" unticked gives the Collect earnings control.
- The fixed automation example pastes into the editor, saves and delivers a notification.
- Favourites on the Overview survive a reload, a sign-out and a delete and re-add of the entry. Entity IDs stay the same, so automations keep working.
- At phone width the values are readable above the fold.

## Not verified, and why

- **HACS install:** it needs a GitHub sign-in, which only a person can give. Every walk used the manual install.
- **Real devices:** no real phone, no Home Assistant companion app, and no Android emulator. So no real push notification and no touch ergonomics on real hardware.
- **Server onboarding:** the server's setup token is in its logs and needs a person, so the server stayed at first run. The server side of "Collect earnings" was never checked.
- **A server with earners:** no real earnings, no per-service devices, switches or health sensors.
- **A live connection that breaks:** no walker revoked a key or stopped the server under a working entry, so the repair and re-authenticate flow was never seen. Masking on the re-authenticate form: NOT EXERCISED.
- **Restart from the Settings menu:** NOT EXERCISED; walkers typed the URL.
- **Finding Actions and Automations from Settings:** NOT EXERCISED; the walker typed the URLs.
- **Adding sensors to a dashboard you own:** NOT EXERCISED.
- **Freshness over time:** no walk proved that polling continues past one 5-minute cycle.
- **`c992c75` and `02825c1`:** no walk ran on them.
- **Other Home Assistant versions and languages:** only 2026.12 in English.

## What an agent cannot judge here

- Whether people understand "Unknown" without reading the docs.
- Whether clipped tile names bother people in daily use.
- How the screens feel on a real phone in the hand.
- Whether a person finds Settings menus as fast as a walker that typed deep URLs. The typed URLs make findability look better than it is.
- Trust: whether a person is comfortable pasting a key or deleting a working entry to change it.
- The times: they include agent think time and parallel tool calls, not human reading speed.

## Prompt for a person's walk

Use a spare Home Assistant (2026.12 or newer) that you can sign in to GitHub from, and a CashPilotClub server whose owner account exists and that runs at least one earner. Use test keys only. Write down what you expected, what you saw, and how long each step took.

1. Install the integration through HACS, following the README only. Note anything the docs do not say.
2. Connect with the read-only key. Then add the figures to your first page as the docs say. Can you tell each tile apart?
3. Read the earnings and the health of each earner. Is anything shown as "Unknown"? Do you know why without the docs?
4. Leave it running for 15 minutes. Can you tell whether the data is fresh?
5. Change the entry to the admin key. Press "Collect earnings" and check on the server that something happened.
6. Revoke the key on the server, then stop the server. What does Home Assistant show? Can you fix the entry without deleting it?
7. On a real phone with the companion app: open the figures, then set up the "daily earnings" example and check the notification arrives.
8. If Home Assistant runs in a language other than English, note every English string you see.

Send the notes and any screenshots to the owner privately. Do not include keys or addresses.
