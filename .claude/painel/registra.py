#!/usr/bin/env python3
"""Registra o início e o fim de cada subagente para o painel visual.

Chamado pelos hooks SubagentStart e SubagentStop (ver .claude/settings.json).
Guarda os últimos eventos em eventos.json e gera eventos.js, que o index.html
lê. Não grava conteúdo de conversa, só o nome do subagente, o horário e o
identificador da sessão.
"""
import json
import os
import sys
import time

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_JSON = os.path.join(PASTA, "eventos.json")
ARQ_JS = os.path.join(PASTA, "eventos.js")
MAXIMO = 300


def main():
    try:
        entrada = json.load(sys.stdin)
    except Exception:
        entrada = {}

    evento = {
        "quando": time.strftime("%Y-%m-%d %H:%M:%S"),
        "tipo": entrada.get("hook_event_name", "desconhecido"),
        "agente": entrada.get("agent_type") or entrada.get("subagent_type") or "subagente",
        "id": entrada.get("agent_id") or "",
        "sessao": (entrada.get("session_id") or "")[:8],
    }

    eventos = []
    if os.path.exists(ARQ_JSON):
        try:
            with open(ARQ_JSON, encoding="utf-8") as f:
                eventos = json.load(f)
        except Exception:
            eventos = []

    eventos.append(evento)
    eventos = eventos[-MAXIMO:]

    with open(ARQ_JSON, "w", encoding="utf-8") as f:
        json.dump(eventos, f, ensure_ascii=False, indent=1)
    with open(ARQ_JS, "w", encoding="utf-8") as f:
        f.write("window.EVENTOS = " + json.dumps(eventos, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    main()
