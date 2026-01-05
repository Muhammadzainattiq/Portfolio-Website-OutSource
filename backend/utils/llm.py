from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
import os

# def get_llm_instance(
#     temperature: float = 0.7,
#     max_tokens: int = 2000,
#     model: str = "deepseek-r1-distill-llama-70b",
#     **kwargs
# ):
#     """
#     Initialize and return a LangChain Groq chat model instance,
#     allowing temperature, max_tokens, model, and other parameters to be set.

#     Args:
#         temperature (float, optional): Sampling temperature for the model. Defaults to 0.7.
#         max_tokens (int, optional): Maximum tokens to generate. Defaults to None.
#         model (str, optional): Groq model name. Defaults to "deepseek-r1-distill-llama-70b".
#         **kwargs: Additional optional parameters to pass to the model constructor.

#     Returns:
#         An instance of the Groq chat model.
#     """
#     # Ensure GROQ_API_KEY is set in environment variables before calling this function
#     llm = ChatGroq(
#         model=model,
#         temperature=temperature,
#         max_tokens=max_tokens,
#         **kwargs
#     )
#     return llm


def get_llm_instance(
    temperature: float = 0.7,
    max_tokens: int = 2000,
    model: str = "gpt-4o-mini",
    **kwargs
):
    """
    Initialize and return a LangChain OpenAI chat model instance,
    allowing temperature, max_tokens, model, and other parameters to be set.

    Args:
        temperature (float, optional): Sampling temperature for the model. Defaults to 0.7.
        max_tokens (int, optional): Maximum tokens to generate. Defaults to None.
        model (str, optional): OpenAI model name. Defaults to "gpt-4o-mini".
        **kwargs: Additional optional parameters to pass to the model constructor.

    Returns:
        An instance of the OpenAI chat model.
    """
    # Ensure OPENAI_API_KEY is set in environment variables before calling this function
    llm = ChatOpenAI(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        **kwargs
    )
    return llm



def get_llm_instance_with_tools(
    temperature: float = 0.7,
    tools: list = [],
    **kwargs
):
    llm = get_llm_instance(temperature=temperature, **kwargs)
    return llm.bind_tools(tools)
