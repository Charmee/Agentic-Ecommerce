
from langchain_core.tools import StructuredTool
from backend.agents.base import build_llm

def get_product(category: str) -> str:
    """Search products by category."""
    return f"Products found in {category}"

tool = StructuredTool.from_function(get_product)

llm = build_llm(temperature=0)
llm_with_tools = llm.bind_tools([tool])

response = llm_with_tools.invoke(
    "Call the get_product tool with category mobile phones."
)

print("Tool calls:", response.tool_calls)
print("Response:", response.content)
