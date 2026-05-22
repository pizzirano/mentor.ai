#!/usr/bin/env python3
"""Verifica se o Ollama está rodando e se o modelo responde.

Uso: `python check_ollama.py`
"""
import httpx

BASE = "http://localhost:11434"


def check_tags():
    try:
        r = httpx.get(f"{BASE}/api/tags", timeout=10.0)
    except Exception as e:
        print(f"❌ ERRO: exception contacting /api/tags: {e}")
        return

    if r.status_code == 200:
        print("✅ OK - /api/tags reachable")
        try:
            print(r.json())
        except Exception:
            print(r.text)
    else:
        print(f"❌ ERRO: {r.status_code} — {r.text}")


def check_chat():
    payload = {"model": "llama3.2:1b", "stream": False, "messages": [{"role": "user", "content": "Say only: OK"}]}
    try:
        r = httpx.post(f"{BASE}/api/chat", json=payload, timeout=20.0)
    except Exception as e:
        print(f"❌ ERRO: exception contacting /api/chat: {e}")
        return

    if r.status_code == 200:
        try:
            body = r.json()
            msg = body.get("message", {}).get("content")
            if msg and "OK" in msg:
                print("✅ OK - /api/chat reply OK")
            else:
                print(f"❌ ERRO: unexpected body — {r.text}")
        except Exception:
            print(f"❌ ERRO: invalid json — {r.text}")
    else:
        print(f"❌ ERRO: {r.status_code} — {r.text}")


def main():
    print("Checking Ollama tags...")
    check_tags()
    print("Checking Ollama chat endpoint...")
    check_chat()


if __name__ == '__main__':
    main()
