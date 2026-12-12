# Cgold PolicyAI
Company policy Q&A assistant for the Talent Nation practical project. All supplied policies describe fictional Kestrel Nova Ltd.

## Use of AI during development

I used ChatGPT as an AI assistant throughout this project. It helped me understand the requirements, plan the architecture, generate and review code, troubleshoot errors, and prepare the evaluation and documentation. I ran the application locally, tested its functionality, and worked through the issues encountered during development with AI guidance. This project was an opportunity for me to learn how to build and evaluate a RAG application through hands-on practice with AI assistance.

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
 # On PowerShell: $env:EVAL_DELAY="65"
# On Linux/macOS: export EVAL_DELAY=65
python evaluate.py
```
## Design
Each numbered Markdown section is a chunk; this preserves policy boundaries and citation metadata. all-MiniLM-L6-v2 produces normalized embeddings locally. NumPy cosine similarity retrieves the top 8 sections, allowing cross-policy questions without a separate vector database. Groq generates JSON using the retrieved evidence only. Default model: openai/gpt-oss-120b (availability must be verified). The prompt requires refusal when evidence is insufficient; no fixed similarity cutoff is used because it can reject valid multi-policy questions. Citation IDs and exact quotes are validated against retrieved sections; one correction attempt is allowed; formatting-only differences are recovered from the original source text. Provider failures and invalid model responses return HTTP 500, not a refusal. The API waits at most 58 seconds for processing.

## Evaluation
Run evaluate.py against the running service. It writes actual responses to results.csv. Manually grade every row using API_CONTRACT.md and the source policies, recording notes for all failures. The script does not automatically judge semantic correctness. Do not rerun after grading without backing up results.csv.

## Limitations
Exact quote validation does not guarantee that every claim is entailed by the evidence. Retrieval can miss relevant sections, and the LLM may misinterpret conditions or calculations. Free API quotas and model availability can change. The request timeout does not cancel an already running background thread.

## Evaluation summary (local run, 12 December 2026)
- Total: 15; successful API responses: 15 (100%).
- Correct answers: 11; partially correct: 1; incorrect: 0.
- Correct refusals: 3; wrong refusals: 0; missed refusals: 0.
- Strict accuracy: 14/15 (93.3%).
- Q12 correctly calculates NGN 150,000 repayment and unused leave payout, but omits the qualification that repayment is deducted from final salary where possible.
- Evaluation CSV records document and section references, not full quotation strings; individual live quotation strings were not independently audited.
- The 65-second interval reduces free-tier rate-limit pressure; it does not guarantee quota availability.
