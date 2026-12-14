
"""
Base agent class and LLM factory.

Provides a unified interface for tool-calling agents
supporting OpenAI, Anthropic and Ollama.
"""

from __future__ import annotations

import time
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import BaseTool

from backend.config import settings


def build_llm(temperature: float = 0.1) -> BaseChatModel:
    """Return a configured LLM based on LLM_PROVIDER."""

    provider = settings.LLM_PROVIDER.strip().lower()

    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.LLM_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=temperature,
            num_predict=256,
            validate_model_on_init=False,
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature,
            max_tokens=1024,
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.ANTHROPIC_MODEL,
            api_key=settings.ANTHROPIC_API_KEY,
            temperature=temperature,
            max_tokens=1024,
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            "Choose ollama, openai or anthropic."
        )


class AgentBase:
    """
    Thin wrapper around an LLM with bound tools.

    Handles:
      - Tool binding
      - Message history management
      - Tool call execution loop
      - Execution timing and diagnostic logging
    """

    def __init__(
        self,
        llm: BaseChatModel,
        tools: list[BaseTool],
        system_prompt: str,
        name: str = "agent",
    ) -> None:
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools

        self._tool_map: dict[str, BaseTool] = {
            t.name: t for t in tools
        }

        self.llm_with_tools = llm.bind_tools(tools)

    async def invoke(
        self,
        messages: list[BaseMessage],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:

        total_start = time.perf_counter()

        print(
            f"[{self.name}] Agent started",
            flush=True,
        )

        ctx_suffix = ""

        if user_context:
            uid = user_context.get("user_id")
            prefs = user_context.get("preferences", {})

            ctx_suffix = (
                f"\n\n[User context: user_id={uid}, "
                f"preferences={prefs}]"
            )

        sys_msg = SystemMessage(
            content=self.system_prompt + ctx_suffix
        )

        full_history = [sys_msg] + messages
        tool_calls_made = []

        max_iterations = 5

        for iteration in range(max_iterations):

            print(
                f"[{self.name}] LLM call "
                f"{iteration + 1}/{max_iterations} started",
                flush=True,
            )

            llm_start = time.perf_counter()

            try:
                response: AIMessage = (
                    await self.llm_with_tools.ainvoke(full_history)
                )

            except Exception as exc:
                print(
                    f"[{self.name}] LLM call failed: {exc}",
                    flush=True,
                )
                raise

            llm_elapsed = time.perf_counter() - llm_start

            print(
                f"[{self.name}] LLM call "
                f"{iteration + 1} completed in "
                f"{llm_elapsed:.2f}s",
                flush=True,
            )

            full_history.append(response)

            if not response.tool_calls:

                total_elapsed = time.perf_counter() - total_start

                print(
                    f"[{self.name}] Agent completed in "
                    f"{total_elapsed:.2f}s",
                    flush=True,
                )

                return {
                    "response": response.content,
                    "messages": full_history[1:],
                    "tool_calls": tool_calls_made,
                }

            for tc in response.tool_calls:

                tool_name = tc["name"]
                tool_args = tc["args"]

                print(
                    f"[{self.name}] Executing tool: "
                    f"{tool_name}",
                    flush=True,
                )

                tool_start = time.perf_counter()

                tool_calls_made.append({
                    "tool": tool_name,
                    "args": tool_args,
                })

                tool = self._tool_map.get(tool_name)

                if tool is None:

                    tool_result = (
                        f"Error: unknown tool '{tool_name}'"
                    )

                else:

                    try:
                        tool_result = await tool.ainvoke(tool_args)

                    except Exception as exc:
                        tool_result = (
                            f"Error executing {tool_name}: {exc}"
                        )

                tool_elapsed = time.perf_counter() - tool_start

                print(
                    f"[{self.name}] Tool {tool_name} "
                    f"completed in {tool_elapsed:.2f}s",
                    flush=True,
                )

                full_history.append(
                    ToolMessage(
                        content=str(tool_result),
                        tool_call_id=tc["id"],
                    )
                )

        total_elapsed = time.perf_counter() - total_start

        print(
            f"[{self.name}] Maximum iterations reached "
            f"after {total_elapsed:.2f}s",
            flush=True,
        )

        return {
            "response": (
                "I'm having trouble completing this request. "
                "Please try again."
            ),
            "messages": full_history[1:],
            "tool_calls": tool_calls_made,
        }


def create_agent(
    name: str,
    tools: list[BaseTool],
    system_prompt: str,
) -> AgentBase:
    """Create an agent using the configured LLM."""

    return AgentBase(
        llm=build_llm(),
        tools=tools,
        system_prompt=system_prompt,
        name=name,
    )
