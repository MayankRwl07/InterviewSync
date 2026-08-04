# Interview Scheduling System — Backend

A production-ready backend API for managing campus placement interviews, built with **FastAPI** and **MongoDB**. Supports three roles — Students, Recruiters, and Placement Coordinators — with JWT-based authentication, role-based authorization, automatic conflict detection for interview slots, and a lightweight in-app notification system.

---

## Project Overview

This system was built to solve a real problem colleges face during placement season: recruiters posting interview slots, students booking them, and constant last-minute reschedules/cancellations — all without any central system to prevent double bookings or scheduling clashes.

The backend exposes a REST API that lets:
- **Recruiters** create interview slots and manage their schedule
- **Students** browse and book available slots, and raise complaints if something goes wrong
- **Placement Coordinators** get a system-wide view and resolve student complaints

All conflict detection (overlapping interviews, double bookings) happens automatically at the API level — no manual checking needed.

---

## Features

- 🔐 **JWT Authentication** — register/login with role selection (student, recruiter, coordinator)
- 🛡️ **Role-Based Authorization** — routes are locked to specific roles via a reusable dependency
- 📅 **Interview Slot Management** — create, book, reschedule, cancel
- ⚠️ **Conflict Detection** — prevents recruiters from creating overlapping slots and students from double-booking themselves
- 🔁 **Rescheduling** — re-validates conflicts against the new proposed time
- 📊 **Role-Specific Dashboards** — student timeline, recruiter slot summary, coordinator system overview
- 🔔 **Notifications** — structured, DB-backed notification system (delivery provider left as an integration point)
- 📝 **Complaint Management** — students file complaints tied to specific interviews, coordinators resolve them
- 📖 **Auto-generated Swagger docs** at `/docs`
- 🐳 **Fully Dockerized** — API + MongoDB via `docker-compose`

---

## Tech Stack

| Layer            | Technology              |
|-------------------|--------------------------|
| Framework         | FastAPI                 |
| Database          | MongoDB (via Motor, async driver) |
| Auth              | JWT (PyJWT) + bcrypt (passlib) |
| Validation        | Pydantic v2              |
| Server            | Uvicorn                  |
| Containerization  | Docker, Docker Compose   |
| API Docs          | Swagger UI (built into FastAPI) |

---

## Folder Structure

```
interview-scheduler/
├── app/
│   ├── main.py                     # FastAPI app instance, router registration, exception handler
│   ├── config.py                   # Environment-based settings
│   ├── database.py                 # MongoDB connection (Motor)
│   │
│   ├── routers/                    # HTTP layer — request/response only
│   │   ├── auth_router.py
│   │   ├── interview_slot_router.py
│   │   ├── dashboard_router.py
│   │   ├── notification_router.py
│   │   └── complaint_router.py
│   │
│   ├── services/                   # Business logic
│   │   ├── auth_service.py
│   │   ├── interview_slot_service.py
│   │   ├── dashboard_service.py
│   │   ├── notification_service.py
│   │   └── complaint_service.py
│   │
│   ├── repositories/                # Raw MongoDB queries only
│   │   ├── user_repository.py
│   │   ├── interview_slot_repository.py
│   │   ├── dashboard_repository.py
│   │   ├── notification_repository.py
│   │   └── complaint_repository.py
│   │
│   ├── schemas/                      # Pydantic request/response models
│   │   ├── auth_schema.py
│   │   ├── interview_slot_schema.py
│   │   ├── dashboard_schema.py
│   │   ├── notification_schema.py
│   │   └── complaint_schema.py
│   │
│   ├── models/                        # Internal DB document shapes
│   │   ├── user_model.py
│   │   ├── interview_slot_model.py
│   │   ├── notification_model.py
│   │   └── complaint_model.py
│   │
│   └── utils/
│       ├── jwt_handler.py
│       └── security.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

**Why this structure?** Each layer has exactly one job — routers handle HTTP, services hold business rules, repositories talk to Mongo, schemas define the API contract, and models define what's actually stored. This keeps the codebase easy to navigate and easy to unit test layer-by-layer.

---

## Installation (Local, without Docker)

**Prerequisites:** Python 3.11+, MongoDB running locally (or a connection string to a hosted instance).

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd interview-scheduler

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment variables
cp .env.example .env
# IMPORTANT: change MONGO_URI to mongodb://localhost:27017 if running Mongo locally
# (the .env.example default assumes Docker Compose networking)

# 5. Run the app
uvicorn app.main:app --reload
```

The API will be live at **http://localhost:8000**
Swagger docs at **http://localhost:8000/docs**

---

## Docker Setup

**Prerequisites:** Docker and Docker Compose installed.

```bash
# 1. Copy environment variables
cp .env.example .env

# 2. Build and start both the API and MongoDB
docker-compose up --build

# 3. To run in the background
docker-compose up -d --build

# 4. To stop everything
docker-compose down
```

Once running:
- API → **http://localhost:8000**
- Swagger UI → **http://localhost:8000/docs**
- MongoDB → exposed on **localhost:27017** (for tools like MongoDB Compass)

To stop and also wipe the database:
```bash
docker-compose down -v
```

---

## API Documentation

Once the app is running, interactive Swagger docs are available at:

```
http://localhost:8000/docs
```

And ReDoc (alternate docs UI) at:

```
http://localhost:8000/redoc
```

A ready-to-import **Postman collection** covering every endpoint (with example success/error responses) is included alongside this project.

### Endpoint Summary

| Module | Method | Endpoint | Role Required |
|---|---|---|---|
| Auth | POST | `/auth/register` | Public |
| Auth | POST | `/auth/login` | Public |
| Auth | GET | `/auth/me` | Any authenticated user |
| Slots | POST | `/slots/` | Recruiter |
| Slots | GET | `/slots/available` | Any authenticated user |
| Slots | GET | `/slots/my` | Student / Recruiter |
| Slots | POST | `/slots/{slot_id}/book` | Student |
| Slots | PUT | `/slots/{slot_id}/reschedule` | Recruiter |
| Slots | DELETE | `/slots/{slot_id}` | Owner (student/recruiter) or Coordinator |
| Dashboard | GET | `/dashboard/student` | Student |
| Dashboard | GET | `/dashboard/recruiter` | Recruiter |
| Dashboard | GET | `/dashboard/coordinator` | Coordinator |
| Notifications | GET | `/notifications/` | Any authenticated user |
| Notifications | PUT | `/notifications/{id}/read` | Any authenticated user |
| Complaints | POST | `/complaints/` | Student |
| Complaints | GET | `/complaints/my` | Student |
| Complaints | GET | `/complaints/` | Coordinator |
| Complaints | PUT | `/complaints/{id}/status` | Coordinator |

---

## Authentication

This API uses **stateless JWT authentication**.

1. Register via `POST /auth/register` with a `role` (`student`, `recruiter`, or `coordinator`)
2. Login via `POST /auth/login` to receive an `access_token`
3. Pass the token on every protected request as a Bearer token:

```
Authorization: Bearer <your_access_token>
```

In Swagger UI, click the **Authorize** button and paste the token to test protected routes directly from `/docs`.

Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default: 60 minutes, configurable via `.env`).

Role-based access is enforced per-route — e.g., only a `recruiter` can create a slot, only a `student` can book one. Attempting an action outside your role returns a `403 Forbidden` with a clear error message.

---

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
MONGO_URI=mongodb://mongodb:27017
DB_NAME=interview_scheduler
JWT_SECRET_KEY=change-this-to-a-long-random-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

| Variable | Description | Default |
|---|---|---|
| `MONGO_URI` | MongoDB connection string. Use the Docker service name (`mongodb`) when running via Compose, or `localhost` when running the app directly | `mongodb://mongodb:27017` |
| `DB_NAME` | Database name | `interview_scheduler` |
| `JWT_SECRET_KEY` | Secret used to sign JWTs — **must** be changed in production | *(placeholder)* |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token validity window | `60` |

⚠️ **Never commit your real `.env` file.** Only `.env.example` should be tracked in git.

---

## Future Improvements

- Refresh token support (currently tokens simply expire — no revocation/refresh flow)
- Real notification delivery (email via SendGrid, SMS via Twilio) — structure already in place, `send_notification()` is a marked stub
- Atomic slot booking via `find_one_and_update` to eliminate the last race-condition window under heavy concurrent load
- Pagination on list endpoints (`/slots/available`, `/complaints/`) for large datasets
- MongoDB indexes on `start_time`, `end_time`, `recruiter_id`, `student_id` for query performance at scale
- Recruiter-side visibility/response to complaints filed against them
- Automated test suite (pytest + `httpx.AsyncClient` + a test database)
- Rate limiting on `/auth/login` to prevent brute-force attempts

---

## License

This project is licensed under the **MIT License** — free to use, modify, and distribute for educational or commercial purposes.

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```
