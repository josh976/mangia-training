# Mangia Kickoff Training — Evaluation Platform

## Overview
Mobile-first web app for peer-led station training evaluation. Tracks employee learning via Kirkpatrick model (K1-K4). No app store — browser-based, works on any phone.

---

## Stations
1. Uniforms
2. Ops/Warehouse (Ron)
3. Buffet Setup & Teardown
4. Culinary (Noah)
5. Sales/FOH (Josh + Kayden)

---

## Data Model

### Employee Entry (per station visit)
| Field | Type | Notes |
|-------|------|-------|
| id | UUID | auto |
| timestamp | datetime | auto |
| name | string | free text |
| position | enum | FOH, BOH, Warehouse, Sales, Management, Other |
| start_year | enum | "New", "2024", "2023", "2022", "2021", "2020", "Pre-2020" |
| returning | boolean | auto-calculated from "attended last year?" |
| attended_last_year | boolean | "Yes / No" |
| comparison_to_last_year | enum | N/A (new), Much Better, Somewhat Better, Same, Somewhat Worse, Much Worse |
| station | enum | the 5 stations |
| k1_usefulness | int | 1-5 rating |
| k1_open | string | "One thing you'll take from this" — free text |
| k2_three_things | string | Employee-entered: "The 3 things I learned are..." |
| k2_trainer_check | enum | Pending, Got It, Needs Review |
| event_id | string | optional — for tying to a specific kickoff event |

### Captain Observation (K3/K4 — ongoing after event)
| Field | Type | Notes |
|-------|------|-------|
| id | UUID | auto |
| timestamp | datetime | auto |
| observer_name | string | Captain/event lead name |
| employee_name | string | Who was observed |
| station | enum | Which station/skill |
| k3_behavior_score | int | 1-5 |
| k3_notes | string | Open text |
| k4_result_indicator | string | "Error-free shift", "Retraining needed", "Policy violation", etc. |

---

## App Screens

### 1. Home / Station Select
- Clean landing page
- 5 large station buttons + "Captain Observation" button
- Mangia branding, mobile-optimized

### 2. Employee Entry Form (per station)
Steps:
1. **Station confirm** — "You are at: [Station Name]" with confirmation button
2. **Employee Info** — Name, Position (dropdown), Start Year (dropdown), Attended Last Year? (Yes/No)
3. **K1 Questions:**
   - "How useful was this station?" ★★★★☆ (1-5 tap)
   - If returning: "How does this compare to last year?" (Much Better → Much Worse buttons)
   - "What's one thing you'll take from this?" (text input)
4. **K2 — Three Things:**
   - Prompt: "Before you move on — what are the 3 things this station made sure you know?"
   - Text area for 3 bullet points or paragraph
5. **Submission confirmation** — "All set — head to your next station!"

### 3. Trainer/Lead Quick Check
- After employee submits, trainer sees: "Did [Name] demonstrate the 3 things?"
- Two buttons: ✓ Got It | ↩ Needs Review
- Takes 2 seconds, works on same phone/screen

### 4. Captain Observation Form (K3/K4)
- Observer enters their name
- Selects employee being observed
- Selects station/skill area
- K3: "How consistently did they apply the training?" (1-5)
- K3 notes: free text
- K4 indicator: dropdown (Error-free shift / Retraining needed / Policy violation / etc.)
- Submit

### 5. Dashboard (password protected — for Josh/Tim/Leads)
- **Overview tab:** Total submissions, K1 averages by station, K2 completion rate
- **Station drill-down:** See all K1 scores + open responses + K2 three things for any station
- **K2 Review:** Flag any "Needs Review" entries, search by employee name
- **K3/K4 Log:** All captain observations, filterable by employee, station, date
- **Export:** CSV download of all data

---

## Technical Approach
- **Backend:** FastAPI (Python) + SQLite — runs on Josh's MacBook
- **Frontend:** Vanilla HTML/CSS/JS — mobile-first, no framework needed
- **Hosting:** Runs locally, exposed via ngrok for public URL (or local network access)
- **No external DB** — SQLite file, stored at ~/.hermes/mangia-training/data.db

## Access
- Employee form: open to anyone with the link
- Dashboard: simple password (shared among leadership team)
- Captain form: open to leads with the link

## Kirkpatrick Mapping
- K1 (Reaction) → Usefulness rating + comparison + open text — captured same day
- K2 (Learning) → Employee's 3 things text + trainer Got It / Needs Review — captured same day
- K3 (Behavior) → Captain observation form — captured ongoing post-event
- K4 (Results) → K4 indicator field on captain form — captured ongoing post-event

---

## Out of Scope (Phase 1)
- User authentication / individual logins
- Year-over-year name matching
- Automated K3/K4 reminders
- Native apps
