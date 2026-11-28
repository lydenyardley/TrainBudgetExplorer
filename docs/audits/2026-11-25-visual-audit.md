# TrainBudgetExplorer: visual and UX audit

**Date:** 25 November 2026
**Reviewer:** Buffy, single-context review (no design-review sub-agent is available in this session, so the two isolated assessments the critique method asks for ran in one context)
**Source:** the live site, https://lydenyardley.github.io/TrainBudgetExplorer/, at `2277922` (a hook-only change since the published build, so the markup matches `main`). Fares downloaded 25 November 2026. The built demo site in `_demo_site` was used for the deterministic detector and the no-JavaScript check.
**Lens:** what a traveller trips over, ranked by what it costs them. Every claim below was measured on the rendered page with DOM geometry, computed styles or the detector, at 1440 x 900, 390 x 844 and 320 x 844. Contrast was computed for every visible text run of the station page in both themes, and the page carries no measured failure in either.

## What this review is for

The numbered items are the asks. Per the rule in `AGENTS.md`, a review lives here only while it holds an ask `docs/open-work.md` has not numbered; these are unnumbered, and the ones worth taking should move there with their numbers intact.

## Screens and states reviewed

| # | Screen / state | Viewports |
|---|---|---|
| 1 | Chooser `/`, default | 1440, 390 |
| 2 | Chooser, typing "lin" and no match "zzzz" | 1440 |
| 3 | Station page default, 69 destinations at £20 | 1440, 390, 320 |
| 4 | Station page, first row expanded | 1440, 390 |
| 5 | Station page, two destinations shortlisted | 1440, 390 |
| 6 | Station page, "Filter this list" open | 390 |
| 7 | Station page, empty at £1 | 1440 |
| 8 | Station page, `?party=2` | 1440 |
| 9 | Station picker, open | 390 |
| 10 | Station page sorted by Time, and the day control | 1440 |
| 11 | Privacy `/privacy/` | 390 |
| 12 | Unknown station `/from/not-a-station/` | 390 |
| 13 | Both themes | 1440 |

Not rechecked, and not filed: a two-ticket row (none in the Grantham list at £20), the clipboard copy path, and the single-station release.

## Severity key

- **P1:** blocks the main task (finding a trip within budget and getting a ticket) or undermines trust in the prices and times.
- **P2:** worth fixing; costs the traveller time or confidence.
- **P3:** polish.

## Top 3

1. On a phone the expanded row's timetable collapses into a single narrow column, so departures, arrivals, journey times and changes stack as unlabelled numbers. This is the only place the times exist.
2. With JavaScript off or failed, the station page shows column headers and no rows, under controls that still look live.
3. Rows still do not say single or return, and the party switch doubles every price without saying so on the page.

## Recommendations

### 1. Give the expanded timetable a phone layout
**Severity:** P1
**Where:** station page, expanded row, 390 wide
**Problem:** the panel is 350 px wide, but the departures table inside it renders at its desktop column widths or narrower, so each cell lands on its own line: `05:41`, `08:43`, `3h 02m`, `1 change`, repeated twelve times, with the `DEPARTS`, `ARRIVES`, `JOURNEY`, `CHANGES` headings gone. A traveller on a phone cannot tell which number is the arrival or which train is the 18-minute one. On desktop the same table is only 416 px of a 1075 px panel, so the layout fails in both directions.
**Fix:** below the existing 44 rem breakpoint, render each departure as one row of labelled pairs (`05:41 to 08:43, 3h 02m, 1 change`), and on desktop let the table take the panel's width or shrink the panel to it.

### 2. Show the list, or say why not, when JavaScript is off
**Severity:** P1
**Where:** station page, built HTML
**Problem:** the built station page contains two `<tr>` elements and no `<noscript>`. With scripts blocked the page shows the summary, the sort headers and an empty body, while the slider, ticket-type buttons and destination chips still look usable. This was filed on 21 October and again on 11 November and is unchanged. The 11 November reading also saw the railcard select empty and the slider help reading "Stops at £122.00" where the live page read £74.00; the 25 November pass did not re-read either.
**Fix:** write page 1 of the list into the HTML at build time from the same payload (the rows already exist there), or at minimum a visible line that the list needs JavaScript plus disabled controls and no sort headers.

### 3. Say single or return on the row, and for a party say "for two"
**Severity:** P1
**Where:** station page rows, `?party=2`
**Problem:** 66 of the 69 Grantham fares at £20 are singles, the summary says so, and no row repeats it. Under the default ticket type a reader plans a day out from `£6.00` and pays about double. With `?party=2` every price doubles (`£12.00` for Ancaster) and nothing on the page says the figure is for two: the only cue is a radio inside "Filter this list", which on a phone is behind a disclosure. The heading still reads "Train fares up to £20" with no "for two", and the filter summary still says "0 railcard" when no card is chosen.
**Fix:** put the ticket type on the row (`£6.00 single`, or a tag in the fare-type cell), head the page "up to £20 for two" when a party of two is selected, and say "no railcard" rather than "0 railcard".

### 4. Say what "Tickets" does before it is clicked
**Severity:** P1
**Where:** station page, every row
**Problem:** the button is labelled "Tickets" beside a price, which reads as "buy this fare". Its href is `https://www.nationalrail.co.uk/journey-planner/` with nothing filled in, and only the `title` attribute says so ("National Rail search for ANC"), which a phone never shows. Filed on 21 October and 11 November, still open.
**Fix:** label it "Search at National Rail" with an external-link icon, and keep one visible line above the table explaining that the seller's own search opens with the journey to enter.

### 5. Lay the expanded panel out across the width it already has
**Severity:** P2
**Where:** station page, expanded row, 1440
**Problem:** the panel is 1075 x 423 px. The departures table occupies 416 x 363 of it, and the single fare sentence ("Standard outbound single, with no conditions in the feed.") sits about 600 px to the right, disconnected from the table and from the price it explains.
**Fix:** put the fare description under the row's own summary, or give the right half a second column with the fare condition and the seller note.

### 6. Rank departures by usefulness, not by clock time
**Severity:** P2
**Where:** station page, expanded row
**Problem:** Ancaster is an 18-minute direct journey, and its twelve departures include `05:41` arriving `08:43` (3h 02m, one change) and `08:01` arriving `13:45` (5h 44m, one change). The 18-minute direct train is sixth. Nothing marks the direct trains beyond the word "Direct".
**Fix:** sort by journey time with the direct trains first, hide departures beyond roughly twice the fastest time behind "Show all departures", and mark direct trains.

### 7. Explain "Restricted fare" where it appears
**Severity:** P2
**Where:** station page rows, every viewport
**Problem:** most rows show "Restricted fare" in ochre with the meaning available only in a hover title or inside the expanded row. A phone has no hover. Filed on 11 November, unchanged.
**Fix:** name the restriction in words under the tag ("Off-peak only", "Not valid at weekends"), or add a one-line key above the table.

### 8. Rebuild the phone row around a labelled second line
**Severity:** P2
**Where:** station page rows, 390
**Problem:** the row has three lines with no labels. The time (`18m`) sits alone at the left of the second line, then "Direct Regular fare" runs together, then the Tickets button and the chevron. The sort buttons in the header are 18 px tall and the shortlist checkboxes are 18 x 18 px, under the 24 px WCAG minimum (their spacing keeps them exempt, but they are still awkward on a phone).
**Fix:** put `18 min, direct` on one line under the station name with the fare type as a tag, give the checkbox a full-width label with a 44 px hit area, and make the sort controls 44 px tall (or replace them with a single "Sort" control on phones).

### 9. Make the shortlist dock smaller and its actions equal
**Severity:** P2
**Where:** station page with a shortlist, 1440 and 390
**Problem:** the dock is fixed, 168 px tall on desktop and 194 px on a phone, which is 23% of the 844 px phone viewport. On the phone "Clear" drops to its own line, so the head is 98 px tall. It repeats the same four columns as the page table but indents them differently (station at x 350 in the dock, x 391 in the table), so the two tables do not line up. Filed on 21 October and 11 November, still open.
**Fix:** collapse it to one line (`Shortlist, 2 places` plus Copy, Share, Clear, Expand) on phones, style the three actions alike, and drop the duplicate table unless it is expanded.

### 10. Give the empty state one primary action
**Severity:** P2
**Where:** station page, `?budget=1`
**Problem:** four equal-weight buttons appear: `£6.00 reaches ANCASTER`, `Show Anytime Day Returns, from £6.50 (258 in the feed)`, `Show returns, from £6.50 (527 in the feed)`, `Show singles, from £6.00 (600 in the feed)`. Three of them are feed-wide totals that do not respect the budget or the origin, and "258 in the feed" is pipeline language. Filed on 11 November, unchanged.
**Fix:** one primary ("Raise the budget to £6 to reach Ancaster"), at most one secondary (the nearest higher budget that adds places), and a plain count ("258 places") for the rest if they stay.

### 11. Retitle the chooser list and drop the count nobody can use
**Severity:** P2
**Where:** chooser `/`
**Problem:** the list of places to start from is headed "Destinations this feed prices", with the sub-line "Most first", and the header string `STATION · CODE · DESTINATIONS` sits at the left of a three-column grid whose cells are spread across 1176 px, so it labels no column. Most rows show `600`, the cap, so the number carries no signal. Names are uppercase (`ABERGELE & PENSN`) beside title case (`Birmingham International`) in the same grid. Filed twice before, still open.
**Fix:** head it "Start from", drop the count column or replace it with something that varies, align one header row per column, and use title case with the feed's abbreviations expanded.

### 12. Lead the provenance panel with a sentence a traveller can read
**Severity:** P2
**Where:** station page, "Where these prices come from, and how they were calculated"
**Problem:** the disclosure is 3,299 characters of pipeline prose: "the cheapest displayable standard-class fare", "ITX placeholders", "Current DTD RR route, ticket, location and total-ban rules are checked", "62 priced flows had no station name in the feed". The 11 November pass also caught "Prices from the National Rail Data Portal DTD fares feed", "Interchange names: build day only", "Feed record (technical details)" and "Stops at £88.00 for one adult, in Single". The product's promise is that it publishes its limits, so the detail belongs, but it currently opens with the machinery instead of the answer.
**Fix:** open with three plain sentences (what a price is, what is left out and why, how fresh it is), then keep the existing text under a labelled "Technical detail" sub-block.

### 13. Keep the result visible while filters change it
**Severity:** P2
**Where:** station page, "Filter this list" open on a phone
**Problem:** the open panel is 543 px tall starting at y 233, so the first result row is pushed below the 844 px viewport. Every ticket-type, party, railcard and destination-type change happens with the list out of sight, and the count line is above the panel.
**Fix:** show the result count in the filter header (`Filter this list, 69 places`), or make the panel a sheet that leaves a preview row visible.

### 14. Make the two page inputs look like inputs
**Severity:** P2
**Where:** chooser and station heading
**Problem:** the station search is the words "your station" set in an 81 px heading with a dotted underline, and the budget is a 37 px wide spin button inside the same heading. The only cue that either can be edited is the sentence "Type your station's name, or pick one below." A first-time reader sees a headline, not a form.
**Fix:** keep the inline heading idea, but add a visible field treatment (a caret, a search glyph in the heading, and a hover/focus fill), and widen the budget field so it reads as a control.

### 15. Let the results header fit a 320 px screen
**Severity:** P2
**Where:** station page at 320 x 844
**Problem:** the body table reflows to 279 px, but the header row does not. At 320 the header cells run to x 521 with no horizontal scroll, so `FARE TYPE` and `TICKETS` are clipped and their sort buttons cannot be reached. WCAG 2.2 reflow (SC 1.4.10) expects no loss of content at this width.
**Fix:** wrap the header cells, allow the header row to scroll on its own, or replace the header with the phone sort control from item 8 below 44 rem.

### 16. Replace GitHub's 404 with the site's own page
**Severity:** P2
**Where:** `/from/not-a-station/`
**Problem:** a mistyped or retired station address returns GitHub Pages' own "File not found" page, in GitHub's styling, with advice for site owners and no way back. Filed on 11 November, unchanged.
**Fix:** publish a `404.html` in the site's own style that says the station was not found, offers the station search and links to the chooser.

### 17. Fix the privacy contact line
**Severity:** P2
**Where:** `/privacy/`, "Contact"
**Problem:** the paragraph prints the markup as text: `... public repository: <a href="https://github.com/lydenyardley/TrainBudgetExplorer/issues">https://github.com/lydenyardley/TrainBudgetExplorer/issues</a>.` It also calls the project "the deployment operator's public repository". Filed twice before, unchanged.
**Fix:** render the link with the text "Report a problem on GitHub", and say "this site's repository".

### 18. Stop the columns moving when the sort changes
**Severity:** P3
**Where:** station page table
**Problem:** the PRICE header sits at x 726 with the default sort and at x 688 after sorting by Time, a 38 px jump, because the table is `table-layout: auto` and sizes to its content. The list visibly shifts under the pointer. Filed on 11 November, unchanged.
**Fix:** fix the numeric column widths with `table-layout: fixed` and a colgroup.

### 19. Make a disabled page button look disabled
**Severity:** P3
**Where:** station page pagination, page 1
**Problem:** "Previous" is `disabled` but keeps opacity 1 and `cursor: pointer`, so it looks exactly like "Next" and invites a dead click. Filed twice before, partly fixed.
**Fix:** dim and de-emphasise the disabled control, and keep the pointer cursor off it.

### 20. Label the theme control
**Severity:** P3
**Where:** every page, top right
**Problem:** the control is a 44 x 44 px moon or sun glyph with only a screen-reader name. Sighted readers have to guess. Filed twice before, partly fixed.
**Fix:** add a visible "Dark" or "Light" label beside the glyph.

### 21. Give the station page a second heading level
**Severity:** P3
**Where:** station page
**Problem:** the page has exactly one heading (`h1`). "Budget", "Times for", "Ticket type", "The budget covers", "Railcard" and "Destination type" are all styling-only labels, and the provenance disclosure's summary is not a heading either, so a screen-reader user cannot jump between the page's regions.
**Fix:** mark the control groups and the provenance block up as `h2`/`h3`, with the existing text as the heading.

### 22. Give the station picker a visible way out on touch
**Severity:** P3
**Where:** station heading picker, phone
**Problem:** the panel has no close, cancel or dismiss control. Escape closes it (verified with a real key press), and tapping elsewhere probably does, but a phone has no Escape. The panel also nests two scroll containers: `.under-field` scrolls at 490 px and the list inside it scrolls at 506 px.
**Fix:** add a "Close" or "Cancel" button in the panel head, and make only the list scroll.

### 23. Fix the one detector finding on the station page
**Severity:** P3
**Where:** `.origin-slot-wrap` in the heading
**Problem:** the bundled detector reports `cramped-padding` for this element: its children's text sits flush against the bottom border with no inset. The detector is clean on the chooser page.
**Fix:** add bottom padding inside the underlined slot so descenders and the underline are not touching.

### 24. Trim what a station page has to download
**Severity:** P3
**Where:** built station page
**Problem:** one page ships 231,006 bytes of JavaScript, 87,673 bytes of CSS and 44,659 bytes of HTML on disk (measured on the demo build, unminified; GitHub Pages serves them gzipped). The logic is a handful of panels; the payload is already inline in the HTML.
**Fix:** minify the built script and stylesheet, and check whether the chooser's 20,933-byte script and the station's 231,006-byte script share code that could be split, before the next byte-budget review.

## What is working

- The heading is the query. Budget and origin are editable in place, they carry the current values, and the accessible names are real ("Budget in pounds", "The station you are starting from"), so the page's title and its state cannot disagree.
- The empty state names the cheapest place the budget misses and offers the exact fix, which is the right recovery for this product.
- The address carries the whole search, and the shortlist, party, card, day and filters all survive a reload and a shared link.
- Contrast passes WCAG AA on every visible text run of the station page in both themes (measured, zero failures), the sorted column carries `aria-sort`, the chooser announces its result count in a live region, and the keyboard focus ring is a visible 1.6 px accent outline.
- The day control now opens on today (Wed, 25 November 2026) rather than yesterday, which was the top finding on 11 November.
- The keyboard-hint line is now gated behind a fine pointer in CSS, so a touch device should not see it. Not confirmed on a physical phone.

## Status of the 11 November audit

`docs/audits/2026-11-11-visual-audit.md` was folded into this review and deleted on
28 November 2026, so this file is now the whole record of what that pass asked.
Its 21 tasks are the table below; the two of them no numbered item takes are
written out under it; its screens, its exclusions and its 21 October tally follow;
and the detail its tasks carried that the items above do not repeat is filed with
the item it belongs to.

| 11 Nov task | Status today | Where now |
|---|---|---|
| 1. Open the timetable on today | Fixed | Default is Wed 25 Nov |
| 2. Single or return on each row | Open | Item 3 |
| 3. Lists without JavaScript | Open | Item 2 |
| 4. Say what "Tickets" does | Open | Item 4 |
| 5. Useful trains first | Open | Item 6 |
| 6. Two-adult wording | Open | Item 3 |
| 7. Phone rows and tap targets | Open | Item 8 |
| 8. Explain "Restricted fare" | Open | Item 7 |
| 9. Empty-budget suggestions | Open | Item 10 |
| 10. Site's own 404 | Open | Item 16 |
| 11. Raw HTML on privacy | Open | Item 17 |
| 12. Feed and build jargon | Open | Items 12 and 11 |
| 13. Retitle the chooser list | Open | Item 11 |
| 14. Confirm a change of day | Open | "The day the heading never names", below |
| 15. Normal-case station names | Open | Item 11 |
| 16. Columns in place | Open | Item 18 |
| 17. Label the theme toggle | Open | Item 20 |
| 18. Hide keyboard hints on phones | Addressed in CSS, not confirmed on a phone | |
| 19. Tidy the shortlist dock | Open | Item 9 |
| 20. Unusable page button | Open | Item 19 |
| 21. Rank chooser matches | Open | "Ranking the chooser's matches", below: "lin" still returns Lincoln, Darlington, Flint, Stirling before Stamford Lincs |

Four findings are new here: the phone timetable collapse (item 1), the 320 px header clipping (item 15), the picker's missing dismiss control (item 22) and the provenance wall (item 12). None of them was measured in the earlier passes.

### The two 11 November asks no numbered item takes

**The day the heading never names.** Filed on 21 October (task 21) and again on
11 November (task 14), and still open: switching "Times for" to Tue 17 Nov changed
nothing visible, and the heading named no day on 11 November nor on 25 November.
The fix those passes asked for is the day in the heading ("on Tue 17 Nov") or a
line after a change ("Times updated for Tue 17 Nov").

**Ranking the chooser's matches by what the name starts with.** Typing "lin" put
Lincoln, Darlington, Flint and Stirling ahead of names containing "Lincs" on
11 November, and the same four still led Stamford Lincs on 25 November. The fix is
names that start with the typed text first, then word starts, then other matches.

### What the 11 November pass covered that this one did not repeat

Thirty-one states at 1440 x 900 and 390 x 844 (touch, iPhone user agent), on
Grantham with Leeds as a busy second: the chooser default, "lin", "zzzz",
`?budget=42` and JavaScript off; the station page default, first screen, light
theme, "Filter this list" open, "More types" open, `?types=heritage`, `?card=YNG`,
`?party=2`, `?mode=single`, `?mode=anytime`, `?budget=122` and its page 2,
`?budget=1`, a first row expanded, a two-place shortlist and its Share panel, the
origin picker open and typed into, every disclosure open, another day, JavaScript
off, keyboard focus after five Tabs, Leeds, sorted by Time, privacy, and the
unknown-station address. Those captures were taken and removed on 26 November 2026
rather than committed. The states this review's own table does not list were not
re-measured on 25 November, and nothing the earlier pass measured is dropped here.

Both passes left out the same things on purpose: the seller's page behind
"Tickets" is outside the site, headless Chromium blocks the clipboard so a
successful Copy was never checked, no two-ticket row came up in the Grantham or
Leeds lists, and there is no loading state to see because the data is inline.

Contrast was measured on the chooser, the station page and the privacy page in
both themes on 11 November with no failure; the 25 November pass re-measured the
station page only, in both themes, with the same result.

### The 21 October tally, and the 11 November items it left unrefiled

Of the 24 tasks in the 21 October pass: 3 fixed, 6 partly fixed, 12 still open,
2 not rechecked and 1 no longer applies. The 12 open ones became the 11 November
tasks that the table above follows. The partly-fixed ones the 11 November pass did
not refile are these:

| 21 Oct task | 11 November reading |
|---|---|
| 6. The active destination type is visible | Partly fixed: the phone filter summary names "Destination: World heritage" |
| 11. Notes between the filter and the results | Partly fixed: the keyboard-hint line is hidden on a coarse pointer (see "What is working") |
| 13. Station picker behaviour | Partly fixed: typed text stays in the heading and the list is labelled; item 22 takes the missing dismiss control |
| 15. Smallest text sizes | Partly fixed: the smallest text is 12 px, up from about 9 px |
| 17. Honest pagination | Partly fixed: "1 of 4 pages", centred; item 19 takes the disabled control |
| 22. Theme toggle and footer links | Partly fixed: the footer links are spaced; item 20 takes the label |

The two not rechecked were the two-ticket row and the clipboard copy above; the
one that no longer applies is the single-station chooser, because the live site
prices every station.

## Severity count

| Severity | Count |
|---|---|
| P1 | 4 |
| P2 | 13 |
| P3 | 7 |
| **Total** | **24** |

## Run notes

- Method: the `critique` and `audit` references were followed in one context because no design-review sub-agent is exposed. The degraded path is declared above.
- Detector: `impeccable detect --json` returned an empty array for `_demo_site/index.html` and one `cramped-padding` warning for `_demo_site/from/grantham/index.html`.
- Browser evidence came from the shared Chromium tab at the three widths. No screenshots are archived with this review; every finding carries the measured number or the rendered text it rests on.
- Contrast was computed per text run against the nearest opaque ancestor background, after walking the DOM, in both themes, on the station page.
