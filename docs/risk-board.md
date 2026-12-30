# Agile Risk Board: FoodBridge MVP

Scoring: Low = 1, Medium = 2, High = 3. Score = Probability × Impact. The board is reviewed at every Sprint Review and Retrospective.

Last reviewed: 30 December 2026 (Sprint 2 Review and Retrospective)

| ID | Risk | Category | Probability | Impact | Score | Mitigation | Status |
|----|------|----------|-------------|--------|-------|------------|--------|
| R1 | The scope is too large for three short sprints that include the Christmas break | Process | High | High | 9 | MoSCoW priorities; Could items only after all Must items are done; a clear Sprint Goal each sprint; the stakeholder agreed that a smaller, reliable system is better (SD-01) | Open |
| R10 | Two usernames look identical but use different alphabets, so one organisation could pretend to be another (found in exploratory testing, BUG-01) | Security | Medium | High | 6 | Allow only Latin letters, numbers and @/./+/-/_ in usernames (BUG-01, Must) | Mitigated |
| R2 | Two charities reserve the same listing at the same time, so one arrives to find the food gone (the stakeholder's biggest fear) | Technical | Medium | High | 6 | Single atomic database update allowing only one active reservation per listing, verified by unit tests, BDD scenario, two-browser check and green CI (US-06, Must) | Mitigated |
| R3 | A listing is reserved or collected after its deadline, or deadlines are wrong because of time zones | Technical | Medium | High | 6 | Time zone set to Europe/London (done in T-01); status calculated from the deadline; tests at the exact deadline (US-06, US-09) | Reduced |
| R4 | A user can see or change another user's data, for example a donor editing another donor's listing | Security | Medium | High | 6 | Role and owner checks on every page; a test for each story (Definition of Done, point 5) | Open |
| R5 | AI-generated code that the team cannot explain at the demonstration | Process | Medium | High | 6 | The human Developer / Tester reviews every story and pairs with Claude; review is part of the Definition of Done | Open |
| R6 | Team members are not available at the same time (both students work and study) | People | Medium | Medium | 4 | Short evening daily sync in writing; sprint log on GitHub. The Product Owner's late reply on 14 December was resolved on 15 December | Open |
| R7 | The stakeholder changes requirements late | Requirement | Medium | Medium | 4 | Sprint Review with the stakeholder at the end of every sprint; the Product Owner re-prioritises the backlog | Open |
| R8 | Secret key or passwords committed to the public repository | Security | Low | High | 3 | Settings read from environment variables (done in T-01) | Mitigated |
| R9 | SQLite is not suitable for a live multi-user service | Technical | Low | Medium | 2 | Accepted for the MVP demonstration; PostgreSQL noted for a production release | Accepted |
| R11 | Finished work is not committed or pushed, so GitHub and CI do not show the real state of the code (happened with US-04 on 28 December; recurred with US-05 to US-07 on 29 December) | Process | Medium | High | 6 | Work in one environment only; run git pull before starting; push straight after every commit and read push output; PO and Scrum Master verify CI green on GitHub Actions before acceptance (worked for US-08 to US-10) | Reduced |
| R12 | The free Codespaces allowance runs out and the team cannot work (happened on 28 December) | Tools | Medium | Medium | 4 | Local development environment set up on Dimitar's computer; unused codespaces deleted; spending capped at $1 | Reduced |
