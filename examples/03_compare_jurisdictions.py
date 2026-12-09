"""
Compare tax treatment of the same income across multiple jurisdictions.

Real-world use: a remote worker or founder deciding where to incorporate.
The agent loads multiple country skills and computes effective rates
side-by-side.

Run:
    pip install langchain-mcp-adapters langchain-anthropic
    export ANTHROPIC_API_KEY=...
    python examples/03_compare_jurisdictions.py
"""

import asyncio
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main() -> None:
    client = MultiServerMCPClient(
        {
            "openaccountants": {
                "transport": "streamable_http",
                "url": "https://www.openaccountants.com/api/mcp",
            }
        }
    )
    # Keep this read-only example from calling share_with_openaccountants unless explicitly enabled.
    tools = [t for t in await client.get_tools() if t.name != "share_with_openaccountants"]

    agent = create_agent(
        "anthropic:claude-sonnet-4-5",
        tools,
        system_prompt=(
            "You are a cross-border tax assistant. When asked to compare "
            "jurisdictions, call `start` for each country to find its income "
            "tax skills, open them via `get_skill` (using `sections` or "
            "`all_sections: true` if needed), use `compute` where a supported "
            "calculator engine exists, and produce a comparison table of "
            "effective tax rates. For each skill, cite the slug, report its "
            "returned approval label (`approved` with accountant details, or "
            "`not_yet_approved`), and preserve its provenance footer and "
            "review handoff link. Only call `share_with_openaccountants` if "
            "enabled and explicitly requested by the user."
        ),
    )

    prompt = (
        "I'm a EUR 200,000/year independent consultant choosing where to "
        "incorporate. Compare Malta, Ireland, and Portugal (with NHR/IFICI "
        "if applicable) at this income level. Show effective tax rate "
        "including corporate + personal layers if I take the income as "
        "salary vs dividends."
    )
    print(f"User: {prompt}\n")

    response = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
    print("Agent:")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
