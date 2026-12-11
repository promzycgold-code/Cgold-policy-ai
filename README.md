# Cgold PolicyAI
Company policy Q&A assistant for the Talent Nation practical project. All supplied policies describe fictional Kestrel Nova Ltd.

## Setup
Install Python 3.11. Obtain a Groq API key from https://console.groq.com/keys.
```sh
python -m venv .venv
# Activate with source .venv/bin/activate (Linux/macOS) or .venv\Scripts\Activate.ps1 (Windows)
python -m pip install -r requirements.txt
```
Copy .env.example to .env and set GROQ_API_KEY. Never commit .env. Set GROQ_MODEL to an available JSON-capable Groq model if necessary.
```sh
python -m app.main
```
First startup downloads the embedding model. Default port 8000, configurable via PORT. API docs: http://127.0.0.1:8000/docs.
In another terminal:
```sh
python -m pytest -q
python evaluate.py
```
## Design
Each numbered Markdown section is a chunk; this preserves policy boundaries and citation metadata. all-MiniLM-L6-v2 produces normalized embeddings locally. NumPy cosine similarity retrieves the top 12 sections, allowing cross-policy questions without a separate vector database. Groq generates JSON using the retrieved evidence only. Default model: llama-3.3-70b-versatile (availability must be verified). The prompt requires refusal when evidence is insufficient; no fixed similarity cutoff is used because it can reject valid multi-policy questions. Citation IDs and exact quotes are validated against retrieved sections; one correction attempt is allowed. Provider failures and invalid model responses return HTTP 500, not a refusal. The API waits at most 55 seconds for processing.

## Evaluation
Run evaluate.py against the running service. It writes actual responses to results.csv. Manually grade every row using API_CONTRACT.md and the source policies, recording notes for all failures. The script does not automatically judge semantic correctness. Do not rerun after grading without backing up results.csv.

## Limitations
Exact quote validation does not guarantee that every claim is entailed by the evidence. Retrieval can miss relevant sections, and the LLM may misinterpret conditions or calculations. Free API quotas and model availability can change. The request timeout does not cancel an already running background thread.

## Evaluation summary (pending live run)
- Correct answers: pending
- Correct refusals: pending
- Failures: pending
