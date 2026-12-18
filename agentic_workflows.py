"""A beginner-friendly, local Python lab for five workflow patterns plus an augmented LLM.

The program uses Ollama's local HTTP API and the qwen3:0.6b model. It uses
only Python's standard library; no API key or pip package is required.
"""

from __future__ import annotations

import concurrent.futures
import atexit
import ast
import datetime
import json
import os
import operator
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


MODEL = "qwen3:0.6b"
OLLAMA_URL = "http://127.0.0.1:11435"
OLLAMA_EXE = Path(r"D:\Ollama\ollama.exe")
MODEL_FOLDER = Path(r"D:\OllamaModels")
_ollama_started_by_lab: subprocess.Popen | None = None
KNOWLEDGE_FILE = Path(__file__).with_name("knowledge_base.md")


def stop_ollama_started_by_lab() -> None:
    """Close only the hidden Ollama server this program started itself."""
    if _ollama_started_by_lab is not None and _ollama_started_by_lab.poll() is None:
        _ollama_started_by_lab.terminate()


atexit.register(stop_ollama_started_by_lab)


def ollama_environment() -> dict[str, str]:
    """Give Ollama the D: model folder and a private local address."""
    env = os.environ.copy()
    env["OLLAMA_MODELS"] = str(MODEL_FOLDER)
    env["OLLAMA_HOST"] = "127.0.0.1:11435"
    env["OLLAMA_NO_CLOUD"] = "1"
    return env


def api_json(path: str, payload: dict | None = None, timeout: int = 180) -> dict:
    """Send one JSON request to the local Ollama server."""
    url = OLLAMA_URL + path
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"} if data else {},
        method="GET" if data is None else "POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def ensure_local_model() -> None:
    """Start Ollama if needed and make sure the small lab model is available."""
    global _ollama_started_by_lab
    server_process = None
    try:
        tags = api_json("/api/tags", timeout=3)
    except (OSError, urllib.error.URLError, TimeoutError):
        if not OLLAMA_EXE.exists():
            raise RuntimeError(
                f"Ollama was not found at {OLLAMA_EXE}. Install Ollama on D: first."
            )

        print("Starting the local Ollama server...")
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        server_process = subprocess.Popen(
            [str(OLLAMA_EXE), "serve"],
            env=ollama_environment(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        _ollama_started_by_lab = server_process

        for _ in range(30):
            time.sleep(1)
            try:
                tags = api_json("/api/tags", timeout=3)
                break
            except (OSError, urllib.error.URLError, TimeoutError):
                if server_process.poll() is not None:
                    raise RuntimeError("Ollama stopped before its local API was ready.")
        else:
            raise RuntimeError("Ollama did not start. Try starting it from the Start menu.")

    installed = [model.get("name", "") for model in tags.get("models", [])]
    if not any(name == MODEL or name.startswith(MODEL + ":") for name in installed):
        print(f"Downloading {MODEL} into {MODEL_FOLDER} (one-time step)...")
        subprocess.run(
            [str(OLLAMA_EXE), "pull", MODEL],
            env=ollama_environment(),
            check=True,
        )


def ask_model(prompt: str) -> str:
    """Ask the local model for one answer and return its text."""
    result = api_json(
        "/api/generate",
        {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2},
        },
    )
    text = result.get("response", "").strip()
    # Hide optional Qwen reasoning tags if the model includes them.
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    return text or "The model returned an empty answer. Please try again."


def show_step(title: str, answer: str) -> None:
    print(f"\n{title}\n{'-' * len(title)}\n{answer}")


def prompt_chaining(question: str) -> None:
    """Step 1's output becomes Step 2's input."""
    outline = ask_model(
        "Make a short outline for answering the student's question. "
        "List only the three most useful ideas.\n\n"
        f"Student question: {question}"
    )
    show_step("Step 1 — outline", outline)

    answer = ask_model(
        "Use the outline to answer the student's question in simple language. "
        "Include one short example. Return the final answer only.\n\n"
        f"Student question: {question}\n\nOutline from Step 1:\n{outline}"
    )
    show_step("Step 2 — final answer", answer)


def routing(question: str) -> None:
    """Classify a request, then send it to the matching helper instruction."""
    route = ask_model(
        "Classify the student's request into exactly one label: "
        "TECHNICAL, COURSE, or GENERAL.\n"
        "TECHNICAL means software setup or an error. COURSE means an AISEAW "
        "or engineering subject question. GENERAL means anything else.\n"
        "Return only the label.\n\n"
        f"Request: {question}"
    ).upper()

    if "TECHNICAL" in route:
        route = "TECHNICAL"
        helper = "You are a patient technical helper. Give simple troubleshooting steps."
    elif "COURSE" in route:
        route = "COURSE"
        helper = "You are a friendly engineering tutor. Explain the idea simply and give an example."
    else:
        route = "GENERAL"
        helper = "You are a helpful assistant. Answer clearly and ask a short question if needed."

    print(f"\nRouter chose: {route}")
    answer = ask_model(f"{helper}\n\nStudent request: {question}")
    show_step("Reply from the selected route", answer)


def parallelization(question: str) -> None:
    """Run three independent model calls concurrently, then combine them."""
    tasks = {
        "Definition": f"Define this topic in one simple sentence: {question}",
        "Example": f"Give one everyday example that explains this topic: {question}",
        "Practice question": f"Write one short quiz question and answer about: {question}",
    }

    print("\nRunning three independent workers at the same time...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {name: pool.submit(ask_model, task) for name, task in tasks.items()}
        results = {name: job.result() for name, job in jobs.items()}

    for name, result in results.items():
        show_step(name, result)

    final = ask_model(
        "Combine these independent results into a short study card. "
        "Keep the definition, example, and quiz question.\n\n"
        f"Topic: {question}\n"
        f"Definition: {results['Definition']}\n"
        f"Example: {results['Example']}\n"
        f"Practice question: {results['Practice question']}"
    )
    show_step("Combined study card", final)


def orchestrator_workers(question: str) -> None:
    """Plan sub-tasks, give each to a specialist, and combine the work."""
    plan = ask_model(
        "You are the orchestrator. Break the request into three small tasks: "
        "define the topic, give an example, and state one limitation or caution. "
        "Write a concise numbered plan.\n\n"
        f"Request: {question}"
    )
    show_step("Orchestrator's plan", plan)

    worker_prompts = {
        "Definition worker": "Complete the definition task from the plan. Be concise.",
        "Example worker": "Complete the example task from the plan. Use one everyday example.",
        "Caution worker": "Complete the limitation or caution task from the plan. Be concise.",
    }

    print("\nThe orchestrator is assigning the planned tasks to workers...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {
            name: pool.submit(
                ask_model,
                f"{instruction}\n\nOriginal request: {question}\n\nOrchestrator plan:\n{plan}",
            )
            for name, instruction in worker_prompts.items()
        }
        results = {name: job.result() for name, job in jobs.items()}

    for name, result in results.items():
        show_step(name, result)

    final = ask_model(
        "You are the orchestrator again. Combine the worker results into one "
        "clear, short answer. Avoid repetition.\n\n"
        f"Request: {question}\n"
        f"Definition: {results['Definition worker']}\n"
        f"Example: {results['Example worker']}\n"
        f"Caution: {results['Caution worker']}"
    )
    show_step("Orchestrator's final answer", final)


def evaluator_optimizer(question: str) -> None:
    """Draft, evaluate against a rubric, and improve once using feedback."""
    draft = ask_model(
        "Write a short answer for a first-year engineering student. "
        "Use simple words and include one example.\n\n"
        f"Question: {question}"
    )
    show_step("Writer's draft", draft)

    feedback = ask_model(
        "Evaluate the draft using these checks: factual clarity, simple language, "
        "and a relevant example. Give brief, specific feedback. Do not rewrite it.\n\n"
        f"Question: {question}\nDraft:\n{draft}"
    )
    show_step("Evaluator's feedback", feedback)

    improved = ask_model(
        "Improve the original draft using the evaluator's feedback. "
        "Keep it clear and beginner-friendly. Return only the improved answer.\n\n"
        f"Question: {question}\nOriginal draft:\n{draft}\n\n"
        f"Evaluator feedback:\n{feedback}"
    )
    show_step("Optimizer's improved answer", improved)


def retrieve_knowledge(query: str, limit: int = 3) -> list[str]:
    """Return the most relevant paragraphs from the local knowledge file."""
    if not KNOWLEDGE_FILE.exists():
        return []
    paragraphs = [
        item.strip()
        for item in KNOWLEDGE_FILE.read_text(encoding="utf-8").split("\n\n")
        if item.strip()
    ]
    stop_words = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "how", "i", "in", "is", "it", "of", "on", "or", "the", "to", "what",
        "when", "where", "with", "you", "your",
    }
    query_words = {
        word for word in re.findall(r"[a-z0-9]+", query.lower()) if word not in stop_words
    }
    if not query_words:
        return paragraphs[:limit]

    ranked: list[tuple[float, str]] = []
    for paragraph in paragraphs:
        words = set(re.findall(r"[a-z0-9]+", paragraph.lower()))
        overlap = query_words & words
        if overlap:
            score = len(overlap) / (len(query_words) ** 0.5)
            ranked.append((score, paragraph))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [paragraph for _, paragraph in ranked[:limit]]


class SafeCalculator(ast.NodeVisitor):
    """Evaluate basic arithmetic without using Python's unsafe eval()."""

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    def visit_Expression(self, node: ast.Expression):
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numbers are allowed in calculations.")
        return node.value

    def visit_UnaryOp(self, node: ast.UnaryOp):
        value = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return value
        if isinstance(node.op, ast.USub):
            return -value
        raise ValueError("That calculator operation is not allowed.")

    def visit_BinOp(self, node: ast.BinOp):
        operation = self.operations.get(type(node.op))
        if operation is None:
            raise ValueError("That calculator operation is not allowed.")
        left = self.visit(node.left)
        right = self.visit(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 8:
            raise ValueError("For safety, calculator powers are limited to 8.")
        result = operation(left, right)
        if abs(result) > 1_000_000_000_000:
            raise ValueError("That result is too large for this simple calculator.")
        return result

    def generic_visit(self, node):
        raise ValueError("Use only numbers, parentheses, and + - * / // % **.")


def calculate(expression: str) -> str:
    """Run an arithmetic expression through the restricted calculator."""
    if len(expression) > 120:
        raise ValueError("The expression is too long.")
    tree = ast.parse(expression, mode="eval")
    result = SafeCalculator().visit(tree)
    return str(result)


def run_augmented_tool(name: str, tool_input: str) -> str:
    """Run one documented, read-only local tool selected by the model."""
    if name == "search_knowledge":
        matches = retrieve_knowledge(tool_input, limit=4)
        return "\n\n".join(matches) if matches else "No matching paragraphs were found in the local knowledge file."
    if name == "calculator":
        return calculate(tool_input)
    if name == "current_date":
        return datetime.datetime.now().astimezone().strftime("%A, %d %B %Y at %I:%M %p %Z")
    return "Tool not found. Choose search_knowledge, calculator, or current_date."


def augmented_llm(first_question: str) -> None:
    """Answer with retrieval, documented tools, and short-term conversation memory."""
    memory: list[tuple[str, str]] = []
    question = first_question

    while question.strip().lower() not in {"back", "menu", "q"}:
        retrieved = retrieve_knowledge(question, limit=3)
        retrieved_text = "\n\n".join(retrieved) if retrieved else "No matching local notes were found."
        memory_text = "\n".join(
            f"Student: {old_question}\nAssistant: {old_answer}"
            for old_question, old_answer in memory[-4:]
        ) or "No earlier turns in this session."
        tool_trace: list[str] = []
        answer = ""

        for turn in range(3):
            tool_results = "\n".join(tool_trace) or "No tools have been called yet."
            prompt = f"""You are a helpful AISEAW study assistant.
Use the retrieved notes and recent conversation when relevant. Be clear and concise.
You may call one tool at a time. Tools are limited to the local notes, safe arithmetic,
and the current date. Never claim a tool result unless it appears in Tool results.

Available tools (exact names and input rules):
1. search_knowledge — search only the local knowledge_base.md. Input: a short search query.
2. calculator — evaluate arithmetic only. Input: numbers and + - * / // % ** with parentheses.
3. current_date — get the computer's current local date and time. Input: leave empty.

If you need a tool, return exactly one line: TOOL|tool_name|input
Use exactly one of the three tool names above. If you do not need another tool,
return exactly one line: FINAL|your answer
Try to answer within three model turns total; do not ask for unavailable web or file tools.

Retrieved notes:
{retrieved_text}

Recent conversation memory:
{memory_text}

Tool results so far:
{tool_results}

Current question:
{question}
"""
            response = ask_model(prompt).strip()
            first_line = response.splitlines()[0].strip() if response else ""

            if first_line.startswith("TOOL|"):
                parts = first_line.split("|", 2)
                if len(parts) != 3:
                    answer = "I could not read that tool request. Please ask again in a simpler way."
                    break
                tool_name, tool_input = parts[1].strip(), parts[2].strip()
                try:
                    result = run_augmented_tool(tool_name, tool_input)
                except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as error:
                    result = f"Tool error: {error}"
                tool_trace.append(f"{tool_name}({tool_input!r}) returned: {result}")
                print(f"\n[Tool used: {tool_name}]")
                continue

            if first_line.startswith("FINAL|"):
                answer = response.split("|", 1)[1].strip()
            else:
                answer = response
            break

        if not answer and tool_trace:
            answer = ask_model(
                "Answer the user's question using the tool results below. "
                "If the tools do not provide enough information, say so.\n\n"
                f"Question: {question}\nTool results:\n" + "\n".join(tool_trace)
            )
        if not answer:
            answer = "I could not prepare an answer. Please try again."

        show_step("Augmented LLM answer", answer)
        memory.append((question, answer))
        memory[:] = memory[-6:]
        question = input("\nAsk a follow-up (or type BACK for the menu): ").strip()

    if memory:
        print("Session memory cleared when returning to the menu.")


WORKFLOWS = {
    "1": ("Prompt Chaining", prompt_chaining),
    "2": ("Routing", routing),
    "3": ("Parallelization", parallelization),
    "4": ("Orchestrator-Workers", orchestrator_workers),
    "5": ("Evaluator-Optimizer", evaluator_optimizer),
    "6": ("Augmented LLM (retrieval, tools, memory)", augmented_llm),
}


def main() -> int:
    print("AISEAW Agentic Workflows — Python Lab")
    print(f"Local model: {MODEL} (Ollama; model files on D:)\n")
    try:
        ensure_local_model()
    except (RuntimeError, OSError, subprocess.CalledProcessError, urllib.error.URLError) as error:
        print(f"\nCould not prepare the local model: {error}")
        return 1

    while True:
        print("\nChoose a workflow:")
        for key, (name, _) in WORKFLOWS.items():
            print(f"  {key}. {name}")
        print("  Q. Quit")
        choice = input("Enter 1–6 or Q: ").strip().upper()
        if choice == "Q":
            print("Goodbye.")
            return 0
        selected = WORKFLOWS.get(choice)
        if not selected:
            print("Please enter a number from 1 to 6, or Q.")
            continue
        question = input("\nEnter a topic or question: ").strip()
        if not question:
            print("Please enter a question before choosing a workflow.")
            continue
        print(f"\n=== {selected[0]} ===")
        try:
            selected[1](question)
        except (OSError, urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            print(f"\nThe local model request failed: {error}")
            print("Check that Ollama is running, then choose the workflow again.")


if __name__ == "__main__":
    raise SystemExit(main())
