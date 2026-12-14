
import asyncio
from langchain_ollama import ChatOllama

async def main():
    llm = ChatOllama(
        model="qwen2.5:3b",
        base_url="http://localhost:11434",
        temperature=0
    )

    print("Sending request to Ollama...", flush=True)

    response = await llm.ainvoke(
        "Reply with exactly: SHOPPING AGENT READY"
    )

    print("Response:", response.content, flush=True)

if __name__ == "__main__":
    asyncio.run(main())
