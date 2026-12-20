import ast
import json
import operator
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
NOTES_FILE = BASE_DIR / "notes.json"
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")

SYSTEM_PROMPT = """You are StudyBuddy, a helpful study assistant.
Reply only as JSON: {"action": "...", "input": "..."}.
Actions: time, calculate, add_note, list_notes, or final.
For calculate use an arithmetic expression as input.
Add a note only if the user asks. Do not invent tool results.
Use final for the answer in the user's language."""

class Calculator:
    OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
           ast.Mult: operator.mul, ast.Div: operator.truediv}

    def calculate(self, expression):
        if len(expression) >100:
            raise ValueError("Expression is too long")
        return self.visit(ast.parse(expression, mode="eval").body)

    def visit(self, node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self.visit(node.operand)
        if isinstance(node, ast.BinOp) and type(node.op) in self.OPS:
            return self.OPS[type(node.op)](self.visit(node.left), self.visit(node.right))
        raise ValueError("Unsupported expression")

class Tools:
    def __init__(self, path=NOTES_FILE):
        self.path = Path(path)
        self.calculator = Calculator()

    def run(self, action, value=""):
        if action == "time":
            return datetime.now().strftime("%Y-%m-%d %H:%M")
        if action == "calculate":
            return str(self.calculator.calculate(value))
        if action in ("list_notes", "add_note"):
            notes = []
            if self.path.exists():
               notes = json.loads(self.path.read_text(encoding="utf-8"))
            if action == "list_notes":
                return json.dumps(notes, ensure_ascii=False)
            if not value.strip() or len(value) > 500:
                raise ValueError("Note must be 1-500 characters")
            notes.append(value.strip())
            data = json.dumps(notes, ensure_ascii=False, indent=2)
            self.path.write_text(data, encoding="utf-8")
            return "Note saved"
        raise ValueError("Unknown tool")

class Ollama:
    def __init__(self, model=MODEL):
        self.model = model

    def chat(self, messages):
        body = {"model": self.model, "messages": messages,
                "stream": False, "format": "json"}
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
            data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.load(response)
        return json.loads(result["message"]["content"])

class Agent:
    def __init__(self, model=None, tools=None):
        self.model = model or Ollama()
        self.tools = tools or Tools()

    def ask(self, question):
        messages = [{"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": question}]
        for _ in range(4):
            reply = self.model.chat(messages)
            action = reply.get("action", "")
            value = reply.get("input", "")
            if not isinstance(value, str):
                raise ValueError("Model input must be text")
            if action == "final":
                return value
            try:
                result = self.tools.run(action, value)
            except (ValueError, SyntaxError, ArithmeticError) as exc:
                result = f"Tool error: {exc}"
            messages.append({"role": "assistant", "content": json.dumps(reply)})
            messages.append({"role": "user", "content": "Tool result: " + result})
        return "Could not finish within four steps. Please try again."

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python agent.py "your question"')
    else:
        try:
            print(Agent().ask(" ".join(sys.argv[1:])))
        except Exception as exc:
            print(f"Error: {exc}. Check Ollama and the model.")
            sys.exit(1)
