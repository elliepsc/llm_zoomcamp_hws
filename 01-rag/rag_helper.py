"""
rag_helper.py — classe RAGBase réutilisable tout au long du cours.

Compatible avec l'API chat.completions (Groq, OpenAI, Gemini, Ollama…)
et l'API responses (OpenAI uniquement).

Usage :
    from rag_helper import RAGBase
    assistant = RAGBase(index=index, llm_client=client)
    answer = assistant.rag("ma question")
"""

from dataclasses import dataclass


INSTRUCTIONS = """
You're a course teaching assistant.
Answer the QUESTION based on the CONTEXT from the FAQ database.
Use only the facts from the CONTEXT when answering the QUESTION.
""".strip()

PROMPT_TEMPLATE = """
QUESTION: {question}

CONTEXT:
{context}
""".strip()


@dataclass
class RAGResult:
    answer: str
    input_tokens: int
    output_tokens: int


class RAGBase:
    def __init__(
        self,
        index,
        llm_client,
        instructions=INSTRUCTIONS,
        prompt_template=PROMPT_TEMPLATE,
        course="llm-zoomcamp",
        model="llama-3.3-70b-versatile",
        use_responses_api=False,
    ):
        self.index = index
        self.llm_client = llm_client
        self.instructions = instructions
        self.prompt_template = prompt_template
        self.course = course
        self.model = model
        self.use_responses_api = use_responses_api

    # ── Recherche ─────────────────────────────────────────────────────────────

    def search(self, query, num_results=5):
        boost_dict = {"question": 3.0, "section": 0.5}
        filter_dict = {"course": self.course}
        return self.index.search(
            query,
            num_results=num_results,
            boost_dict=boost_dict,
            filter_dict=filter_dict,
        )

    # ── Prompt ────────────────────────────────────────────────────────────────

    def build_context(self, search_results):
        lines = []
        for doc in search_results:
            lines.append(doc.get("section", doc.get("filename", "")))
            lines.append("Q: " + doc.get("question", ""))
            lines.append("A: " + doc.get("answer", doc.get("content", "")))
            lines.append("")
        return "\n".join(lines).strip()

    def build_prompt(self, query, search_results):
        context = self.build_context(search_results)
        return self.prompt_template.format(question=query, context=context)

    # ── LLM ───────────────────────────────────────────────────────────────────

    def llm(self, prompt) -> RAGResult:
        messages = [
            {"role": "system", "content": self.instructions},
            {"role": "user", "content": prompt},
        ]

        if self.use_responses_api:
            # OpenAI Responses API (OpenAI uniquement)
            messages[0]["role"] = "developer"
            response = self.llm_client.responses.create(
                model=self.model,
                input=messages,
            )
            return RAGResult(
                answer=response.output_text,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
            )
        else:
            # Chat Completions API (Groq, OpenAI, Gemini, Ollama…)
            response = self.llm_client.chat.completions.create(
                model=self.model,
                messages=messages,
            )
            return RAGResult(
                answer=response.choices[0].message.content,
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens,
            )

    # ── Pipeline RAG ──────────────────────────────────────────────────────────

    def rag(self, query) -> RAGResult:
        search_results = self.search(query)
        prompt = self.build_prompt(query, search_results)
        return self.llm(prompt)
