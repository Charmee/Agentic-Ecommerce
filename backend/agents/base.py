"""
Base agent class and LLM factory.

Provides a unified interface for tool-calling agents that works with
both OpenAI and Anthropic backends.
"""

from __future__ import annotations

from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool

from backend.config import settings


def build_llm(temperature: float = 0.1) -> BaseChatModel:
    """Return a configured LLM client based on settings.LLM_PROVIDER."""
    if settings.LLM_PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=settings.ANTHROPIC_MODEL,
            api_key=settings.ANTHROPIC_API_KEY,
            temperature=temperature,
            max_tokens=4096,
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature,
            max_tokens=4096,
        )


class AgentBase:
    """
    Thin wrapper around an LLM with bound tools.

    Handles:
      - Tool binding
      - Message history management
      - Tool call execution loop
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
        self._tool_map: dict[str, BaseTool] = {t.name: t for t in tools}
        self.llm_with_tools = llm.bind_tools(tools)

    async def invoke(
        self,
        messages: list[BaseMessage],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Run the agent on a list of messages.

        Args:
            messages:     Conversation history (HumanMessage / AIMessage)
            user_context: Optional dict with user_id, preferences, etc.

        Returns:
            {
                "response":  str – final text response,
                "messages":  updated list of BaseMessage objects,
                "tool_calls": list of tool calls made,
            }
        """
        ctx_suffix = ""
        if user_context:
            uid = user_context.get("user_id")
            prefs = user_context.get("preferences", {})
            ctx_suffix = (
                f"\n\n[User context: user_id={uid}, preferences={prefs}]"
            )

        sys_msg = SystemMessage(content=self.system_prompt + ctx_suffix)
        full_history = [sys_msg] + messages

        tool_calls_made = []
        max_iterations = 10  # guard against infinite loops

        for _ in range(max_iterations):
            response: AIMessage = await self.llm_with_tools.ainvoke(full_history)
            full_history.append(response)

            if not response.tool_calls:
                # Final text response
                return {
                    "response": response.content,
                    "messages": full_history[1:],  # strip system msg
                    "tool_calls": tool_calls_made,
                }

            # Execute each tool call
            for tc in response.tool_calls:
                tool_name = tc["name"]
                tool_args = tc["args"]
                tool_calls_made.append({"tool": tool_name, "args": tool_args})

                tool = self._tool_map.get(tool_name)
                if tool is None:
                    tool_result = f"Error: unknown tool '{tool_name}'"
                else:
                    try:
                        tool_result = await tool.ainvoke(tool_args)
                    except Exception as exc:
                        tool_result = f"Error executing {tool_name}: {exc}"

                from langchain_core.messages import ToolMessage
                full_history.append(
                    ToolMessage(
                        content=str(tool_result),
                        tool_call_id=tc["id"],
                    )
                )

        # Fallback if loop exhausted
        return {
            "response": "I'm having trouble completing this request. Please try again.",
            "messages": full_history[1:],
            "tool_calls": tool_calls_made,
        }


def create_agent(name: str, tools: list[BaseTool], system_prompt: str) -> AgentBase:
    """Generic factory: create a configured agent with the given tools and prompt."""
    return AgentBase(llm=build_llm(), tools=tools, system_prompt=system_prompt, name=name)
