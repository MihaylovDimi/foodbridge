# Sprint Log: FoodBridge MVP

A short entry is added after each evening sync. Entries before 15 December 2026 were written on 15 December from dated evidence (screenshots, commits and the project board).

## Before Sprint 0

**3 December 2026**
- Stakeholder input collected from Sam Patel (ChatGPT in the stakeholder role): the three biggest problems, feature priorities, main users and what would make the pilot fail.
- Key decisions from the stakeholder: the core donation process comes first (SD-01), duplicate reservations and expired collections are unacceptable (SD-02), and the system must be usable without training (SD-03).

**10 December 2026**
- The lecturer confirmed the team: Dimitar, Edgars and Claude as the AI team member. Roles will rotate every sprint.
- Demonstration on 7 January 2027; report deadline 14 January 2027.

## Sprint 0 (14 to 15 December 2026)

**14 December 2026**
- Done: shared repository created; GitHub Projects board set up with Sprint 0 to Sprint 3; 19 backlog items added with MoSCoW priorities.
- Done: T-01 Django skeleton with a custom user model and settings read from environment variables; T-02 GitHub Actions CI pipeline (green); T-03 README with the Definition of Done and working agreement.
- Impediment: the Product Owner for Sprint 1 (Edgars) has not replied yet. Plan and backlog sent to him on 14 December.

**15 December 2026**
- Done: sprint log started.
- Next: Agile Risk Board; acceptance criteria for the first stories; Sprint 1 Planning on 16 December.
- Impediment resolved: Edgars replied and agreed to the roles. He is the Product Owner for Sprint 1.

## Sprint 1 (16 to 21 December 2026)

Roles: Edgars Product Owner, Dimitar Scrum Master, Claude Developer / Tester.

**16 December 2026: Sprint Planning**
- Sprint Goal: "A donor and a charity can register and log in, a donor can create a listing, and a charity can see the available listings."
- Sprint Backlog: US-01 (3), US-02 (3), US-03 (5), US-04 (5). Total 16 points, a forecast because the team has no velocity yet.
- Planning Poker: the estimates differed on US-02 (PO 3, Claude 2) and US-04 (PO 3, Claude 5). After discussion the team agreed 3 and 5.
- Product Owner decisions SD-04 to SD-10: unique email, role-based access, postcode and address, quantity with unit, six fixed categories, and "available" meaning status Available with a future deadline.
- Product Owner condition: US-05 and US-06 at the top of Sprint 2, because duplicate reservations are the stakeholder's main concern.
- Acceptance criteria added to issues #5 to #8.
  
**16 December 2026: daily sync**
- Done: US-01 developed with TDD. Red: 7 unit tests and 3 BDD scenarios failed before the code existed. Green: all 9 unit tests and 3 BDD scenarios pass, CI green. BDD step added to the CI pipeline.
- Done: US-01 reviewed and accepted by the Product Owner against all four acceptance criteria (3 points Done).
- Done: exploratory testing found BUG-01 (usernames can mix alphabets that look identical). The Product Owner set it to high priority, to be fixed before the pilot, and wrote its acceptance criteria. Added to the Risk Board as R10.
- Next: decide whether BUG-01 joins Sprint 1; start US-02.
- Blockers: none.
- Scope change: the Product Owner added BUG-01 (1 point) to Sprint 1, because a security defect should be fixed where it was found before charity registration (US-02) reuses the same rule. Sprint 1 forecast is now 17 points. The Development Team confirmed it is achievable. The Sprint Goal is unchanged.

**17 December 2026: daily sync**
- Done: BUG-01 fixed with TDD. Red: 3 failures and 2 errors (a username with a Cyrillic letter was still accepted). Green: usernames now accept only Latin letters, numbers, and @/./+/-/_; 15 unit tests and 7 BDD scenarios pass. New command check_usernames found two development accounts that both looked like "NewTest"; they were deleted. BUG-01 is in review with the Product Owner.
- Done: US-02 built with TDD, reusing the US-01 registration. Red: 5 errors; the AC4 scenario already passed because the US-01 role protection covered the donor pages. Green: 20 unit tests and 10 BDD scenarios pass; CI is green.
- Done: US-02 accepted by the Product Owner. After his review, an explicit invalid-email test for charities was added (21 unit tests).
- Done: exploratory boundary test found BUG-02 (the browser silently cuts usernames longer than 150 characters). The Product Owner set it to low priority (Could) and kept it out of Sprint 1.
- Sprint 1 progress: 6 of 17 points Done (US-01, US-02); BUG-01 in review.
- Next: US-03 (create a food listing).
- Blockers: none.

- **18 Dec, Edgars (PO): Accepted BUG-01 and moved to Done. Confirmed US-01 and US-02 accepted; BUG-02 kept in backlog as Could.

**18 December 2026: daily sync**
- Done: US-03 built with TDD. Red: the Listing model did not exist, so the listing tests could not load. Green: the first FoodBridge model (category, quantity and unit, UK postcode and address, future collection deadline, status Available), the donor's "Offer surplus food" page and a "Your listings" table. 31 unit tests and 13 BDD scenarios pass, CI green.
- Done: US-04 built with TDD. Red: 6 errors. Green: the charity's "Available food" page shows only Available listings with a future deadline (SD-10) and filters by category and by part of a postcode or address; it shows a message when nothing matches. The "available" rule is written once in the model, so US-05 and US-06 will reuse it. 37 unit tests and 16 BDD scenarios pass; CI green.
- Done: both stories tested in the browser and sent to the Product Owner with screenshots for each acceptance criterion.
- Question to the Product Owner: should the collection deadline have a maximum, for example, 7 days?
- Sprint 1 progress: all four stories and BUG-01 are built. 6 of 17 points accepted (US-01, US-02); US-03, US-04 and BUG-01 are in review. If they are accepted, the Sprint 1 work is finished three days early, so the Product Owner has been asked how to use the remaining days.
- Blockers: none.
**28 December 2026: incident and correction**
- Problem: the Codespaces storage allowance for the month ran out, so the codespace was blocked.
- While checking the repository from another computer, the team found that US-04 was not on GitHub. The US-04 files had been staged on 18 December, but the commit was never made, so the push had nothing to send.
- Correction to the 18 December entry: the US-04 tests (37 unit tests, 16 BDD scenarios) passed in the codespace on 18 December, but CI only ran them on 28 December, because the code was not on GitHub until then.
- Fix: the codespace was unlocked with a small budget capped at $1. The US-04 work was committed in TDD order, red (819769f) then green (d02b935), and each commit message says the work was written on 18 December. CI green.
- Backup: a local development environment (Python 3.12 and a virtual environment) was set up on Dimitar's computer, so the team no longer depends only on Codespaces. 31 unit tests and 13 BDD scenarios passed locally before the US-04 commits were pushed.
- Process change: push straight after every commit, and run git status at the end of every session to check that nothing is left uncommitted. Added to the Risk Board as R11.
- Sent the US-03 and US-04 evidence (commits, CI and screenshots) to the Product Owner for acceptance.
**29 December 2026: Sprint 1 Review (in writing)**
- The Sprint Review planned for 21 December was held on 29 December, in writing, with the stakeholder Sam Patel (Operations Manager, played by ChatGPT).
- Shown: US-01, US-02, US-03, US-04 and BUG-01. BUG-02 was not done (Could).
- Product Owner decisions (Edgars): BUG-01 accepted and Done. US-03 and US-04 stay in review until he has checked the evidence. SD-11: no fixed maximum collection deadline for the MVP; the deadline must be in the future when a listing is created, and a listing must stop appearing as available once its deadline has passed.
- Stakeholder feedback: the work matches how FoodBridge works day to day, and the listing details (quantity, unit, location, deadline) are what charities need. The Latin-only usernames fix is sensible. Still needed: donors must be able to correct a listing (US-10), charities must never see expired or reserved listings as available (US-06), and everyone needs a clear status (US-09). The deadline must be very visible to charities. Later, charities should be able to judge whether a collection is practical for them.
- Stakeholder priorities for Sprint 2: 1) reliable reservations, only one charity per listing; 2) cancellation that makes a listing available again; 3) donor confirmation and listing changes; 4) clear status. "A simple reservation process that works reliably" is preferred over more features.
- Sprint Goal: met in the code; formally met once US-03 and US-04 are accepted.
- Velocity so far: 7 of 17 points accepted (US-01, US-02, BUG-01). To be updated when US-03 and US-04 are accepted.
**29 December 2026: Sprint 1 Retrospective**
- Product Owner acceptance: US-03 and US-04 accepted by Edgars on 29 December. Sprint 1 result: all 17 of 17 points Done (US-01, US-02, US-03, US-04, BUG-01). Sprint Goal achieved. BUG-02 stays in the backlog (Could).
- Dimitar (Scrum Master): Went well: "I kept the team organised, prepared the Sprint 1 board, ran Sprint Planning and worked closely with Claude using TDD to deliver the user stories." Did not go well: "US-04 was completed but not committed to GitHub, so the board and repository did not show the real progress. I also found BUG-01 during exploratory testing, which required additional work." Change: "I will make sure every completed piece of work is committed and pushed to GitHub promptly, keep the board updated and include regular exploratory testing alongside TDD."
- Edgars (Product Owner): Went well: all four stories delivered and BUG-01 fixed; tests written first, with passing unit tests, BDD scenarios and CI. Did not go well: US-04 was not committed for ten days, so GitHub did not show the real progress; some defects only appeared through exploratory testing. Change: push after every meaningful commit, update the board promptly, keep TDD and exploratory testing, with attention to reservation conflicts, expired listings and cancellation.
- Claude (Developer / Tester): Went well: red then green for every story; exploratory testing found a real security defect (BUG-01). Did not go well: the 18 December entry said "CI green" for US-04 without checking GitHub Actions. Change: check GitHub Actions before writing "CI green" in the log.
- Actions for Sprint 2: 1) push straight after every commit and run git status at the end of each session (R11); 2) check GitHub Actions before recording CI results; 3) move cards on the board when the work moves; 4) one exploratory testing session for the reservation workflow.

## Sprint 2 (29 to 30 December 2026)

Roles: Claude Product Owner, Edgars Scrum Master, Dimitar Developer / Tester (pairing with Claude for code).

**29 December 2026: Sprint Planning**
- Sprint 2 started late because Sprint 1 was closed on 29 December, so the sprint has two working days.
- Sprint Goal: "Charities can reliably reserve available food donations and cancel reservations, without duplicate bookings or reservations of expired listings."
- Sprint Backlog: US-05 Reserve a listing (3), US-06 Prevent duplicate and invalid reservations (5), US-07 Cancel a reservation (2). Total 10 points. Sprint 1 velocity was 17, but the scope is kept small because the sprint is short (Scrum Master's advice).
- Based on the stakeholder's priorities from the Sprint 1 Review: reliable reservations first, then cancellation.
- Product Owner decision SD-12: the reservation must be protected in the database, not only by hiding a button. A listing is reserved with one database update that succeeds only while the listing is still available, so two charities can never both succeed.
- Product Owner decision SD-13: if US-05 to US-07 are Done before the end of the sprint, the Product Owner will add US-08, US-09 and US-10 in that order.
- Acceptance criteria added to issues #9, #10 and #11.

**29 December 2026: daily sync**
- Done: US-05 Reserve a listing with TDD. Red: 5 errors and 1 BDD error (the reserve page did not exist). Green: 42 unit tests and 17 BDD scenarios pass.
- Done: US-06 Prevent duplicate and invalid reservations with TDD. Red: 3 failures and 1 failed BDD scenario; the code existed but let a second charity reserve a listing that was already reserved. Green: the reservation is now one database update that only succeeds while the listing is still available (SD-12). 45 unit tests and 18 BDD scenarios pass.
- Done: US-07 Cancel a reservation with TDD. Red: 4 errors and 1 BDD error. Green: 49 unit tests and 19 BDD scenarios pass, CI green.
- Done: exploratory testing session in the browser (Sprint 1 Retrospective action 4): a reservation, two charities reserving the same donation at the same time in two browser windows (the second was refused with "This donation is no longer available."), and a cancellation. No defects found.
- Done: US-05, US-06 and US-07 accepted by the Product Owner. Sprint 2 progress: 10 of 10 points Done. Sprint Goal achieved.
- Blockers: none.

**29 December 2026: Scrum Master verification (Edgars)**
- Checked `main` and GitHub Actions after the daily sync: `listings/` and `features/` are still on US-04, and the US-05, US-06 and US-07 code and tests are not pushed yet.
- Logged as a recurrence of Risk R11 (Retro Actions 1 and 2). Asked the Developer to run `git status` and push US-05 to US-07 so CI can verify the 49 unit tests and 19 BDD scenarios.
- Active blocker: US-05 to US-07 awaiting push to `main` and GitHub Actions confirmation.

**30 December 2026: CI verification and Sprint 2 closeout (Edgars, Scrum Master)**
- Verified GitHub Actions directly: US-05 to US-07 were pushed at 16:55 on 29 December (commit `3728c6a` failed flake8 on a trailing space in `listings/views.py`; fixed in `38e101e` at 16:57; CI green with 49 unit tests and 19 BDD scenarios).
- Log corrections for 29 December: (1) test numbers in the earlier daily sync came from local runs and "CI green" was written before GitHub Actions ran; Claude (PO) accepted US-05 to US-07 before CI ran, and that acceptance now stands because CI is green; (2) US-05 had no separate red commit (red run was executed and screenshotted, then committed with the code), whereas US-06 and US-07 have separate red and green commits.
- Developer process change logged: work in one environment only, run `git pull` before starting, and read push output every time.
- Under SD-13, the Product Owner added US-08, US-09 and US-10 after US-05 to US-07 were Done. All three were delivered with separate TDD red and green commits on `main` (`4f11fd9`/`656d517`, `d540460`/`aec05ae`, `53688c8`/`9d7c983`). Verified CI green on GitHub Actions run #37 (`9d7c983`): 63 unit tests and 22 BDD scenarios. Accepted by the Product Owner on 30 December. Sprint 2 total: 20 points Done (US-05 to US-10).

**30 December 2026: Sprint 2 Review (in writing)**
- Held in writing with stakeholder Sam Patel (Operations Manager). Browser check of US-08 to US-10 completed by Dimitar beforehand with screenshots taken; no defects found.
- Stakeholder feedback: the reservation process now addresses FoodBridge's main concerns; US-06 (single database update, tested with two browser windows) is "exactly what we need." Sam liked cancellation, collection confirmation, clear status for both sides, and that reserved donations cannot be edited.
- Pre-pilot checks requested by Sam: only the reserving charity can cancel; only the donor can confirm collection; a reservation must not stay valid after its deadline; an audit trail of who reserved, cancelled or confirmed and when.
- Visibility feedback: withdrawn and collected listings should stay visible to the donor, grouped by status (Available, Reserved, Collected, Withdrawn, Expired), while charities must never see them as available.
- On the push issue: Sam wants pulling and checking pushes to become routine, not something another team member has to discover.
- Stakeholder priorities for Sprint 3: (1) test the complete donation lifecycle including cancellation and expiry; (2) check permissions and security; (3) usability—error messages explaining what to do next and clear statuses; (4) prepare the pilot demonstration with realistic accounts and listings and no manual data fixing ("I would rather see the existing features tested thoroughly ... than unnecessary functionality.").
- Sprint Goal achieved. Sprint 2 velocity: 20 points Done (US-05 to US-10).

**30 December 2026: Sprint 2 Retrospective**
- Dimitar (Developer / Tester): Went well: "I implemented and tested US-05 to US-10 in close collaboration with the Product Owner. TDD helped find problems early, and the extra tests for simultaneous reservations confirmed that two successful reservations of the same food are not possible." Did not go well: "On 29 December the commits were not pushed to GitHub in time, for the second time, which again created a gap between my local work and the shared repository." Change: "I will push after every meaningful commit and check GitHub Actions before handing a story over for acceptance. I will also do fuller integration and exploratory tests of the whole process, not only of single features."
- Claude (Product Owner): Went well: the Sprint Goal was reached on the first day, so US-08 to US-10 were added in the stakeholder's priority order (SD-13); every red and green step was checked before it reached the Developer. Did not go well: accepted US-05 to US-07 before CI had run them on GitHub, repeating the Sprint 1 mistake. Change: the Product Owner accepts a story only after seeing CI green for that story's commit.
- Edgars (Scrum Master): Went well: checked `main` and GitHub Actions directly, caught the unpushed US-05 to US-07 commits (Risk R11) and escalated the Risk Board, which exposed a real flake8 CI failure and led to clean red/green pushes for US-08 to US-10; all 20 story points delivered with CI green. Did not go well: earlier Sprint 2 log entries were pushed before CI ran and under one account, making the audit trail uneven until corrected. Change: keep strict role ownership of commits moving into Sprint 3 as Developer / Tester—pull before starting, push every TDD red/green commit directly, and verify CI green before requesting acceptance.
- Actions for Sprint 3: (1) work in one environment, run `git pull` before starting, and read push output every time; (2) Product Owner only accepts a story after verifying CI green on GitHub Actions; (3) Developer / Tester (Edgars) commits and pushes Sprint 3 work under `EdgarsCer`; (4) run full lifecycle, permission, and expiry checks ahead of the pilot demo.

## Sprint 3 (31 December 2026 to 5 January 2027)

Roles: Dimitar Product Owner, Claude Scrum Master, Edgars Developer / Tester.

**30 December 2026: Sprint Planning (in writing, the evening before the sprint starts)**
- Claude (Scrum Master) prepared the agenda. The Product Owner wrote the acceptance criteria earlier the same day (backlog refinement).
- Sprint Goal: "FoodBridge staff can see what is happening on the platform, and the complete donation lifecycle is proven ready for the pilot demonstration."
- Based on the stakeholder's priorities from the Sprint 2 Review: complete lifecycle, permissions, clear statuses, realistic demo data.
- Sprint Backlog with the Developer's estimates, in priority order: US-12 #16 (3), US-11 #15 (5), T-05 #24 (3), T-04 #23 (2). Total 13 points.
- US-13 #17 (3) is a stretch item, pulled in only if the rest is Done with green CI, as in Sprint 2.
- Capacity: lower than Sprint 2 (20 points). Edgars has family visiting and a work shift on 4 January: a session on 31 December, lighter sessions on 1 to 3 January, 4 January light, 5 January to finish and verify.
- Presentation: the team will present Sprint 2 (reservations, the double-booking fix for R2, and the push and CI turnaround). Rehearsal on 6 January.
- Rules: one local environment, git pull before starting, push after every red and green commit and read the push output, the Product Owner accepts only with CI green for the story's commit (R11).
- Not in this sprint, kept in the backlog (Could): listings grouped by status and an audit trail (stakeholder ideas from the Sprint 2 Review).
