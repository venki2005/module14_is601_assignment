# Calculations BREAD Web Application (IS601 - Final Project)

A full-stack FastAPI web application implementing **BREAD** (**B**rowse, **R**ead, **E**dit, **A**dd, **D**elete) operations for arithmetic and advanced calculations (`addition`, `subtraction`, `multiplication`, `division`, `exponentiation`, `modulus`) alongside real-time user **Usage Summary** metrics (`GET /calculations/stats`), backed by PostgreSQL, SQLAlchemy, Pydantic v2, JWT authentication, Jinja2/Tailwind templates, Playwright E2E tests, and a GitHub Actions CI/CD pipeline deploying to Docker Hub.

- **GitHub Repository:** `https://github.com/venki2005/final_project_is601`
- **Docker Hub Repository:** `https://hub.docker.com/r/venki2005/final_project_is601`

---

## Features

- **JWT Authentication & Security:** User registration (`/auth/register`) and login (`/auth/login`) with `bcrypt` password hashing, JWT access/refresh tokens, user-scoped database queries, and `redis.asyncio` token blacklist support.
- **Calculation BREAD API (`/calculations`):**
  - **Add (`POST /calculations`):** Creates and persists a new calculation using polymorphic SQLAlchemy models (`Addition`, `Subtraction`, `Multiplication`, `Division`, `Exponentiation`, `Modulus`).
  - **Browse (`GET /calculations`):** Lists all calculations belonging to the authenticated user.
  - **Read (`GET /calculations/{id}`):** Retrieves a single calculation by UUID (scoped to its owner).
  - **Edit (`PUT /calculations/{id}`):** Updates input values and recalculates the result while preserving the operation type.
  - **Delete (`DELETE /calculations/{id}`):** Removes a calculation record and returns HTTP `204 No Content`.
- **Advanced Features (Final Project):**
  - **Exponentiation (`^`) & Modulus (`%`):** Supports multi-operand sequential exponentiation (`a ** b`) and remainder (`a % b`) operations with zero-divisor validation.
  - **Usage Statistics & Summary (`GET /calculations/stats`):** Computes and displays total calculations, mean result, average operand count, and most frequently used operation on the dashboard.
- **Interactive Frontend UI:**
  - Responsive Jinja2 + Tailwind CSS pages (`/register`, `/login`, `/dashboard`, `/dashboard/view/{id}`, `/dashboard/edit/{id}`) with live edit result previews and structured Pydantic `422` error banners.
- **Automated Testing & CI/CD:**
  - Unit, integration, and Playwright E2E test suites (`90 passed`).
  - GitHub Actions workflow (`test` -> `security` Trivy scan -> `deploy` multi-architecture image push to Docker Hub).

---

## Running Locally with Docker Compose

1. **Clone the repository:**
   ```bash
   git clone git@github.com:venki2005/final_project_is601.git
   cd final_project_is601
   ```
