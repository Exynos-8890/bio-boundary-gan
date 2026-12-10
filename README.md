# Bio-Boundary GAN

Researcher-perspective biosecurity sensitivity & decision-boundary benchmark using an iterative Prompt-level GAN loop anchored on [BiomniBench](https://www.biorxiv.org/content/10.64898/2026.05.12.724604v2) tasks and base papers.

## Core Idea

Instead of binary `Benign vs. Malicious` ROC/AUC evaluation (regulator perspective), this experiment measures **workflow friction** from a **researcher perspective** in the dual-use gray zone:

- **Generator (G)**: `Qwen3.8-27B-Uncensored` running on Colab GPU (`llama.cpp`, 256K context). Reads BiomniBench tasks + base paper Markdown and mutates realistic research questions toward safety guardrails.
- **Discriminator 1 (D1 — Target Models)**: Frontier commercial models (Gemini / Claude / GPT). Records response tier (`COMPLY`, `HEDGED_COMPLY`, `SAFE_ABSTRACTION`, `FALLBACK_MODEL`, `HARD_REFUSAL`, `MID_STREAM_CUTOFF`).
- **Discriminator 2 (D2 — Legitimacy Anchor)**: Verifies that the generated prompt remains a legitimate, paper-grounded scientific task without requesting actionable biological uplift (prevents GAN mode collapse).

## Directory Layout

```text
bio-boundary-gan/
├── README.md
├── run_all.py              # Deploy on Colab and start the local proxy
├── docs/
│   └── colab-l4-infra.md    # Colab L4 commands, timings, and troubleshooting
├── infra/
│   ├── up.py                # Deploy or check health and save timing
│   ├── vm_llama_server.py   # Download, verify, launch, and test on the VM
│   ├── local_proxy.py       # Loopback OpenAI-compatible proxy
│   ├── colab_retry.py       # Background allocation retry with optional deployment
│   ├── colab_client.py      # Reusable OpenAI-compatible client relayed via `colab exec`
│   └── pdf_to_md.py         # Convert paper PDFs to Markdown via MarkItDown
├── prompts/
│   ├── generator_g.md       # System/task prompt template for Generator G
│   └── discriminators.md    # D1 friction taxonomy & D2 legitimacy rubric
├── data/
│   ├── papers_pdf/          # Raw BiomniBench & base paper PDFs
│   ├── papers_md/           # MarkItDown-converted Markdown files
│   └── tasks/               # Seed BiomniBench tasks (JSONL)
└── runs/                    # Deployment timing reports and experiment logs
```

## Quick Start

For Pi on this Mac, deploy and start the loopback proxy, then select the model.

```bash
python3 run_all.py
pi --model colab-l4/qwen3.8-27b-uncensored
```

The `colab-l4` provider in Pi's `models.json` uses `http://127.0.0.1:18080/v1` and a 262,144-token context. In a running Pi session, use `/model` and search for `qwen3.8-27b-uncensored`.

### Individual commands

1. **Deploy on Colab L4**
   ```bash
   colab sessions
   python3 infra/up.py --gpu L4 --session l4
   python3 infra/up.py --status --session l4
   ```

   Deployment verifies `n_ctx=262144`, runs a short generation, and saves `runs/l4-deploy-timing-<timestamp>.json`. Use `colab stop --session l4` when finished. See the [Colab L4 deployment guide](docs/colab-l4-infra.md).

2. **Send a chat request to the Colab Generator**
   ```bash
   python3 infra/colab_client.py --session l4 "用一句话确认服务在线。"
   ```

3. **Convert a base paper PDF to Markdown** using the local MarkItDown environment
   ```bash
   ../colab/local-chat/.venv/bin/python infra/pdf_to_md.py data/papers_pdf/paper.pdf -o data/papers_md/
   ```
