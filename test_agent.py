import json
import tempfile
import unittest
from pathlib import Path
from agent import Agent, Calculator, Tools

class FakeModel:
    def __init__(self):
        self.calls = 0

    def chat(self, messages):
        self.calls += 1
        if self.calls == 1:
            return {"action": "calculate", "input": "2+3*4"}
        return {"action": "final", "input": messages[-1]["content"]}

class AgentTests(unittest.TestCase):
    def test_calculator(self):
        calc = Calculator()
        self.assertEqual(calc.calculate("(2+3)*4"), 20)
        with self.assertRaises(ValueError):
            calc.calculate("__import__('os')")

    def test_notes(self):
        with tempfile.TemporaryDirectory() as folder:
            tools = Tools(Path(folder) / "notes.json")
            tools.run("add_note", "Exam")
            self.assertEqual(json.loads(tools.run("list_notes")), ["Exam"])

    def test_agent_uses_tool(self):
        model = FakeModel()
        answer = Agent(model=model).ask("Calculate")
        self.assertIn("14", answer)
        self.assertEqual(model.calls, 2)

if __name__ == "__main__":
    unittest.main()
