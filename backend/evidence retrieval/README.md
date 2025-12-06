# Evidence Retrieval + Scoring

This folder contains two main modules used for evidence retrieval and scoring:

- `retrieval.py` — semantic search over an indexed claim dataset using SentenceTransformers.
- `scoring.py` — a CrossEncoder-based NLI scorer that computes a credibility score and picks best evidence.

Notes:

- Both modules use lazy initialization for the heavy models so importing the modules by tests or tools
  does not automatically download model weights. Use the `retrieve_references_sync` function and
  `calculate_truth_score` to get retrieval results and a credibility score.

Quick demo (no models downloaded — uses small in-file stubs):

```powershell
cd V1/backend/evidence\ retrieval
python example_usage.py
```

CLI: run with a custom claim (loads real models/datasets)

```powershell
cd "c:\Users\avina\Comp\Study\SEPG\CiteMe Backend\V1\backend\evidence retrieval"
# Optional: control retrieval size/speed via env vars
$env:SAMPLE_SIZE = "200"   # how many rows to index
$env:TOP_K = "3"           # how many references to return

python cli.py "The Earth revolves around the Sun"

# Or read claim text from file
python cli.py --file ..\..\data\sample_texts\claim.txt --top-k 5 --sample-size 500
```

Run the included fallback tests (works without pytest):

```powershell
cd V1/backend/evidence\ retrieval/tests
python run_tests_no_pytest.py
```

If you want to run the real modules with actual models, make sure `sentence-transformers`,
`datasets` and `torch` are installed (see `requirements.txt`), and then use the module APIs.
