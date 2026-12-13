# Module 14 Reflection: Calculation BREAD Functionality, Playwright E2E Testing & CI/CD

## Overview

In Module 14, I extended the FastAPI and SQLAlchemy calculation service with complete **BREAD** (**B**rowse, **R**ead, **E**dit, **A**dd, **D**elete) capabilities across both the REST API and a JWT-authenticated Jinja2 web frontend, verified by automated unit, integration, and Playwright end-to-end tests and deployed via GitHub Actions to Docker Hub.

---

## Key Implementation Highlights

1. **Polymorphic Calculation Models & User-Scoped BREAD Endpoints**
   - Built all five calculation endpoints under `/calculations` (`POST`, `GET`, `GET /{id}`, `PUT /{id}`, `DELETE /{id}`) protected by `get_current_active_user` so every operation is strictly isolated to the authenticated user.
   - Leveraged SQLAlchemy polymorphic inheritance (`Addition`, `Subtraction`, `Multiplication`, `Division`) alongside Pydantic v2 schemas (`CalculationCreate`, `CalculationUpdate`, `CalculationResponse`) to validate inputs and reject invalid operations such as division by zero or fewer than two operands before database persistence.

2. **Interactive Frontend Templates**
   - Implemented `dashboard.html`, `view_calculation.html`, and `edit_calculation.html` using `fetch()` with Bearer JWT tokens stored in `localStorage`.
   - Added real-time result previewing on the edit page, confirmation prompts before deletion, and structured error banners for client-side and server-side validation feedback.

3. **End-to-End Testing with Playwright**
   - Authored `tests/e2e/test_calculations_bread.py` covering both positive and negative user journeys:
     - **Positive workflow:** Programmatic user registration, UI login, adding an addition calculation, verifying the row in the history table, inspecting the detail view, editing inputs and verifying the updated result, and deleting the record.
     - **Negative scenarios:** Client-side validation for insufficient inputs (`< 2` numbers), division-by-zero error rendering (`Cannot divide by zero`), unauthenticated API `401` enforcement, and unauthenticated browser redirection from `/dashboard` to `/login`.

---

## Technical Challenges & Debugging Resolutions

1. **Python 3.11 & Dependency Resolution**
   - Newer versions of `dnspython` (`>=2.9.2`) and `cryptography` (`>=50.0.0`) required Python 3.11+ and `cffi>=2.0.0`. Upgrading the `Dockerfile` base image from `python:3.10-slim` to `python:3.11-slim` (matching `.github/workflows/test.yml`) and relaxing the `cffi` pin resolved build-time dependency conflicts cleanly.

2. **Replacing Legacy `aioredis` with `redis.asyncio`**
   - On Python 3.11, `aioredis==2.0.1` raised `TypeError: duplicate base class TimeoutError` during registration/login imports because `asyncio.TimeoutError` was unified with `builtins.TimeoutError`. Replacing `aioredis` with `redis>=5.0.0` (`import redis.asyncio as aioredis`) restored full compatibility without changing application logic.

3. **Starlette `TemplateResponse` Signature Update**
   - Newer Starlette versions expect `request` as the first argument in `templates.TemplateResponse(request=request, name="...", context={...})`. Updating the HTML route handlers in `app/main.py` resolved `TypeError: unhashable type: 'dict'` on page loads.

4. **Rendering FastAPI `422 Unprocessable Entity` Validation Arrays in the UI**
   - When Pydantic validation fails, FastAPI returns `detail` as an array of error objects rather than a single string, which initially rendered as `[object Object]` in the frontend alert banner. Updating `register.html` and `dashboard.html` to format `Array.isArray(data.detail)` into readable messages fixed both user feedback and the Playwright negative assertion for division by zero.

---

## CI/CD & Verification

- **Local Verification:** All `101` automated tests (unit, integration, and Playwright E2E) pass locally against PostgreSQL 17.
- **GitHub Actions & Docker Hub:** Pushing to `main` triggers the three-stage pipeline (`test` -> `security` Trivy scan -> `deploy`), building and publishing multi-architecture (`linux/amd64`, `linux/arm64`) images to `vrv7222/module14_is601_assignment:latest`.
