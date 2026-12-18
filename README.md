# AISEAW Agentic Workflows — Python Lab

This is a small, standalone Python program that demonstrates five agentic workflow patterns and an augmented LLM with a local language model. It does not use Flowise and does not need an API key.

## What you need

- Windows and Python 3.10 or newer
- Ollama installed at `D:\Ollama`
- The local model `qwen3:0.6b` stored at `D:\OllamaModels`

The program uses only Python's built-in libraries, so no `pip install` step is needed. It starts Ollama automatically if the local Ollama API is not already running. If the model is missing, it asks Ollama to download it.

## Run it

1. Open PowerShell.
2. Go to this folder. If it is at the requested D: location, run:

   ```powershell
   cd "D:\Agentic AI Lab\Python Agentic Workflows"
   ```

3. Start the menu:

   ```powershell
   py -3 agentic_workflows.py
   ```

4. Enter a number from 1 to 6, then type a question. Choose 6 for the augmented LLM example. Enter `Q` to quit.

If `py` is not recognized, use `python agentic_workflows.py` instead.

## The five patterns

| Choice | Pattern | What the program does |
|---|---|---|
| 1 | Prompt Chaining | The first model call makes an outline. The second call uses it to write an answer. |
| 2 | Routing | A model labels the request Technical, Course, or General, then the matching helper instruction answers it. |
| 3 | Parallelization | Three independent model calls produce a definition, an example, and a practice question concurrently; a final call combines them. |
| 4 | Orchestrator-Workers | An orchestrator plans three small tasks, three specialist workers complete them concurrently, and the orchestrator combines their results. |
| 5 | Evaluator-Optimizer | A writer drafts an answer, an evaluator gives rubric-based feedback, and an optimizer improves the draft once. |
| 6 | Augmented LLM | Adds local retrieval, a safe calculator, a date tool, and short-term conversation memory to the model. |

## Easy class explanation

- **Prompt Chaining:** do step one, then use its result in step two.
- **Routing:** decide which helper should answer first.
- **Parallelization:** ask independent helpers to work at the same time, then combine their work.
- **Orchestrator-Workers:** plan the sub-tasks, assign specialists, and combine their work.
- **Evaluator-Optimizer:** draft, check against a rubric, and improve using the feedback.
- **Augmented LLM:** give the model relevant notes, clearly described tools, and recent conversation context.

For a simple lab demonstration, Orchestrator-Workers uses three fixed specialist roles after planning. Evaluator-Optimizer makes one review-and-improve pass; a repeated feedback loop can be added later as an advanced extension.

The Augmented LLM's capabilities and design follow the foundational pattern in Anthropic's [Building effective agents](https://www.anthropic.com/research/building-effective-agents): retrieval, tools, and memory, implemented as explicit local Python functions.

## Files

- `agentic_workflows.py` — one menu-driven program with six examples.
- `knowledge_base.md` — local notes used by retrieval.
- `Augmented-LLM-Guide.md` — simple explanation and practice prompts for option 6.
- `README.md` — installation, run steps, and simple explanations.
- `requirements.txt` — confirms that there are no third-party Python packages.

