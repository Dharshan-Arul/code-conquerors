# Dayflow

### Human Resource Management System | *HR made human.*

> **Dayflow turns disconnected HR tasks into one calm, intelligent workday.**

Dayflow is a polished, role-based HR workspace built for teams that want people operations to feel clear, transparent, and human. It unifies the moments that shape a workday: people records, attendance, time off, payroll visibility, and helpful workforce signals.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Hackathon Ready](https://img.shields.io/badge/Status-Hackathon%20Ready-6D5DFC?style=flat-square)

## The challenge we solve

Attendance, leave, employee records, and payroll are often spread across spreadsheets, chats, and manual approvals. This creates repetitive HR work, poor visibility, and an employee experience that feels transactional.

**Dayflow creates one source of truth for the workday**: employees can self-serve, while HR can act with confident, real-time context.

## What makes it demo-ready

- Two real experiences: an HR administrator command center and an employee self-service portal.
- End-to-end workflows: add a teammate, check in/out, request leave, approve/reject it, and view payroll details.
- A judge-friendly **Dayflow Intelligence** insight that translates attendance patterns into an easy-to-understand team wellbeing signal.
- Seeded data so the app immediately looks alive instead of empty.
- Responsive, custom UI with no frontend build step.

## Team Dayflow

| Team member | Role | Contribution |
| --- | --- | --- |
| **A. Dharshan** | **Team Leader - Full-Stack & Product Lead** | Led the product direction and team delivery; designed the system architecture; implemented Flask backend logic, database models, authentication, role-based access, and the end-to-end HR workflows. Shaped the final product story and pitch. |
| **C. Niranjan** | **UI/UX & Frontend Engineer** | Designed the Dayflow visual language and employee experience; built responsive dashboard screens, reusable UI components, forms, visual states, and refined interaction details for a polished demo. |
| **P. Harikumar** | **Data, Testing & Product Engineer** | Developed realistic HR data scenarios; supported attendance and wellbeing insight logic; tested core workflows and edge cases; strengthened payroll views, validation, and demo readiness. |

> Together, we built Dayflow as a product, not just a project: a workspace that gives every team a clearer, calmer rhythm for work.

## Technology stack

- **Backend:** Python and Flask
- **Authentication:** Flask-Login with hashed passwords
- **Database:** SQLite and Flask-SQLAlchemy
- **Frontend:** HTML5, CSS3, JavaScript, and Jinja2
- **Experience:** Responsive server-rendered UI, thoughtful motion, and no separate frontend build step

## Run locally

1. Install Python 3.10 or newer.
2. From this folder, create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start Dayflow:

   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000`.

## Product flow

```text
Employee joins Dayflow
        -> Checks in -> Requests time off -> Views payroll
        -> HR sees people pulse -> Reviews request -> Team stays in flow
```

## Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| HR Admin | `admin@dayflow.demo` | `demo123` |
| Employee | `maya@dayflow.demo` | `demo123` |

## Use any email

Select **Create your workspace** on the sign-in page, then register with any valid email address and a password of at least six characters. The new account opens directly into a fully working employee dashboard.

For a production deployment, replace self-registration with company SSO or invite-only registration and add email verification. The current flow is intentionally frictionless for the hackathon demo.

## Suggested 90-second demo story

1. Sign in as **Aarav**, the HR lead, and show the live people pulse and smart workforce insight.
2. Open **Time off**, approve Maya’s request, then show that the dashboard is updated.
3. Open **People** and add a new teammate to show a true HR workflow—not static screens.
4. Sign in as **Maya**, check in, then request leave or view the payroll slip.
5. Close with: “Dayflow doesn’t just digitize HR tasks. It gives teams a calm, transparent rhythm for work.”

## Hackathon scope note

Payroll calculations and the wellbeing signal are deliberately transparent, demo-safe heuristics. In production, they would connect to policy rules, a payroll provider, and consent-aware analytics.

## Future vision

- Company SSO and verified organization invitations
- Automated notifications and downloadable salary slips
- Policy-aware leave balances and holiday calendars
- Consent-aware attendance anomaly detection and team capacity forecasting

---

### Built with purpose by Team Dayflow

**A. Dharshan | C. Niranjan | P. Harikumar**
