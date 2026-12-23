"""Vigia do algoritmo do X.

Compara o ultimo commit de xai-org/x-algorithm com o guardado em estado.txt.
Se mudou, chama a tarefa do Claude com um resumo e so entao guarda o commit novo.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

REPO = os.environ.get("VIGIA_REPO", "https://github.com/xai-org/x-algorithm")
ESTADO = os.environ.get("VIGIA_ESTADO", "estado.txt")
LIMITE = 60000  # a API aceita ate 65.536 caracteres
CAMINHOS = [
    "vm-ranker/params.rs",
    "home-mixer/params/param.rs",
    "home-mixer/params/config.rs",
    "grox/flows/reply_spam/constants.py",
    "visibility-filtering/rules/levels.rs",
    "README.md",
]


def git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    ).stdout


def resumo(antigo, novo):
    link = f"{REPO}/compare/{antigo}...{novo}"
    texto = [f"commit_anterior: {antigo}", f"commit_novo: {novo}", f"comparacao: {link}"]
    with tempfile.TemporaryDirectory() as pasta:
        git("clone", "--quiet", "--filter=blob:none", "--no-checkout", REPO, pasta)
        try:
            texto.append("tamanho:" + git("diff", "--shortstat", antigo, novo, cwd=pasta).rstrip())
            texto.append("arquivos:\n" + git("diff", "--name-status", antigo, novo, cwd=pasta)[:15000])
            for caminho in CAMINHOS:
                mudou = git("diff", "-U4", antigo, novo, "--", caminho, cwd=pasta)
                if mudou:
                    texto.append(mudou[:15000])
        except subprocess.CalledProcessError:
            texto.append("diff indisponivel: o historico do repositorio pode ter sido reescrito")
    return "\n".join(texto)[:LIMITE]


def chamar(texto):
    url, token = os.environ["CLAUDE_FIRE_URL"], os.environ["CLAUDE_FIRE_TOKEN"]
    pedido = urllib.request.Request(
        url,
        data=json.dumps({"text": texto}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "anthropic-version": "2023-06-01",
            "anthropic-beta": "experimental-cc-routine-2026-04-01",
            "Content-Type": "application/json",
        },
    )
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(pedido, timeout=60) as r:
                return r.status
        except urllib.error.HTTPError as erro:
            # So repete quando a API avisa que nao abriu a sessao: cada chamada aceita abre uma nova.
            if erro.code not in (429, 503) or tentativa == 2:
                sys.exit(f"A chamada ao Claude falhou: HTTP {erro.code}")
            time.sleep(int(os.environ.get("VIGIA_ESPERA", "30")))


def main():
    novo = git("ls-remote", REPO, "HEAD").split()[0]
    if not re.fullmatch(r"[0-9a-f]{40}", novo):
        sys.exit("Resposta inesperada do GitHub")
    antigo = open(ESTADO).read().strip()
    if novo == antigo:
        print("Nada novo.")
        return
    chamar(resumo(antigo, novo))
    with open(ESTADO, "w") as f:
        f.write(novo + "\n")
    print(f"Claude avisado: {antigo[:7]} -> {novo[:7]}")


if __name__ == "__main__":
    main()
