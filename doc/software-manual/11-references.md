# 11. References and Further Documentation

## 11.1 Core Frameworks

| Technology | Documentation |
|---|---|
| FastAPI | [fastapi.tiangolo.com](https://fastapi.tiangolo.com/) |
| Next.js | [nextjs.org/docs](https://nextjs.org/docs) |
| React | [react.dev](https://react.dev/) |
| Tailwind CSS | [tailwindcss.com/docs](https://tailwindcss.com/docs) |
| Uvicorn | [uvicorn.org](https://www.uvicorn.org/) |
| Pydantic | [docs.pydantic.dev](https://docs.pydantic.dev/) |

## 11.2 NLP and Machine Learning

| Library | Documentation |
|---|---|
| spaCy | [spacy.io](https://spacy.io/) |
| spaCy `en_core_web_trf` model | [spacy.io/models/en#en_core_web_trf](https://spacy.io/models/en#en_core_web_trf) |
| Hugging Face Transformers | [huggingface.co/docs/transformers](https://huggingface.co/docs/transformers/) |
| `facebook/bart-large-mnli` model | [huggingface.co/facebook/bart-large-mnli](https://huggingface.co/facebook/bart-large-mnli) |
| KeyBERT | [maartengr.github.io/KeyBERT](https://maartengr.github.io/KeyBERT/) |
| sentence-transformers | [sbert.net](https://www.sbert.net/) |
| `all-MiniLM-L6-v2` model | [huggingface.co/sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) |

## 11.3 Web Scraping

| Library | Documentation |
|---|---|
| BeautifulSoup4 | [beautiful-soup-4.readthedocs.io](https://beautiful-soup-4.readthedocs.io/) |
| lxml | [lxml.de](https://lxml.de/) |
| Requests | [docs.python-requests.org](https://docs.python-requests.org/) |
| HTTPX | [python-httpx.org](https://www.python-httpx.org/) |

## 11.4 External APIs and Services

| Service | Documentation |
|---|---|
| Tavily Search API | [docs.tavily.com](https://docs.tavily.com/) |
| Groq API | [console.groq.com/docs](https://console.groq.com/docs/) |
| Ollama | [ollama.com](https://ollama.com/) |
| Supabase | [supabase.com/docs](https://supabase.com/docs) |
| `@supabase/supabase-js` | [supabase.com/docs/reference/javascript](https://supabase.com/docs/reference/javascript) |

## 11.5 Frontend Libraries

| Library | Documentation |
|---|---|
| Radix UI Navigation Menu | [radix-ui.com/primitives/docs/components/navigation-menu](https://www.radix-ui.com/primitives/docs/components/navigation-menu) |
| Iconify | [iconify.design](https://iconify.design/) |
| Lucide | [lucide.dev](https://lucide.dev/) |
| Motion (Framer Motion) | [motion.dev](https://motion.dev/) |
| Tailwind Merge | [github.com/dcastil/tailwind-merge](https://github.com/dcastil/tailwind-merge) |
| clsx | [github.com/lukeed/clsx](https://github.com/lukeed/clsx) |

## 11.6 Testing

| Library | Documentation |
|---|---|
| pytest | [docs.pytest.org](https://docs.pytest.org/) |
| pytest-asyncio | [pytest-asyncio.readthedocs.io](https://pytest-asyncio.readthedocs.io/) |
| FastAPI TestClient | [fastapi.tiangolo.com/tutorial/testing](https://fastapi.tiangolo.com/tutorial/testing/) |

## 11.7 DevOps and Deployment

| Technology | Documentation |
|---|---|
| Docker | [docs.docker.com](https://docs.docker.com/) |
| HuggingFace Spaces (Docker) | [huggingface.co/docs/hub/spaces-sdks-docker](https://huggingface.co/docs/hub/spaces-sdks-docker) |
| Vercel (Next.js hosting) | [vercel.com/docs](https://vercel.com/docs) |
| VitePress | [vitepress.dev](https://vitepress.dev/) |

## 11.8 Project-Internal Documentation

| Document | Path | Description |
|---|---|---|
| Project README | `README.md` | High-level overview, tech stack, and quick start |
| Backend overview | `backend/` (module docstrings) | Backend architecture and API reference |
| Information Extraction module | `backend/services/Information_Extraction/` | NLP pipeline source and tests |
| Evidence Retrieval module | `backend/services/Evidence_Retrieval/` | Retrieval, scoring, and CLI source |
| Web Scraper module | `backend/services/Web_Scraper/` | Scraper, parser, anti-crawl, site rules |
| Contribution Guide | `CONTRIBUTE.md` | Git workflow, branch naming, and commit conventions |
| User Manual | `doc/user-manual/` | End-user-facing documentation |

## 11.9 Academic and Background References

| Reference | Link |
|---|---|
| Zero-Shot Text Classification | [arxiv.org/abs/1909.00161](https://arxiv.org/abs/1909.00161) |
| BART (Denoising Sequence-to-Sequence Pre-training) | [arxiv.org/abs/1910.13461](https://arxiv.org/abs/1910.13461) |
| Sentence-BERT (Sentence Embeddings) | [arxiv.org/abs/1908.10084](https://arxiv.org/abs/1908.10084) |
| KeyBERT: Minimal Keyword Extraction | [github.com/MaartenGr/KeyBERT](https://github.com/MaartenGr/KeyBERT) |
