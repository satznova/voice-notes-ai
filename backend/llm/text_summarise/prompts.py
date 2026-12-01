
TEXT_SUMMARISE_FORMAT = f"""
Summaris me below Text in 1 line.


AI Overview:
Skip LangChain and use a native provider SDK (like the Google Gen AI SDK or OpenAI SDK) directly unless you are building complex, multi-step agentic workflows or need to hot-swap between multiple LLM providers.
While LangChain supports passing multimodal content (such as images and audio) using standardized message blocks, native SDKs handle raw media files, large payloads, and streaming audio with significantly less boilerplate and fewer abstraction bugs

"""

