from typing import Union
from app.config import settings

def get_llm_client(temperature: float = None):
    """
    Returns an initialized LangChain Chat client (ChatOpenAI or ChatGoogleGenerativeAI)
    configured based on settings.LLM_PROVIDER.
    """
    temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
    provider = settings.LLM_PROVIDER.lower()

    if provider in ("groq", "qroq"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.GROQ_MODEL,
            temperature=temp,
            api_key=settings.GROQ_API_KEY or "dummy-key-for-init",
            base_url="https://api.groq.com/openai/v1",
            timeout=settings.REQUEST_TIMEOUT_SECONDS,
            max_retries=0,
        )

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=temp,
            api_key=settings.OPENAI_API_KEY or "dummy-key-for-init",
            timeout=settings.REQUEST_TIMEOUT_SECONDS,
            max_retries=0,
        )

    # Gemini (Google) with automatic tiered fallback (3.8 -> 3.7 -> 3.5)
    from langchain_google_genai import ChatGoogleGenerativeAI
    api_key = settings.GOOGLE_API_KEY or "dummy-key-for-init"
    primary_model = settings.GEMINI_MODEL

    primary = ChatGoogleGenerativeAI(
        model=primary_model,
        temperature=temp,
        google_api_key=api_key,
        timeout=settings.REQUEST_TIMEOUT_SECONDS,
        max_retries=0,
    )

    gemini_hierarchy = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash"]
    fallback_models = []
    if primary_model in gemini_hierarchy:
        idx = gemini_hierarchy.index(primary_model)
        for fb_model in gemini_hierarchy[idx + 1:]:
            fallback_models.append(
                ChatGoogleGenerativeAI(
                    model=fb_model,
                    temperature=temp,
                    google_api_key=api_key,
                    timeout=settings.REQUEST_TIMEOUT_SECONDS,
                    max_retries=0,
                )
            )

    if fallback_models:
        return primary.with_fallbacks(fallback_models)
    return primary

def get_structured_llm(schema, temperature: float = None):
    """
    Returns a structured-output runnable for the active provider.
    For Groq, uses strict=False and automatically falls back from GROQ_MODEL
    (e.g. openai/gpt-oss-120b) to openai/gpt-oss-20b on rate limits/errors.
    """
    temp = temperature if temperature is not None else settings.LLM_TEMPERATURE
    provider = settings.LLM_PROVIDER.lower()

    if provider in ("groq", "qroq"):
        from langchain_openai import ChatOpenAI
        api_key = settings.GROQ_API_KEY or "dummy-key-for-init"
        primary_model = settings.GROQ_MODEL
        groq_models = [primary_model]
        if primary_model != "openai/gpt-oss-20b":
            groq_models.append("openai/gpt-oss-20b")

        runnables = [
            ChatOpenAI(
                model=m,
                temperature=temp,
                api_key=api_key,
                base_url="https://api.groq.com/openai/v1",
                timeout=settings.REQUEST_TIMEOUT_SECONDS,
                max_retries=0,
            ).with_structured_output(schema, strict=False)
            for m in groq_models
        ]
        return runnables[0].with_fallbacks(runnables[1:]) if len(runnables) > 1 else runnables[0]

    llm = get_llm_client(temperature=temp)
    if provider == "openai":
        return llm.with_structured_output(schema, strict=False)
    return llm.with_structured_output(schema)

def get_active_model_name() -> str:
    """Returns the model name for the active provider."""
    return settings.get_active_model_name()

def get_active_provider_name() -> str:
    """Returns the provider name ('groq', 'google', or 'openai')."""
    provider = settings.LLM_PROVIDER.lower()
    if provider in ("groq", "qroq"):
        return "groq"
    elif provider == "gemini":
        return "google"
    return "openai"

