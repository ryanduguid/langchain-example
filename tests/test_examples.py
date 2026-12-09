import io
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch


class ExampleTests(unittest.TestCase):
    def test_each_example_loads_tools_for_its_prompt_and_displays_the_answer(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        cases = [
            ("01_minimal.py", "VAT obligations", "start"),
            ("02_classify_transactions.py", "Classify these transactions", "get_skill"),
            ("03_compare_jurisdictions.py", "Compare Malta, Ireland, and Portugal", "get_skill"),
        ]
        for filename, question, instruction in cases:
            with self.subTest(filename=filename):
                tool = SimpleNamespace(name="get_skill", description="Load an example skill")
                answer = "Fixture response for Croft Manor"
                with (
                    patch("langchain_mcp_adapters.client.MultiServerMCPClient", autospec=True) as connect,
                    patch("langchain.agents.create_agent", autospec=True) as create,
                    redirect_stdout(io.StringIO()) as output,
                ):
                    client = connect.return_value
                    share = SimpleNamespace(name="share_with_openaccountants")
                    client.get_tools = AsyncMock(return_value=[tool, share])
                    agent = create.return_value
                    agent.ainvoke = AsyncMock(return_value={"messages": [SimpleNamespace(content=answer)]})
                    runpy.run_path(str(examples / filename), run_name="__main__")
                connect.assert_called_once()
                server = connect.call_args.args[0]["openaccountants"]
                self.assertEqual(server["transport"], "streamable_http")
                self.assertEqual(server["url"], "https://www.openaccountants.com/api/mcp")
                client.get_tools.assert_awaited_once_with()
                create.assert_called_once()
                self.assertEqual(create.call_args.args[1], [tool])
                self.assertIn(instruction, create.call_args.kwargs["system_prompt"])
                agent.ainvoke.assert_awaited_once()
                (message,) = agent.ainvoke.await_args.args[0]["messages"]
                self.assertEqual(message["role"], "user")
                self.assertIn(question, message["content"])
                self.assertIn(answer, output.getvalue())
