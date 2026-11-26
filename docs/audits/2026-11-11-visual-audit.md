# TrainBudgetExplorer: visual and UX audit

**Date:** 11 November 2026
**Reviewer:** Critiquito
**Source:** live site https://lydenyardley.github.io/TrainBudgetExplorer/ (repo main at `c6df20a`, 11 Nov 2026), real fares "from 10 November 2026". Fresh screenshots taken on 11 Nov 2026 with Playwright Chromium on the box: desktop 1440 x 900 at 1x and mobile 390 x 844 at 2x (touch, iPhone user agent). Grantham is the sample station, with Leeds as a busy second. Full-page shots are marked "full"; the rest are the first screen.
**Lens:** what a traveller trips over, ranked by what it costs them. Visible UI and behaviour only. Contrast was measured on every visible text run of the chooser, a station page and the privacy page (WCAG AA); no failures were found in either theme. Tap targets were measured on mobile against the WCAG 2.2 minimum of 24 x 24 px.

## Screens and viewports

The captures these rows name were taken and then removed on 26 November 2026 rather than committed, so a file name below is what was taken, not a file to open; every task's own text stands on the finding. Station pages are `/from/grantham/` unless stated.

| # | Screen / state | Desktop 1440 | Mobile 390 |
|---|---|---|---|
| 01 | Chooser `/` (full) | `01-chooser-desktop.png` | `01-chooser-mobile.png` |
| 02 | Chooser, typing "lin" | `02-chooser-typing-desktop.png` | `02-chooser-typing-mobile.png` |
| 03 | Chooser, no match "zzzz" | `03-chooser-no-match-desktop.png` | `03-chooser-no-match-mobile.png` |
| 04 | Chooser `?budget=42` | `04-chooser-budget-link-desktop.png` | `04-chooser-budget-link-mobile.png` |
| 05 | Chooser, JavaScript off | `05-chooser-no-js-desktop.png` | `05-chooser-no-js-mobile.png` |
| 06 | Station page, default (full) | `06-station-desktop.png` | `06-station-mobile.png` |
| 07 | Station page, first screen | `07-station-viewport-desktop.png` | `07-station-viewport-mobile.png` |
| 08 | Light theme | `08-station-light-desktop.png` | `08-station-light-mobile.png` |
| 09 | "Filter this list" open | | `09-station-filters-open-mobile.png` |
| 10 | "More types" open | `10-station-more-types-desktop.png` | `10-station-more-types-mobile.png` |
| 11 | `?types=heritage` | `11-station-types-heritage-desktop.png` | `11-station-types-heritage-mobile.png` |
| 12 | `?card=YNG` (16-25 Railcard) | `12-station-railcard-16-25-desktop.png` | `12-station-railcard-16-25-mobile.png` |
| 13 | `?party=2` | `13-station-two-adults-desktop.png` | `13-station-two-adults-mobile.png` |
| 14 | `?mode=single` | `14-station-singles-desktop.png` | `14-station-singles-mobile.png` |
| 15 | `?mode=anytime` | `15-station-anytime-desktop.png` | `15-station-anytime-mobile.png` |
| 16 | `?budget=122` (full) | `16-station-high-budget-desktop.png` | `16-station-high-budget-mobile.png` |
| 17 | `?budget=122&page=2` | `17-station-page-2-desktop.png` | `17-station-page-2-mobile.png` |
| 18 | `?budget=1`, empty (full) | `18-station-empty-desktop.png` | `18-station-empty-mobile.png` |
| 19 | First row expanded (Ancaster) | `19-station-row-expanded-desktop.png` | `19-station-row-expanded-mobile.png` |
| 20 | `?short=ANC&short=BTF`, two held (full) | `20-station-shortlist-desktop.png` | `20-station-shortlist-mobile.png` |
| 21 | Shortlist, Share open | `21-station-shortlist-share-desktop.png` | `21-station-shortlist-share-mobile.png` |
| 22 | Origin picker open | `22-station-origin-picker-desktop.png` | `22-station-origin-picker-mobile.png` |
| 23 | Origin picker, typing "york" | `23-station-picker-typing-desktop.png` | `23-station-picker-typing-mobile.png` |
| 24 | All disclosures open (full) | `24-station-disclosures-open-desktop.png` | `24-station-disclosures-open-mobile.png` |
| 25 | "Times for" set to Tue 17 Nov | `25-station-other-day-desktop.png` | `25-station-other-day-mobile.png` |
| 26 | Station page, JavaScript off | `26-station-no-js-desktop.png` | `26-station-no-js-mobile.png` |
| 27 | Keyboard focus after five Tabs | `27-station-keyboard-focus-desktop.png` | |
| 28 | `/from/leeds/` | `28-station-leeds-desktop.png` | `28-station-leeds-mobile.png` |
| 29 | Sorted by Time | `29-station-sort-time-desktop.png` | |
| 30 | Privacy (full) | `30-privacy-desktop.png` | `30-privacy-mobile.png` |
| 31 | Unknown station `/from/not-a-station/` (404) | `31-404-desktop.png` | `31-404-mobile.png` |

## Screens not captured, and why

- **The seller's page behind "Tickets":** outside the site.
- **A successful "Copy":** headless Chromium blocks the clipboard, so earlier task 19 is not rechecked.
- **A two-ticket row:** none came up in the Grantham or Leeds lists at these budgets, so earlier task 7 is not rechecked.
- **Loading state:** none exists; the data is inline in the page.
- **No dev-only routes are published.**
- **Capture artefacts, not filed:** in full-page shots the sticky budget bar and the shortlist dock are drawn mid-page where the capture paused. Full-page shots were taken with `content-visibility` forced on so that every row paints.

## Severity key

- **P1:** blocks the main task (finding a trip within budget and getting a ticket) or undermines trust in the prices and times.
- **P2:** worth fixing; costs the traveller time or confidence.
- **P3:** polish.

## Top 3

1. "Times for" opens on Tue 10 November, the day before today, so every expanded row offers "Next trains on 10 November 2026", which have all gone.
2. With the default "Cheapest available", 66 of the 69 Grantham fares are singles, but no row says single or return, so a traveller planning a day out reads £6.00 as the whole trip.
3. With JavaScript off or failed, the station page shows table headers and no rows, with no message, under controls that still look live.

## Tasks

### 1. Open the timetable on today, not yesterday
- **Severity:** P1
- **Screens:** 07, 19, 25 (desktop and mobile)
- **Problem:** On 11 Nov the "Times for" control is set to "Tue, 10 November 2026" although "Wed, 11 November 2026" is the next option in the list. Expanding a row says "Next trains on 10 November 2026" and lists times that have already passed. Nothing on screen says the day is in the past.
- **Fix:** Default to today (or the first future day the feed covers), and if the feed's first day has passed, label it "Yesterday" and move the selection on.
- **Expected benefit:** The times a traveller sees are ones they can actually catch, which is the reason to expand a row at all.

### 2. Say on each row whether the price is a single or a return
- **Severity:** P1 (still open from 21 Oct task 4)
- **Screens:** 06, 07, 28 (desktop and mobile)
- **Problem:** The summary says "66 singles, 2 returns, 1 Anytime Day Return", but the rows only say "Regular fare" or "Restricted fare". The only place the ticket type appears is "Standard outbound single" inside the expanded row (19). Under "Cheapest available", a day trip to Ancaster at "£6.00" really costs about £12.
- **Fix:** Put "single" or "return" next to every price ("£6.00 single"), or as the first word of the Fare type cell.
- **Expected benefit:** Travellers know what they would pay for the trip they have in mind and stop over-reading the list.

### 3. Show the list, or say why not, when JavaScript is off
- **Severity:** P1 (still open from 21 Oct task 3)
- **Screens:** 05, 26 (desktop and mobile)
- **Problem:** With scripts off, the station page shows the column headers with no rows and no message, while the slider, ticket-type buttons and destination chips still look usable. The railcard select is an empty box, and the slider help says "Stops at £122.00" where the live page says £74.00.
- **Fix:** Write the default rows into the HTML at build time, or at minimum show a visible line ("This list needs JavaScript. Turn it on to see fares.") and hide the controls that cannot work.
- **Expected benefit:** Anyone on a locked-down work machine, a slow phone or a failed script load still gets fares or a clear reason.

### 4. Say what the "Tickets" button does
- **Severity:** P1 (still open from 21 Oct task 2)
- **Screens:** 07, 24 (desktop and mobile)
- **Problem:** "Tickets" beside "£6.00" reads as "buy this fare", but the collapsed "About the ticket link" explains that it opens the seller's own search with nothing filled in.
- **Fix:** Relabel it "Search at seller" with a new-tab icon, and show one always-visible line above the table ("Ticket links open the seller's search. Enter Grantham to Ancaster yourself.").
- **Expected benefit:** No surprise at the seller's page and no lost trust when the price is not pre-loaded.

### 5. Show useful trains first in the expanded row
- **Severity:** P2
- **Screens:** 19 desktop and mobile
- **Problem:** Ancaster is "18m, Direct", but the expanded list starts with 05:41 arriving 08:43 (3h 02m, 1 change) and includes 08:01 arriving 13:45 (5h 44m). The one 18-minute direct train is buried among options nobody would take.
- **Fix:** Hide departures more than about twice the fastest journey time, or sort by journey time with a "Show all departures" link, and highlight the direct trains.
- **Expected benefit:** The traveller sees the trains worth catching in a glance.

### 6. Fix the two-adult wording
- **Severity:** P2 (still open from 21 Oct task 20)
- **Screens:** 13 desktop and mobile
- **Problem:** The summary reads "9 destinations for up to £20.00 for the two of us, two of the fare each row names", and the filter summary says "Travellers: Two adults, 0 railcard". The heading still says "Train fares up to £20" with no "for two".
- **Fix:** Head it "Train fares up to £20 for two", show "£12.00 for two" in each row, and write "no railcard" instead of "0 railcard" (the same bug shows on 11 mobile: "One adult, 0 railcard").
- **Expected benefit:** Couples know whether the budget is per person or in total.

### 7. Label the phone rows and enlarge their targets
- **Severity:** P2 (still open from 21 Oct task 14)
- **Screens:** 06, 07, 28 mobile
- **Problem:** On a phone the column headers go, so "18m" sits alone at the left under the checkbox and "Direct Regular fare" runs together. The shortlist checkbox is 18 x 18 px and the sort buttons are 18 px tall, under the 24 px minimum.
- **Fix:** Put "18 min, direct" on one line under the station name with the fare type as a tag, give the checkbox a 44 px tap area with a visible "Shortlist" label, and make the sort controls at least 44 px tall.
- **Expected benefit:** Rows read at a glance and fewer mis-taps.

### 8. Explain "Restricted fare" where it appears
- **Severity:** P2
- **Screens:** 07, 10, 28 (desktop and mobile)
- **Problem:** Many rows (every one of the first Leeds rows) show "Restricted fare" in orange. The meaning is only in a hover title or inside the expanded row, and on a phone there is no hover.
- **Fix:** Add the restriction in words ("Off-peak only", "Not valid at weekends") under the tag, or a short key above the table.
- **Expected benefit:** Travellers know whether the fare suits their day before they expand the row or reach the seller.

### 9. Make the empty-budget suggestions plain
- **Severity:** P2 (still open from 21 Oct task 8)
- **Screens:** 18 desktop and mobile
- **Problem:** At £1 the page offers five buttons, including "Price it for two adults" (which can only cost more) and "Show Anytime Day Returns, from £6.50 (258 in the feed)".
- **Fix:** Offer one primary fix ("Raise the budget to £6 to see Ancaster") and at most one secondary option, drop the two-adults suggestion, and say "258 places" instead of "258 in the feed".
- **Expected benefit:** A traveller at a dead end recovers in one tap.

### 10. Replace GitHub's 404 with the site's own page
- **Severity:** P2
- **Screens:** 31 desktop and mobile
- **Problem:** A mistyped or retired station address shows GitHub's grey "404 File not found" page with advice for site owners and no way back.
- **Fix:** Add a 404 in the site's style that says the station was not found, offers the station search, and links to the chooser.
- **Expected benefit:** Visitors from old or shared links reach a fare page instead of leaving.

### 11. Fix the raw HTML on the privacy page
- **Severity:** P2 (still open from 21 Oct task 9)
- **Screens:** 30 desktop and mobile
- **Problem:** The Contact paragraph still prints `<a href="https://github.com/lydenyardley/TrainBudgetExplorer/issues">...</a>` as text, and calls the project "the deployment operator's public repository".
- **Fix:** Render a real link ("Report a problem on GitHub") and say "this site's".
- **Expected benefit:** The only contact route works and the page reads as finished.

### 12. Take feed and build jargon out of the traveller's view
- **Severity:** P2 (still open from 21 Oct task 10)
- **Screens:** 01, 07, 14, 18, 19, 24
- **Problem:** The page still speaks in pipeline terms: "Prices from the National Rail Data Portal DTD fares feed", "Interchange names: build day only", "ITX placeholder fares are excluded", "Feed record (technical details)", "(258 in the feed)" and "Stops at £88.00 for one adult, in Single".
- **Fix:** Rewrite each in traveller terms ("Fares from National Rail, updated 10 Nov", "Changes shown for the first day only", "Some placeholder fares are left out", "Technical details", "258 places", "The dearest single from here is £88") and keep the codes in the method section.
- **Expected benefit:** Less to decode before a traveller trusts the list.

### 13. Retitle the chooser list and drop the number nobody can use
- **Severity:** P2
- **Screens:** 01 desktop and mobile
- **Problem:** The list of starting stations is headed "Destinations this feed prices · Most first" with columns "STATION · CODE · DESTINATIONS", and almost every row shows "600". It reads as a list of destinations, not a list of places to start from.
- **Fix:** Head it "Popular starting stations" (or "Start from"), drop the separate Code column since the code can follow the name, and either hide the count or say "600 places priced".
- **Expected benefit:** First-time visitors understand they are picking where they start.

### 14. Confirm a change of day
- **Severity:** P2 (still open from 21 Oct task 21)
- **Screens:** 25 desktop and mobile
- **Problem:** Switching "Times for" to Tue 17 Nov changes nothing visible, and the heading never names the day.
- **Fix:** Add the day to the heading ("on Tue 17 Nov") and show a brief "Times updated for Tue 17 Nov" note after a change.
- **Expected benefit:** Travellers can trust that the times match the day they chose.

### 15. Show station names in normal case
- **Severity:** P3 (still open from 21 Oct task 16)
- **Screens:** 01, 06, 23
- **Problem:** Names are in capitals ("RADCLIFFE ON TRT", "NEWARK NGATE"), mixed with title case for a few ("Birmingham New Street", "Bristol Temple Meads") in the same chooser list, and the page title reads "from GRANTHAM".
- **Fix:** Use title case throughout and expand the feed's abbreviations ("Radcliffe-on-Trent", "Newark Northgate").
- **Expected benefit:** Faster scanning and a more finished look.

### 16. Keep table columns in place between states
- **Severity:** P3 (still open from 21 Oct task 23)
- **Screens:** 07 vs 25
- **Problem:** The Price column moves about 35 px between the default view and the same list after a day change, so the table jumps.
- **Fix:** Fix the column widths.
- **Expected benefit:** Filtering changes the rows, not the layout.

### 17. Label the theme toggle
- **Severity:** P3 (partly open from 21 Oct task 22)
- **Screens:** 01, 07, 08
- **Problem:** The theme control is still a small moon or sun glyph in the top right corner with no visible label.
- **Fix:** Add a "Dark" or "Light" text label next to it.
- **Expected benefit:** Visitors find the theme switch without guessing.

### 18. Hide keyboard hints on phones
- **Severity:** P3 (partly open from 21 Oct task 11)
- **Screens:** 06, 07 mobile
- **Problem:** "Press / to set the budget, and n or p to change page." still sits above the list on a phone.
- **Fix:** Show it only on devices with a keyboard.
- **Expected benefit:** The list starts higher on the phone screen.

### 19. Tidy the shortlist dock
- **Severity:** P3 (still open from 21 Oct task 18)
- **Screens:** 20, 21 (desktop and mobile)
- **Problem:** "Share" is still plain text beside boxed "Copy" and "Clear" buttons, and on a phone "Clear" drops to its own line so the dock takes about 180 px of the screen.
- **Fix:** Style all three actions alike and keep them on one row, and let the dock collapse to a single line on phones.
- **Expected benefit:** The dock looks deliberate and leaves room for the list.

### 20. Make the unusable page button look unusable
- **Severity:** P3 (partly open from 21 Oct task 17)
- **Screens:** 16, 24
- **Problem:** On page 1 of 4, "Previous" looks the same as "Next".
- **Fix:** Grey out and disable "Previous" on the first page and "Next" on the last.
- **Expected benefit:** No dead clicks.

### 21. Rank chooser matches by how the name starts
- **Severity:** P3
- **Screens:** 02 desktop and mobile
- **Problem:** Typing "lin" gives Lincoln, then Darlington, Flint and Stirling, ahead of names that start with or contain "Lincs".
- **Fix:** Rank names that start with the typed text first, then word starts, then other matches.
- **Expected benefit:** The intended station is nearer the top.

## Earlier pass (21 Oct 2026)

The October pass used a synthetic feed; this one uses the live site with real fares.

| 21 Oct task | Status on 11 Nov | Where now |
|---|---|---|
| 1. "No service that day" | Fixed: real times show on every row seen | |
| 2. Say what "Tickets" does | Still open | Task 4 |
| 3. Lists without JavaScript | Still open | Task 3 |
| 4. Return or single on each row | Still open | Task 2 |
| 5. Singles changing the budget | Fixed: budget stays at £20 with Single | |
| 6. Active destination type visible | Partly fixed: the phone filter summary now says "Destination: World heritage" | Not refiled |
| 7. Two-ticket row | Not rechecked (no such row came up) | |
| 8. Empty-budget suggestions | Still open | Task 9 |
| 9. Raw HTML on privacy | Still open | Task 11 |
| 10. Build and pipeline jargon | Still open | Task 12 |
| 11. Notes between filter and results | Partly fixed | Task 18 |
| 12. One-row chooser on the single-station release | No longer applies (the live site has every station) | |
| 13. Station picker behaviour | Partly fixed: typed text stays in the heading and the list is labelled | Not refiled |
| 14. Phone rows labels and room | Still open | Task 7 |
| 15. Smallest text sizes | Partly fixed: smallest text is now 12 px, up from about 9 px | Not refiled |
| 16. Normal-case station names | Still open | Task 15 |
| 17. Honest pagination | Partly fixed: "1 of 4 pages", centred | Task 20 |
| 18. Shortlist dock | Still open | Task 19 |
| 19. Say when copying failed | Not rechecked (clipboard blocked) | |
| 20. Two-adult wording | Still open | Task 6 |
| 21. Day control | Still open, and now defaults to a past day | Tasks 1 and 14 |
| 22. Theme toggle and footer links | Partly fixed: footer links now spaced | Task 17 |
| 23. Columns in place | Still open | Task 16 |
| 24. Sticky budget bar | Fixed: reads "Fares up to ... £20" | |

Of the 24 earlier tasks: 3 fixed, 6 partly fixed, 12 still open, 2 not rechecked, 1 no longer applies.

## Severity count

| Severity | Count |
|---|---|
| P1 | 4 |
| P2 | 10 |
| P3 | 7 |
| **Total** | **21** |
