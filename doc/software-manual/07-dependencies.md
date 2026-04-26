# 7. External Dependencies and Technologies

## 7.1 Backend Dependencies

### 7.1.1 Core Frameworks

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| FastAPI | 0.124.2 | High-performance async web framework for REST API | [fastapi.tiangolo.com](https://fastapi.tiangolo.com/) |
| Uvicorn | 0.38.0 | ASGI server for running FastAPI | [www.uvicorn.org](https://www.uvicorn.org/) |
| Pydantic | 2.12.5 | Data validation and serialisation for request/response models | [docs.pydantic.dev](https://docs.pydantic.dev/) |
| Starlette | 0.50.0 | HTTP toolkit underlying FastAPI (CORS, routing) | [www.starlette.io](https://www.starlette.io/) |

### 7.1.2 NLP and Machine Learning

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| spaCy | 3.8.11 | Sentence segmentation, named entity recognition | [spacy.io](https://spacy.io/) |
| en_core_web_trf | 3.8.0 | spaCy transformer model for English NER | [spacy.io/models](https://spacy.io/models/en#en_core_web_trf) |
| Transformers | 4.57.3 | Hugging Face library for BART-MNLI zero-shot classification | [huggingface.co/docs/transformers](https://huggingface.co/docs/transformers/) |
| PyTorch | 2.9.1 | Deep learning framework (backend for Transformers) | [pytorch.org](https://pytorch.org/) |
| sentence-transformers | 5.1.2 | Sentence embedding model (`all-MiniLM-L6-v2`) for semantic similarity | [www.sbert.net](https://www.sbert.net/) |
| KeyBERT | 0.9.0 | BERT-based keyword extraction | [maartengr.github.io/KeyBERT](https://maartengr.github.io/KeyBERT/) |
| scikit-learn | 1.8.0 | Machine learning utilities (used by KeyBERT) | [scikit-learn.org](https://scikit-learn.org/) |
| NumPy | 2.3.5 | Numerical computation for cosine similarity | [numpy.org](https://numpy.org/) |

### 7.1.3 Web Scraping

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| Requests | 2.32.5 | HTTP client for web page fetching | [docs.python-requests.org](https://docs.python-requests.org/) |
| BeautifulSoup4 | 4.13.4 | HTML parsing with CSS selectors | [www.crummy.com/software/BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) |
| lxml | 5.4.0 | HTML/XML parser with XPath support | [lxml.de](https://lxml.de/) |

### 7.1.4 External API Clients

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| Tavily | 1.1.0 | Search API client for evidence retrieval | [tavily.com](https://tavily.com/) |
| Groq | 0.37.1 | Cloud LLM inference client (LLaMA 3.3 70B) | [console.groq.com](https://console.groq.com/) |

### 7.1.5 Utilities

| Library | Version | Purpose |
|---|---|---|
| python-dotenv | 1.2.1 | Load environment variables from `.env` files |
| aiohttp | 3.13.2 | Async HTTP (dependency of Tavily) |
| Pandas | 2.3.3 | Data manipulation (optional, used in data processing) |

## 7.2 Frontend Dependencies

### 7.2.1 Core Framework

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| Next.js | 16.0.7 | React framework with App Router | [nextjs.org](https://nextjs.org/) |
| React | 19.2.0 | UI component library | [react.dev](https://react.dev/) |
| TypeScript | 5.9.3 | Type-safe language | [www.typescriptlang.org](https://www.typescriptlang.org/) |

### 7.2.2 Styling

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| Tailwind CSS | 4.1.17 | Utility-first CSS framework | [tailwindcss.com](https://tailwindcss.com/) |
| tailwind-merge | 3.4.0 | Intelligent Tailwind class merging | [github.com/dcastil/tailwind-merge](https://github.com/dcastil/tailwind-merge) |
| clsx | 2.1.1 | Conditional className construction | [github.com/lukeed/clsx](https://github.com/lukeed/clsx) |
| class-variance-authority | 0.7.1 | Component variant management | [cva.style](https://cva.style/) |
| tw-animate-css | 1.4.0 | Tailwind CSS animation utilities | — |

### 7.2.3 UI Components

| Library | Version | Purpose | Documentation |
|---|---|---|---|
| @radix-ui/react-navigation-menu | 1.2.14 | Accessible navigation menu primitives | [www.radix-ui.com](https://www.radix-ui.com/) |
| @iconify/react | 6.0.2 | Universal icon framework | [iconify.design](https://iconify.design/) |
| lucide-react | 0.553.0 | Icon set | [lucide.dev](https://lucide.dev/) |
| Motion (Framer Motion) | 12.23.25 | Animation library | [motion.dev](https://motion.dev/) |
| cobe | 0.6.5 | WebGL globe component | [cobe.vercel.app](https://cobe.vercel.app/) |
| next-themes | 0.4.6 | Theme management (dark/light mode) | — |

## 7.3 External Services

| Service | Purpose | Authentication | Required |
|---|---|---|---|
| **Tavily Search API** | Web search for evidence retrieval | `TAVILY_API_KEY` environment variable | **Yes** (core functionality) |
| **Groq Cloud API** | LLM inference for claim scoring | `GROQ_API_KEY` environment variable | **Yes** (primary) or use Ollama |
| **Ollama** (local) | Local LLM inference (fallback) | None (localhost:11434) | Optional (alternative to Groq) |

## 7.4 Environment Variables

| Variable | Description | Required | Default |
|---|---|---|---|
| `TAVILY_API_KEY` | API key for Tavily search service | Yes | `""` (empty) |
| `GROQ_API_KEY` | API key for Groq LLM service | Yes (if not using Ollama) | None |
| `NEXT_PUBLIC_API_BASE_URL` | Backend API URL for the frontend | No | `http://localhost:8000` |

These should be stored in a `.env` file at the project root directory. The backend loads environment variables using `python-dotenv`.

## 7.5 System Requirements

### 7.5.1 Minimum Hardware Requirements

| Resource | Minimum | Recommended |
|---|---|---|
| RAM | 8 GB | 16 GB |
| Disk Space | 5 GB (for ML models) | 10 GB |
| CPU | Multi-core x86_64 | Modern multi-core (4+ cores) |
| GPU | Not required (CPU inference) | NVIDIA GPU with CUDA support |

### 7.5.2 Software Requirements

| Software | Version |
|---|---|
| Python | 3.12+ |
| Node.js | 18+ (LTS recommended) |
| pnpm | 10.x |
| Docker | 20+ (for containerised deployment) |
| Git | 2.x |
