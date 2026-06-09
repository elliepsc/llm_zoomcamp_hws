"""
Homework 1: Agentic RAG - LLM Zoomcamp 2026
Run this script in your project directory with: uv run python hw1_agentic_rag.py
Or convert to Jupyter: copy each section into a notebook cell.

Requirements:
  uv add minsearch gitsource toyaikit openai python-dotenv
"""

# ─── Setup ────────────────────────────────────────────────────────────────────

from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
openai_client = OpenAI()

# ─── Preparation: Fetch lesson pages ──────────────────────────────────────────

from gitsource import GithubRepositoryDataReader

reader = GithubRepositoryDataReader(
    repo_owner="DataTalksClub",
    repo_name="llm-zoomcamp",
    commit_id="8c1834d",
    allowed_extensions={"md"},
    filename_filter=lambda path: "/lessons/" in path,
)

files = reader.read()

documents = []
for file in files:
    doc = file.parse()
    documents.append(doc)

# ─── Q1: How many lesson pages? ───────────────────────────────────────────────

print(f"\n=== Q1 ===")
print(f"Number of lesson pages: {len(documents)}")

# ─── Q2: Index with minsearch and search ──────────────────────────────────────

from minsearch import Index

index = Index(
    text_fields=["content"],
    keyword_fields=["filename"]
)
index.fit(documents)

query = "How does the agentic loop keep calling the model until it stops?"

results = index.search(query, num_results=5)

print(f"\n=== Q2 ===")
print(f"First result filename: {results[0]['filename']}")
print("All result filenames:")
for r in results:
    print(f"  {r['filename']}")

# ─── Q3: RAG with full documents ──────────────────────────────────────────────

INSTRUCTIONS = """
You're a course teaching assistant.
Answer the QUESTION based on the CONTEXT from the course lessons.
Use only the facts from the CONTEXT when answering the QUESTION.
""".strip()

PROMPT_TEMPLATE = """
QUESTION: {question}

CONTEXT:
{context}
""".strip()


def build_context(search_results):
    lines = []
    for doc in search_results:
        lines.append(f"File: {doc['filename']}")
        lines.append(doc["content"])
        lines.append("")
    return "\n".join(lines).strip()


def build_prompt(question, search_results):
    context = build_context(search_results)
    return PROMPT_TEMPLATE.format(question=question, context=context)


def llm_with_usage(instructions, user_prompt, model="gpt-4o-mini"):
    message_history = [
        {"role": "developer", "content": instructions},
        {"role": "user", "content": user_prompt},
    ]
    response = openai_client.responses.create(
        model=model,
        input=message_history,
    )
    return response.output_text, response.usage


def rag_with_usage(query, index, model="gpt-4o-mini"):
    search_results = index.search(query, num_results=5)
    prompt = build_prompt(query, search_results)
    answer, usage = llm_with_usage(INSTRUCTIONS, prompt, model=model)
    return answer, usage


print(f"\n=== Q3 ===")
answer_q3, usage_q3 = rag_with_usage(query, index)
print(f"Answer: {answer_q3[:200]}...")
print(f"Input tokens (full docs): {usage_q3.input_tokens}")

# ─── Q4: Chunking ─────────────────────────────────────────────────────────────

from gitsource import chunk_documents

chunks = chunk_documents(documents, size=2000, step=1000)

print(f"\n=== Q4 ===")
print(f"Number of chunks: {len(chunks)}")

# ─── Q5: RAG with chunking ────────────────────────────────────────────────────

chunk_index = Index(
    text_fields=["content"],
    keyword_fields=["filename"]
)
chunk_index.fit(chunks)

print(f"\n=== Q5 ===")
answer_q5, usage_q5 = rag_with_usage(query, chunk_index)
print(f"Answer: {answer_q5[:200]}...")
print(f"Input tokens (chunks):    {usage_q5.input_tokens}")
print(f"Input tokens (full docs): {usage_q3.input_tokens}")
ratio = usage_q3.input_tokens / usage_q5.input_tokens
print(f"Ratio (full/chunked): {ratio:.1f}x")

# ─── Q6: Agent with search tool ───────────────────────────────────────────────

from toyaikit.llm import OpenAIClient
from toyaikit.tools import Tools
from toyaikit.chat.runners import OpenAIResponsesRunner, DisplayingRunnerCallback
from toyaikit.chat import IPythonChatInterface

search_call_count = 0


def search(query: str) -> list[dict]:
    """
    Search the course lesson pages for content matching the given query.
    """
    global search_call_count
    search_call_count += 1
    print(f"  [search call #{search_call_count}] query: {query}")
    return chunk_index.search(query, num_results=5)


agent_instructions = """
You're a course teaching assistant. Answer the student's question using the search tool.
Make multiple searches with different keywords before answering.
""".strip()

agent_tools = Tools()
agent_tools.add_tool(search)

runner = OpenAIResponsesRunner(
    tools=agent_tools,
    developer_prompt=agent_instructions,
    llm_client=OpenAIClient(model="gpt-4o-mini"),
)

agent_question = "How does the agentic loop work, and how is it different from plain RAG?"

print(f"\n=== Q6 ===")
print(f"Question: {agent_question}")
result = runner.loop(prompt=agent_question)

print(f"\nTotal search calls: {search_call_count}")
print(f"Cost: ${result.cost:.6f}")
print(f"\nAnswer:\n{result.all_messages[-1].content[0].text if hasattr(result.all_messages[-1], 'content') else 'see result'}")

# ─── Summary ──────────────────────────────────────────────────────────────────

print("\n" + "="*50)
print("HOMEWORK ANSWERS SUMMARY")
print("="*50)
print(f"Q1 - Lesson pages:        {len(documents)}")
print(f"Q2 - First result:        {results[0]['filename']}")
print(f"Q3 - Input tokens (RAG):  {usage_q3.input_tokens}")
print(f"Q4 - Chunk count:         {len(chunks)}")
print(f"Q5 - Token ratio:         {ratio:.1f}x fewer with chunking")
print(f"Q6 - Search calls:        {search_call_count}")
