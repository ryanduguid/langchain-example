# LangChain + OpenAccountants

Working examples of using [LangChain](https://github.com/langchain-ai/langchain) with the [OpenAccountants MCP server](https://www.openaccountants.com/api/mcp) to load tax skills for an agent.

Skills include accountant-reviewed versions and source-cited drafts. Check the [current catalogue](https://www.openaccountants.com/skills) and [review method](https://www.openaccountants.com/review-method) for each skill's review status, reviewer, version and review date. Authorship or a jurisdiction lead's name does not establish professional review of every skill version.

## Why

When your LangChain agent needs tax rules, it can load a jurisdiction-specific skill and cite its sources. Professional review varies by skill and version; preserve that distinction in the agent's answer.

| | Without OpenAccountants | With OpenAccountants |
|---|---|---|
| Tax computation | LLM guess from training data | Skill with sources and published review status |
| Auditability | None; model output is opaque | Check each skill's sources, version and review record |
| Jurisdictional coverage | "I think Malta uses…" | See the [current catalogue](https://www.openaccountants.com/skills) for available skills |
| Updates | Whenever training data refreshes | Annual rates JSON refreshed every December |
| Source code | N/A | [Source repository](https://github.com/openaccountants/openaccountants); [mixed licensing](https://github.com/openaccountants/openaccountants/blob/main/LICENSING.md) |

## Install

```bash
pip install langchain-mcp-adapters langchain-anthropic
```

The hosted MCP server allows limited guest use without an API key, then asks for a free OpenAccountants sign-in (OAuth 2.0, per the [server card](https://www.openaccountants.com/.well-known/mcp/server-card.json)).

## Minimal example

```python
import asyncio
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    client = MultiServerMCPClient({
        "openaccountants": {
            "transport": "streamable_http",
            "url": "https://www.openaccountants.com/api/mcp",
        }
    })
    tools = [t for t in await client.get_tools() if t.name != "share_with_openaccountants"]
    agent = create_agent("anthropic:claude-sonnet-4-5", tools)

    response = await agent.ainvoke({
        "messages": "I'm a Maltese freelancer earning EUR 45,000 from foreign clients. What VAT obligations do I have?"
    })
    print(response["messages"][-1].content)

asyncio.run(main())
```

The agent calls `start({intent: 'VAT', jurisdiction: 'MT'})` to find relevant skills, then `get_skill({slug: 'malta-vat-return'})` (using `sections` or `all_sections: true` if extra sections are needed) to load the skill. Report its returned approval label (`approved` with accountant details, or `not_yet_approved`) before explaining Article 10 vs Article 11, the EUR 35,000 threshold, EU reverse charge and the handoff for review.

## What's in this repo

- `examples/01_minimal.py` — Malta VAT walkthrough (above)
- `examples/02_classify_transactions.py` — Classify German bank statement transactions for VAT + bookkeeping
- `examples/03_compare_jurisdictions.py` — Cross-border tax comparison (MT vs IE vs PT for EUR 200k consulting income)
- `notebooks/openaccountants_tax_agent.ipynb` — Interactive notebook version of the minimal example

## The 6 hosted MCP tools

| Tool | Purpose |
|---|---|
| `start` | **Front door.** Pass `intent` (plus optional `jurisdiction`, `acting_as`, `reason`, `taxpayer_type`) to get skills to open with `get_skill`, or a menu of every skill for that place. Empty `intent` lists topics and jurisdiction codes; also answers coverage, library review status and plans. Call this first. |
| `get_skill` | Open a skill by `slug` from `start`. Returns the method, approval label (`approved` with accountant details or `not_yet_approved`), `section_index` and provenance footer. Call again with `sections` (array of integer index numbers) or `all_sections: true` for parts not inlined. |
| `get_deadlines` | Filing and payment deadlines and recurring filing rhythms for a country or US state (`jurisdiction`, `horizon_days`). |
| `validate_vat_number` | Live VIES check for EU 27 + `XI` (Northern Ireland; use `EL` for Greece). |
| `compute` | Compute tax figures with tested calculators for supported `engine` values using only user-supplied `facts` and `tax_year`. |
| `share_with_openaccountants` | Only when the user asks. Send an anonymised `note` (no PII), or set `request_review: true` (with `working_paper`, `jurisdiction`, `scenario`, `contact_email`) to request paid accountant review (call is free; work is paid with fee agreed first). |

The first 5 tools are read-only or deterministic calculators; `share_with_openaccountants` sends user-requested notes or review requests only when asked. See the [server card](https://www.openaccountants.com/.well-known/mcp/server-card.json) for current rate limits and auth details.

## Jurisdictions

Deep packs exist for: **Malta · UK · Germany · Italy · France · Spain · Portugal · Ireland · Netherlands · US federal + 24 deep state packs (CA, NY, TX, FL, IL, OH, PA, MA, NJ, NC, MI, OR, WA, NH, DE, VA, GA, AZ, CO, NV, MN, MO, MD…) · Canada federal + provincial · India · Indonesia · China (简体中文) · Pakistan · Brazil (PT-BR) · Saudi Arabia · South Africa · Nigeria · Kenya** — plus cross-border matrices (PTE elections, sales-tax nexus, FATCA/FBAR, GILTI/FDII/BEAT, etc.).

Every other UN member state has at least foundational coverage.

## Important — disclaimer

These skills produce **working papers, not filed returns**. Preserve each fetched skill's approval label (`approved` with accountant details, or `not_yet_approved`), provenance footer and review handoff. Attribute professional review only when the fetched record shows `approved` with accountant details. No client–accountant relationship is created by reading or applying these skills — that requires a formal engagement letter signed by both you and a qualified accountant.

## Licence

MIT for this repository. Skill content has separate terms from this wrapper. The source repository's [licensing document](https://github.com/openaccountants/openaccountants/blob/main/LICENSING.md) describes the source-available Open Accountants Skills License, commercial options, third-party copyleft exceptions and prior AGPL releases. Check the terms for the skill version you use.

## Links

- **Website**: [openaccountants.com](https://www.openaccountants.com)
- **Skills source**: [github.com/openaccountants/openaccountants](https://github.com/openaccountants/openaccountants)
- **MCP server**: `https://www.openaccountants.com/api/mcp`
- **Verified accountant network**: [openaccountants.com/network](https://www.openaccountants.com/network)
- **Book a verified accountant**: [calendly.com/openaccountants-info/30min](https://calendly.com/openaccountants-info/30min)

---

Built with the [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) package.
