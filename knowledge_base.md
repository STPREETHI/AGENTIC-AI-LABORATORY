# Local Study Notes

Agentic AI means using a language model with tools or steps that help it complete a task. A workflow follows a planned path; an agent can choose actions based on the request and results.

Prompt chaining sends one model step's result to the next step. It works well when a task has clear stages, such as making an outline and then writing an explanation.

Routing classifies a question and sends it to a matching specialist prompt or tool. A technical setup problem may go to technical help; a course question may go to a tutor.

Parallelization runs independent tasks at the same time and combines their results. Sectioning assigns different subtasks; voting asks several model calls for independent answers or reviews.

Orchestrator-workers use a central planner to break a request into smaller tasks, send them to specialist workers, and combine their results. The planner can decide the task breakdown based on each request.

Evaluator-optimizer uses one model call to draft an answer and another to critique it against clear criteria. The writer then improves the draft using that feedback. A retry limit helps control repeated loops.

An augmented LLM is a language model equipped with capabilities such as retrieval, tools, and memory. Retrieval finds relevant information from a knowledge source. Tools let the model obtain results by calling well-described functions. Memory provides useful information from earlier turns in the conversation.

Keep tool descriptions and input rules clear. A calculator should accept only arithmetic. A local notes search should search only the provided notes. A date tool should return the computer's local date and time.

Choose the simplest design that solves the task. More model calls may improve a response, but they add time and can add errors. Make tool results visible, limit repeated actions, and verify important answers.

For this lab's study helper, the local notes cover the five patterns, and a short in-memory history helps answer follow-up questions. That memory is cleared when you return to the menu or close the program.
