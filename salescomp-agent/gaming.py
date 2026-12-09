"""The one step that needs reading instead of arithmetic.

For each component and SPIFF it asks a free model: how would a rep earn this
without doing what it is meant to pay for? The answers are ideas for a person
to check. They never change a score.
"""
import json
import os
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = os.environ.get("SALESCOMP_MODEL", "meta/muse-ember-1.1:free")

PROMPT = """You are reviewing one piece of a sales compensation plan.

Name: {name}
It is meant to pay for: {pays_for}
What counts, as written: {definition}
Fields it relies on: {fields}
Eligibility rules: {eligibility}

List up to three ways a rep could earn this pay without doing what it is meant
to pay for, while breaking no rule as written. One line each, plain words.
If the wording leaves no opening, reply with the single word NONE."""


def ask_openrouter(prompt):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}]})
    request = urllib.request.Request(
        URL, data=body.encode(),
        headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        answer = json.loads(response.read())
    return answer["choices"][0]["message"]["content"]


def ways_to_game(plan, ask=ask_openrouter):
    """Returns {piece name: [idea, ...]}. `ask` can be swapped out in tests."""
    ideas = {}
    for piece in plan["components"] + (plan.get("spiffs") or []):
        definition = piece.get("definition") or {}
        prompt = PROMPT.format(
            name=piece["name"],
            pays_for=piece.get("pays_for") or "not written",
            definition=definition.get("text") or "not written",
            fields=", ".join(definition.get("fields") or []) or "none named",
            eligibility="; ".join(piece.get("eligibility") or []) or "none")
        reply = ask(prompt).strip()
        if reply.upper().startswith("NONE"):
            ideas[piece["name"]] = []
        else:
            lines = [line.strip(" -*0123456789.") for line in reply.splitlines()]
            ideas[piece["name"]] = [line for line in lines if line][:3]
    return ideas
