# IS601 Final Project Reflection: Advanced Operations, Usage Statistics, Playwright E2E & CI/CD

## Overview

For the IS601 Final Project, I extended the FastAPI and SQLAlchemy BREAD calculation application with two new mathematical operations (**Exponentiation** and **Modulus**) and a user-scoped **Usage Summary** analytics feature (`GET /calculations/stats`), integrated across the backend models and Pydantic schemas, Jinja2/Tailwind frontend templates, automated unit/integration/Playwright E2E tests, and GitHub Actions CI/CD deployment to Docker Hub.

---

## Key Implementation Highlights

1. **Polymorphic `Exponentiation` and `Modulus` Models & Validation Schemas**
   - Added `Exponentiation` (`polymorphic_identity="exponentiation"`) and `Modulus` (`polymorphic_identity="modulus"`) subclasses to `app/models/calculation.py` and registered both in `Calculation.create()`.
   - Extended `CalculationType` and `CalculationBase.validate_inputs` in `app/schemas/calculation.py` to enforce zero-divisor validation (`Cannot perform modulus by zero`) prior to database persistence, alongside overflow protection in `Exponentiation.get_result()`.

2. **User-Scoped Usage Statistics (`GET /calculations/stats`) & Dashboard Summary**
   - Implemented `GET /calculations/stats` in `app/main.py` using `CalculationStatsResponse` to compute total saved calculations, mean result, average operand count, and most frequently used operation for the authenticated user.
   - Added a four-card **Usage Summary** panel to `templates/dashboard.html` that refreshes automatically whenever calculations are created, updated, or deleted, and updated `view_calculation.html` and `edit_calculation.html` to render `^` and `%` operator symbols and live previews.

3. **Three-Tier Automated Testing**
   - **Unit Tests (`tests/unit/test_calculation.py`):** Verified `Exponentiation` and `Modulus` arithmetic, factory instantiation, single-operand rejection, and modulo-by-zero exceptions.
   - **Integration Tests (`tests/integration/test_advanced_features.py`):** Verified authenticated `POST /calculations` persistence, `422` validation on `% 0`, and `GET /calculations/stats` aggregation against PostgreSQL.
   - **Playwright E2E Tests (`tests/e2e/test_calculations_bread.py`):** Validated full BREAD workflows, live UI metrics updates, visual operator rendering, client/server validation errors, and unauthenticated route protection.

---

## Technical Challenges & Resolutions

1. **FastAPI Route Ordering for `/calculations/stats`**
   - Placing `GET /calculations/stats` after `GET /calculations/{calc_id}` causes FastAPI to treat `"stats"` as a path parameter and fail UUID parsing with HTTP `400`. Defining `/calculations/stats` above `/calculations/{calc_id}` ensured clean route resolution.
2. **Playwright Compatibility on GitHub Actions Ubuntu Runners**
   - GitHub Actions updated `ubuntu-latest` to Ubuntu 26.04, which `playwright==1.50.0` did not yet support for `--with-deps`. Pinning the test runner to `runs-on: ubuntu-24.04` in `.github/workflows/test.yml` restored reliable headless Chromium execution.
3. **Updating Legacy Negative Factory Tests**
   - Previously, `test_calculation_factory_invalid_type` used `'modulus'` as an example unsupported operation. Updating that negative test to `'square_root'` and removing the duplicate copy in `tests/integration/` aligned the entire test suite (`90 passed`) with the newly supported `Modulus` model.

---

## CI/CD & Verification

- **Local Verification:** All `90` automated tests (unit, integration, and Playwright E2E) pass locally against PostgreSQL 17.
- **GitHub Actions & Docker Hub:** Pushing to `main` triggers the three-stage pipeline (`test` -> `security` Trivy scan -> `deploy`), building and publishing multi-architecture (`linux/amd64`, `linux/arm64`) images to `venki2005/final_project_is601:latest`.
