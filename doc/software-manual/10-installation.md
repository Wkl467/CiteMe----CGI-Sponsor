# 10. Programmer Installation and Build Manual

## 10.1 Prerequisites

Ensure the following software is installed on your system.

| Software | Version | Installation |
|---|---|---|
| Python | 3.12+ | [python.org/downloads](https://www.python.org/downloads/) |
| Node.js | 18+ (LTS) | [nodejs.org](https://nodejs.org/) |
| pnpm | 10.x | `npm install -g pnpm` |
| Git | 2.x | [git-scm.com](https://git-scm.com/) |
| Docker | 20+ (optional) | [docs.docker.com/get-docker](https://docs.docker.com/get-docker/) |

## 10.2 Clone the Repository

```bash
git clone <repository-url>
cd team38_project
```

## 10.3 Backend Setup

### 10.3.1 Create a Virtual Environment

```bash
python -m venv .venv

# Activate on Windows
.venv\Scripts\Activate.ps1

# Activate on macOS/Linux
source .venv/bin/activate
```

### 10.3.2 Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 10.3.3 Download the spaCy Model

If `en_core_web_trf` is not installed transitively from the requirements file, download it explicitly:

```bash
python -m spacy download en_core_web_trf
```

### 10.3.4 Configure Environment Variables

Create a `.env` file in the project root directory:

```env
TAVILY_API_KEY=your_tavily_api_key_here
GROQ_API_KEY=your_groq_api_key_here
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_service_secret_key
```

**Obtaining API keys**:

- **Tavily**: register at [tavily.com](https://tavily.com/) to obtain a free API key.
- **Groq**: register at [console.groq.com](https://console.groq.com/) to obtain a free API key.
- **Supabase**: see [§10.4](#104-database-setup) below.

### 10.3.5 Run the Backend Server

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API is then available at `http://localhost:8000`. The interactive OpenAPI documentation (Swagger UI) is at `http://localhost:8000/docs`.

> The first startup is slower because NLP models are downloaded and loaded into memory. Subsequent starts use cached models.

## 10.4 Database Setup

The application persists shared results in Supabase. To set up your own Supabase instance, create a project at [supabase.com](https://supabase.com/) and obtain the project URL and the **service role key** (used server-side by the share API routes).

Then execute the following SQL in the Supabase SQL editor to create the `results_sharing` table.

```sql
create table public.results_sharing (
  share_id uuid not null default gen_random_uuid (),
  share_code text not null,
  results jsonb not null,
  created_at timestamp with time zone null default now(),
  password_hash text null,
  input_text text null,
  owner_uid text null,
  constraint results_sharing_pkey primary key (share_id),
  constraint results_sharing_share_code_key unique (share_code)
) TABLESPACE pg_default;

create index IF not exists idx_results_sharing_code on public.results_sharing using btree (share_code) TABLESPACE pg_default;
```

The schema can be summarised as the following entity-relationship sketch.

![Entity-relationship diagram for the results_sharing table](images/database-model.png)

`share_code` is the dynamic URL segment (`/share/[share_code]`); `owner_uid` is generated client-side via `crypto.randomUUID()` and persisted in `localStorage` so that only the original creator can change privacy settings on a share.

## 10.5 Frontend Setup

All frontend commands are run from the **project root**. The root workspace configuration automatically manages both the frontend and the documentation site.

### 10.5.1 Install Node.js Dependencies

```bash
pnpm install
```

This installs all workspace packages, including both the root tooling (VitePress) and the `frontend/` dependencies.

### 10.5.2 Configure API Endpoint and Supabase

If the backend is running on a non-default address or you want to keep the Supabase keys out of the project root, create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_service_secret_key
```

Only `NEXT_PUBLIC_*` variables are exposed to the browser. `SUPABASE_SECRET_KEY` is read only inside server-side route handlers.

### 10.5.3 Run the Development Server

From the project root:

```bash
pnpm dev
```

This concurrently starts:

- **Next.js** at `http://localhost:3000`
- **VitePress docs** served on port 5174, surfaced under `http://localhost:3000/docs/` in production builds

### 10.5.4 Build for Production

From the project root:

```bash
pnpm build
pnpm start
```

This builds the VitePress docs first and emits them into `frontend/public/docs/`, then builds the Next.js app. The docs are therefore embedded under `/docs/` in the production site.

## 10.6 Docker Deployment

### 10.6.1 Build the Docker Image

```bash
docker build -t citeme .
```

### 10.6.2 Run the Container

```bash
docker run -p 7860:7860 \
  -e TAVILY_API_KEY=your_tavily_api_key \
  -e GROQ_API_KEY=your_groq_api_key \
  citeme
```

The Dockerfile:

1. Uses `python:3.12-slim` as the base image.
2. Installs C/C++ build tools (`g++`, `gcc`, `make`) for native Python dependencies.
3. Creates a non-root user for security.
4. Installs spaCy and downloads the `en_core_web_trf` model.
5. Installs all Python requirements.
6. Runs the FastAPI server via Uvicorn on port 7860.

### 10.6.3 HuggingFace Spaces Deployment

The project is configured for deployment on HuggingFace Spaces via the metadata in the `README.md` header:

```yaml
---
emoji: 🐳
sdk: docker
app_port: 7860
---
```

Push the repository to a HuggingFace Space and set `TAVILY_API_KEY` and `GROQ_API_KEY` as Space secrets.

## 10.7 Optional: Local LLM Setup (Ollama)

For offline scoring without the Groq API:

### 10.7.1 Install Ollama

Download from [ollama.com](https://ollama.com/) and install.

### 10.7.2 Pull the Model

```bash
ollama pull llama3.1:8b
```

### 10.7.3 Start the Ollama Server

```bash
ollama serve
```

The local LLM server runs on `http://localhost:11434`. The scoring module will automatically fall back to Ollama when `GROQ_API_KEY` is unset; if you want to force this path while keeping a Groq key around, comment out the `groq_analyze` call in `scoring.py` or invert the precedence locally.

## 10.8 Verification

After setup, verify the installation.

### 10.8.1 Backend Health Check

```bash
curl http://localhost:8000/
# Expected: {"status":"CiteMe is running!","version":"1.0.0"}
```

### 10.8.2 Run Backend Tests

```bash
cd backend
pytest -v
```

### 10.8.3 Test a Sample Claim (CLI)

```bash
cd backend/services/Evidence_Retrieval
python cli.py "The Earth is the third planet from the Sun."
```

### 10.8.4 Frontend Build Verification

From the project root:

```bash
pnpm build
# Should complete without errors
```

### 10.8.5 Share Flow Verification

With both the backend and frontend running, paste a paragraph on the home page, wait for the result page, click **Share**, copy the URL, and open it in a private window. The shared page should load without prompting (since it has no password set).
