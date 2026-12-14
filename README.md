# FoodBridge MVP

![FoodBridge CI](https://github.com/MihaylovDimi/foodbridge/actions/workflows/ci.yml/badge.svg)

FoodBridge connects supermarkets, restaurants and cafés that have surplus food with charities and community groups that need it. This MVP replaces phone calls and spreadsheets with a web platform for time-sensitive food donations.

Built for the SWE6301 Agile Programming module (Assessment 2).

## Team

| Member | Type |
|--------|------|
| Dimitar Mihaylov | Student |
| Edgars | Student |
| Claude (Anthropic) | AI team member, approved by the module leader |

ChatGPT plays the external stakeholder, Sam Patel, Operations Manager at FoodBridge (a fictional person). It is not a team member.

### Role rotation

Roles rotate every sprint so that each member takes each role.

| Sprint | Dates | Product Owner | Scrum Master | Developer / Tester |
|--------|-------|---------------|--------------|--------------------|
| Sprint 0 | 14 to 15 Dec 2026 | Shared | Dimitar | Claude |
| Sprint 1 | 16 to 21 Dec 2026 | Edgars | Dimitar | Claude |
| Sprint 2 | 22 to 30 Dec 2026 | Claude | Edgars | Dimitar (with Claude) |
| Sprint 3 | 31 Dec 2026 to 5 Jan 2027 | Dimitar | Claude | Edgars (with Claude) |

No work is planned from 25 to 27 December. The live demonstration is on 7 January 2027.

## Definition of Done

A backlog item is Done only when:

1. Its acceptance criteria are met and accepted by the Product Owner.
2. Unit tests and, for user stories, BDD scenarios are written and pass.
3. The GitHub Actions pipeline is green (configuration check, migrations check, tests and flake8).
4. The code has been reviewed by the team member in the Developer / Tester role.
5. There is no known security issue, for example a user cannot see or change another user's data.
6. The item is closed on the project board.

## Working agreement

- **Daily sync:** a short evening check-in to plan the next day, because both students work and study during the day. Each sync is noted with its date.
- **Board:** the [GitHub Projects board](https://github.com/users/MihaylovDimi/projects/1) always shows the real state of the work. Work in progress is limited to one story per developer.
- **Commits:** small commits with a prefix (SETUP, ADD, UPDATE, FIX, REFACTOR, TEST, DOCS). A commit that finishes an item uses "closes #number". Code written with the AI team member includes the line `Co-authored-by: Claude <noreply@anthropic.com>`.
- **Secrets:** no passwords or secret keys in the repository. Settings are read from environment variables.
- **Evidence:** each member keeps dated screenshots of their own work for the individual report.
- **Sprint events:** Sprint Planning at the start of each sprint, Sprint Review with the stakeholder at the end, then a Retrospective.

## Running the project locally

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Run the tests:

```bash
python manage.py test
```

## Technology

Python 3.12, Django 5.2, SQLite (development), GitHub Actions (CI), GitHub Projects (backlog and sprint board), behave (BDD acceptance tests).
