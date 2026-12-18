# Augmented LLM: retrieval, tools, and memory

The sixth menu option demonstrates the augmented LLM building block described in Anthropic's article. It adds retrieval, tools, and memory to the same local Qwen model used by the five workflow examples.

```text
Question → retrieve matching local notes → model decides whether to call a tool
                                       → answer using tool result + recent turns
```

## Capabilities

- **Retrieval:** searches `knowledge_base.md` for paragraphs related to the question.
- **Tools:** the model can choose a safe calculator, the local notes search, or a current date/time lookup. Tool calls and results are shown in the terminal.
- **Memory:** the assistant remembers up to six recent question-and-answer pairs while you stay in the Augmented LLM option. This session memory is not saved to disk and clears when you return to the menu.
- **Bounded tool use:** the model may request up to three tool calls for one question. The calculator accepts arithmetic only, and the notes search does not access the internet.

## How it connects to the article

- **Augmented LLM:** the model receives relevant retrieved notes, can request a documented tool, and sees recent conversation turns.
- **Retrieval:** matching paragraphs come from the local `knowledge_base.md`; this is a small teaching example, not a production vector database.
- **Tools:** the model may select a calculator, local notes search, or computer date/time lookup. Each tool has a clear input boundary and returns a visible result.
- **Memory:** recent turns are included as context for follow-up questions, then cleared when you leave this menu option.
- **Agentic control:** the model can choose a tool based on the question, but its loop is capped at three model turns. That is a small, bounded tool-using agent example.
- **Workflow vs. agent:** the other five menu options follow predefined paths; this option lets the model decide whether a tool is needed. The program combines these patterns as small, understandable building blocks.
- **Keep it simple and observable:** tool calls and results are printed, and the code only exposes local, documented functions. These choices make it easier to explain and debug.

## Try it

1. Run `py -3 agentic_workflows.py`.
2. Choose **6. Augmented LLM (retrieval, tools, memory)**.
3. Ask `What is parallelization in agentic AI?` to use retrieval.
4. Ask `What is 48 * 17?` to try the calculator.
5. Ask `What did I ask you about just before this?` to try conversation memory.
6. Ask `What is today's date?` to try the date tool.
7. Ask `Explain prompt chaining in two sentences, then give one example.` to check whether retrieval provides relevant notes.
8. Type `BACK` to return to the workflow menu.

The implementation follows the article's advice to start with the simplest useful design, keep tool interfaces clear, show tool results, and limit the agent loop. Try changing the system instruction in `agentic_workflows.py` near `def augmented_llm` and compare the same questions before and after. The tool interface is local and documented in that file.

Reference: [Anthropic, “Building effective agents”](https://www.anthropic.com/research/building-effective-agents)


