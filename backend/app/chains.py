from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import settings

PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", "Summarize the voice note into concise bullet points and list action items."),
        ("human", "{text}"),
    ]
)


async def summarize(text: str) -> str:
    if not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY is not configured")
    llm = ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )
    return await (PROMPT | llm | StrOutputParser()).ainvoke({"text": text})
