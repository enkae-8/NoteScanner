#!/usr/bin/env python3
"""
Simple CLI greeting chatbot that reads HARVESTED_INTELLIGENCE.json and answers a few quick queries.
Commands:
  help                Show this help
  modules             List discovered module filenames
  funcs <module>      List functions for a given module (filename or prefix)
  find <keyword>      Search modules and functions for a keyword
  suggest <module> <function>  Show a suggested python -c run command for that function
  exit / quit         Exit the CLI

Usage: python3 greeting_cli.py
"""
import json
from pathlib import Path
import shlex
import sys

DEFAULT_HARVEST = Path(__file__).parent / "HARVESTED_INTELLIGENCE.json"


def load_harvest(path: Path):
    if not path.exists():
        print(f"❌ Harvest file not found at: {path}")
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print("❌ Failed to load HARVESTED_INTELLIGENCE.json:", e)
        return {}


class SimpleChatbot:
    def __init__(self, harvest_data: dict):
        self.data = harvest_data or {}
        self.funcs = self._index_functions()

    def _index_functions(self):
        out = {}
        for entry in self.data.get("discovered_functions", []):
            file = entry.get("file") or entry.get("path") or "<unknown>"
            name = entry.get("function_name") or entry.get("name") or "<anon>"
            out.setdefault(file, []).append(name)
        return out

    def greet(self):
        print("\nHello — this is a tiny greeting chatbot (Copilot CLI runtime).")
        print("Type 'help' for commands. Sample: 'modules', 'find greet', 'funcs app.py'\n")

    def help(self):
        print(__doc__)

    def list_modules(self):
        if not self.funcs:
            print("(no discovered modules)")
            return
        for i, m in enumerate(sorted(self.funcs.keys()), 1):
            print(f"{i}. {m} ({len(self.funcs[m])} functions)")

    def list_functions(self, module_query: str):
        matches = [m for m in self.funcs if module_query in m]
        if not matches:
            print("No modules matching that query.")
            return
        for m in matches:
            print(f"Module: {m}")
            for fn in self.funcs[m]:
                print(f"  - {fn}")

    def find(self, keyword: str):
        keyword_l = keyword.lower()
        results = []
        for m, fns in self.funcs.items():
            if keyword_l in m.lower():
                results.append((m, None))
            for fn in fns:
                if keyword_l in fn.lower():
                    results.append((m, fn))
        if not results:
            print("No matches found.")
            return
        for m, fn in results:
            if fn:
                print(f"{m} -> {fn}")
            else:
                print(f"{m}")

    def suggest_run(self, module: str, function: str):
        # Build a python -c command similar to panx_active_executor
        module_name = Path(module).stem
        # Quote safely
        cmd = f"python3 -c \"import sys; sys.path.append('{Path(__file__).parent}'); from {module_name} import {function}; {function}()\""
        print("Suggested run command:")
        print(cmd)


def repl(bot: SimpleChatbot):
    bot.greet()
    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not raw:
            continue
        parts = shlex.split(raw)
        cmd = parts[0].lower()
        args = parts[1:]
        if cmd in ("exit", "quit"):
            print("Bye!")
            break
        if cmd in ("help", "h", "?"):
            bot.help()
            continue
        if cmd in ("modules", "mods"):
            bot.list_modules()
            continue
        if cmd == "funcs":
            if not args:
                print("Usage: funcs <module-substring>")
                continue
            bot.list_functions(args[0])
            continue
        if cmd == "find":
            if not args:
                print("Usage: find <keyword>")
                continue
            bot.find(args[0])
            continue
        if cmd == "suggest":
            if len(args) < 2:
                print("Usage: suggest <module> <function>")
                continue
            bot.suggest_run(args[0], args[1])
            continue
        print("Unknown command. Type 'help' for commands.")


def search_harvest(path: Path, keyword: str):
    """Programmatic search: return list of {'module': str, 'function': Optional[str]} matches."""
    data = load_harvest(path)
    bot = SimpleChatbot(data)
    keyword_l = keyword.lower()
    results = []
    for m, fns in bot.funcs.items():
        if keyword_l in m.lower():
            results.append({"module": m, "function": None})
        for fn in fns:
            if keyword_l in fn.lower():
                results.append({"module": m, "function": fn})
    return results


def main():
    path = DEFAULT_HARVEST
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    data = load_harvest(path)
    bot = SimpleChatbot(data)
    repl(bot)


if __name__ == "__main__":
    main()
