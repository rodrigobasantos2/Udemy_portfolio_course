"""Leva os cursos de cursos_udemy.json para index.html e baixar_capas_udemy.py.

Uso:  python sincronizar.py [--checar] [--pasta PASTA_DO_PORTFOLIO]

--checar mostra o que mudaria, sem gravar nem baixar.
Nada é gravado se houver erro nos dados.
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NIVEIS = ["Todos os níveis", "Iniciante", "Intermediário", "Avançado"]
BLOCO_CURSOS = re.compile(r"(    const cursos = \[\n)(.*?)(\n    \];)", re.S)
BLOCO_CAPAS = re.compile(r"(^CAPAS = \[\n)(.*?)(\n\]$)", re.S | re.M)
CONTAGEM = re.compile(r"(Baixa as capas dos )\d+( cursos)")


def eh_numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def eh_texto(v):
    return isinstance(v, str) and bool(v.strip())


def eh_data(v):
    try:
        return date.fromisoformat(v).isoformat() == v
    except (TypeError, ValueError):
        return False


REGRAS = {
    "id": (lambda v: type(v) is int, "inteiro"),
    "ordem": (lambda v: type(v) is int and v > 0, "inteiro positivo"),
    "titulo": (eh_texto, "texto"),
    "resumo": (eh_texto, "texto"),
    "tema": (eh_texto, "texto"),
    "idioma": (eh_texto, "texto"),
    "url": (lambda v: eh_texto(v) and v.startswith("https://www.udemy.com/course/"), "https://www.udemy.com/course/..."),
    "nivel": (lambda v: v in NIVEIS, " | ".join(NIVEIS)),
    "nota": (lambda v: v is None or eh_numero(v) and 0 <= v <= 5, "0 a 5, ou null"),
    "alunos": (lambda v: type(v) is int and v >= 0, "inteiro"),
    "duracao_horas": (lambda v: eh_numero(v) and v > 0, "número maior que zero"),
    "publicado_em": (eh_data, "AAAA-MM-DD"),
    "topicos": (lambda v: isinstance(v, list) and all(map(eh_texto, v)), "lista de textos"),
    "imagem_url": (
        lambda v: eh_texto(v) and re.fullmatch(r"https://img-c\.udemycdn\.com/course/\w+/[\w-]+\.jpg", v),
        "https://img-c.udemycdn.com/course/750x422/ARQUIVO.jpg",
    ),
    "imagem_arquivo": (lambda v: eh_texto(v) and re.fullmatch(r"[a-z0-9-]+\.jpg", v), "NN-slug.jpg"),
}


def sugerir_arquivo(c):
    texto = unicodedata.normalize("NFD", str(c.get("titulo", ""))).encode("ascii", "ignore").decode().lower()
    ordem = c.get("ordem")
    return f"{ordem if type(ordem) is int else 0:02d}-{re.sub(r'[^a-z0-9]+', '-', texto).strip('-')}.jpg"


def validar(dados):
    erros = []
    cursos = dados["cursos"]
    for pos, c in enumerate(cursos, 1):
        nome = c.get("titulo") or f"curso na posição {pos}"
        for campo, (ok, esperado) in REGRAS.items():
            if campo not in c:
                erro = f"{nome}: falta '{campo}' (esperado: {esperado})"
            elif not ok(c[campo]):
                erro = f"{nome}: '{campo}' inválido: {c[campo]!r} (esperado: {esperado})"
            else:
                continue
            if campo == "imagem_arquivo":
                erro += f". Sugestão: {sugerir_arquivo(c)}"
            erros.append(erro)
    for campo in ("id", "ordem", "url", "imagem_arquivo"):
        vistos = set()
        for c in cursos:
            valor = c.get(campo)
            if valor is not None and str(valor) in vistos:
                erros.append(f"{c.get('titulo')}: '{campo}' repetido: {valor}")
            vistos.add(str(valor))
    if dados.get("total_cursos") != len(cursos):
        erros.append(f"'total_cursos' é {dados.get('total_cursos')}, mas a lista tem {len(cursos)} cursos")
    return erros


def para_pagina(c, cortes, avisos):
    descricao = c["resumo"]
    for trecho in cortes.get(str(c["id"]), []):
        if trecho in descricao:
            descricao = descricao.replace(trecho, "")
        else:
            avisos.append(f"{c['titulo']}: o trecho de cortes.json não está mais no resumo: {trecho!r}")
    return {
        "titulo": c["titulo"], "descricao": descricao.strip(), "categoria": c["tema"], "nivel": c["nivel"],
        "nota": c["nota"], "alunos": c["alunos"], "horas": c["duracao_horas"], "publicado": c["publicado_em"],
        "idioma": c["idioma"], "imagem": "capas_udemy/" + c["imagem_arquivo"], "link": c["url"],
        "topicos": " ".join(c["topicos"]),
    }


def trocar(regex, texto, novo, arquivo):
    if len(regex.findall(texto)) != 1:
        sys.exit(f"ERRO: não encontrei o bloco esperado em {arquivo}. Nada foi gravado.")
    return regex.sub(lambda m: m[1] + novo + m[3], texto)


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


def gravar(caminho, texto):
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Sincroniza os cursos com a página e o baixador de capas.")
    ap.add_argument("--checar", action="store_true", help="só mostra o que mudaria")
    ap.add_argument("--pasta", type=Path, default=AQUI.parents[3], help="pasta Portfolio")
    args = ap.parse_args()
    pasta = args.pasta.resolve()
    pagina, baixador, capas = pasta / "index.html", pasta / "baixar_capas_udemy.py", pasta / "capas_udemy"

    try:
        dados = json.loads(ler(pasta / "cursos_udemy.json"))
        cortes = json.loads(ler(AQUI / "cortes.json"))
    except json.JSONDecodeError as erro:
        sys.exit(f"ERRO: JSON inválido: {erro}")
    erros = validar(dados)
    if erros:
        sys.exit("ERROS nos dados. Nada foi gravado:\n- " + "\n- ".join(erros))

    avisos = []
    cursos = [para_pagina(c, cortes, avisos) for c in dados["cursos"]]
    linhas = ["      " + json.dumps(c, ensure_ascii=False).replace("</", "<\\/") for c in cursos]
    html = ler(pagina)
    html_novo = trocar(BLOCO_CURSOS, html, ",\n".join(linhas), pagina.name)

    pares = [(c["imagem_arquivo"], c["imagem_url"].rsplit("/", 1)[1]) for c in dados["cursos"]]
    py = ler(baixador)
    py_novo = trocar(BLOCO_CAPAS, py, "\n".join(f'    ("{a}", "{b}"),' for a, b in pares), baixador.name)
    py_novo = CONTAGEM.sub(rf"\g<1>{len(pares)}\g<2>", py_novo)

    antes = {c["link"]: c for c in json.loads("[" + BLOCO_CURSOS.search(html)[2] + "]")}
    depois = {c["link"]: c for c in cursos}
    temas = {c["categoria"] for c in antes.values()}
    for c in cursos:
        if c["link"] not in antes:
            print(f"NOVO      {c['titulo']}")
        elif c != antes[c["link"]]:
            campos = [k for k in c if c[k] != antes[c["link"]].get(k)]
            print(f"ALTERADO  {c['titulo']} ({', '.join(campos)})")
    for link, c in antes.items():
        if link not in depois:
            print(f"REMOVIDO  {c['titulo']}")
    for tema in sorted({c["categoria"] for c in cursos} - temas):
        avisos.append(f"tema novo: {tema!r} (atuais: {', '.join(sorted(temas))})")
    for aviso in avisos:
        print(f"AVISO     {aviso}")

    faltam = [a for a, _ in pares if not (capas / a).exists()]
    mudou = [(p, novo) for p, velho, novo in ((pagina, html, html_novo), (baixador, py, py_novo)) if velho != novo]
    print(f"\n{len(cursos)} cursos | arquivos a atualizar: {', '.join(p.name for p, _ in mudou) or 'nenhum'} | capas que faltam: {len(faltam)}")
    if args.checar:
        print("Simulação: nada foi gravado.")
        return 0

    for caminho, novo in mudou:
        gravar(caminho, novo)
        print(f"gravado   {caminho.name}")
    if faltam:
        sys.stdout.flush()
        return subprocess.run([sys.executable, "-X", "utf8", str(baixador), str(capas)]).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
