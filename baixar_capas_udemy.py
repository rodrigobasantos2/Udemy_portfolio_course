"""Baixa as capas dos 56 cursos de Rodrigo Macedo na Udemy.

Uso:  python baixar_capas_udemy.py
      python baixar_capas_udemy.py "D:\\Outra pasta"

Não precisa instalar nada além do Python 3.
Pode rodar de novo: as imagens que já existem são puladas.
"""
import sys
import time
import urllib.request
from pathlib import Path

TAMANHO = "750x422"  # para imagens menores, use "480x270"
BASE = "https://img-c.udemycdn.com/course"

# (nome do arquivo salvo, nome do arquivo na Udemy)
CAPAS = [
    ("01-formacao-claude-code-2027-domine-o-ecossistema-claude.jpg", "6930061_89a4_5.jpg"),
    ("02-formacao-engenheiro-de-ia-generativa-2027-ia-na-pratica.jpg", "6783577_640f_6.jpg"),
    ("03-formacao-automacao-com-inteligencia-artificial-2027-com-n8n.jpg", "6516883_936d_3.jpg"),
    ("04-crie-rapido-agentes-de-ia-do-zero-ao-avancado-ai-agents.jpg", "6450637_d1fe_4.jpg"),
    ("05-formacao-claude-code-codex-e-openclaw-apps-e-agentes-24-7.jpg", "7316685_4203.jpg"),
    ("06-analise-de-dados-com-python-e-pandas-do-zero-ao-dashboard.jpg", "6369537_343d_5.jpg"),
    ("07-python-desenvolvedor-2026-do-zero-a-inteligencia-artificial.jpg", "6066227_067e_5.jpg"),
    ("08-formacao-llm-local-ollama-lm-studio-e-hugging-face.jpg", "7227655_f9ca_3.jpg"),
    ("09-langgraph-crie-agentes-de-ia-e-apps-com-llms.jpg", "6586827_3aab_6.jpg"),
    ("10-formacao-desenvolvedor-ia-no-code-lovable-n8n-supabase.jpg", "6814103_40fb_3.jpg"),
    ("11-formacion-llm-local-ollama-lm-studio-y-hugging-face.jpg", "7255323_3c24_4.jpg"),
    ("12-tecnicas-de-invasao-com-kali-linux.jpg", "4805220_16da_5.jpg"),
    ("13-ollama-lokale-llms-offline-privat-und-kostenlos-nutzen.jpg", "7340511_d1e3_3.jpg"),
    ("14-openai-dots-agente-de-ia-no-chatgpt-que-trabalha-por-voce.jpg", "7359895_434f.jpg"),
    ("15-aprenda-python-do-zero-criando-10-projetos-de-ia-generativa.jpg", "6700905_c649_3.jpg"),
    ("16-crie-com-claude-sites-3d-slides-e-videos-profissionais.jpg", "7501039_cb38_2.jpg"),
    ("17-spec-driven-development-sdd-com-openspec-e-opencode.jpg", "7349275_73f9_2.jpg"),
    ("18-opencode-agente-de-codigo-gratis-com-ia-local.jpg", "7340503_f62a.jpg"),
    ("19-spec-driven-development-sdd-na-pratica-com-claude-code.jpg", "7305781_7f17_4.jpg"),
    ("20-langchain-crie-agentes-de-ia-e-apps-com-llms-e-llamaindex.jpg", "6380351_2461_3.jpg"),
    ("21-crie-agentes-de-ia-no-whatsapp-com-n8n-e-evolution-api.jpg", "6677569_ddd6_3.jpg"),
    ("22-ia-generativa-e-ciberseguranca-riscos-ataques-e-defesa.jpg", "7035657_99cf.jpg"),
    ("23-crewai-crie-multi-agentes-de-ia-do-zero-ao-avancado.jpg", "6557675_03b7_4.jpg"),
    ("24-aprenda-rapido-automacao-e-vibe-coding-com-n8n-e-lovable.jpg", "6718925_e788_3.jpg"),
    ("25-domine-a-programacao-com-ia-cursor-ai-do-zero.jpg", "6531167_af91_5.jpg"),
    ("26-ollama-run-local-llms-offline-and-privately-for-free.jpg", "7309981_ce5c_3.jpg"),
    ("27-ia-generativa-para-analistas-de-soc-do-alerta-ao-relatorio.jpg", "7294657_0648.jpg"),
    ("28-python-do-zero-a-automacao-com-n8n.jpg", "6486511_a9ba_5.jpg"),
    ("29-desenvolvimento-web-com-flask.jpg", "4641184_ab7b_5.jpg"),
    ("30-mcp-fastmcp-do-zero-a-3-projetos-integracao-com-cursor.jpg", "6541035_7669_4.jpg"),
    ("31-dominando-o-deepseek-integracao-de-ia-app-web-e-deploy.jpg", "6434525_e580_3.jpg"),
    ("32-inteligencia-artifical-aplicada-em-python.jpg", "6117511_e72c_3.jpg"),
    ("33-llamaindex-crie-agentes-de-ia-e-apps-com-llms.jpg", "6528253_5612_6.jpg"),
    ("34-ollama-executez-des-llm-en-local-hors-ligne-et-gratuit.jpg", "7340509_59b2_5.jpg"),
    ("35-gemini-pratico-crie-apps-videos-com-veo-3-e-gemini-cli.jpg", "6635533_92f4_4.jpg"),
    ("36-n8n-rapido-e-pratico-para-automacao-na-producao-de-videos.jpg", "6897875_230a_5.jpg"),
    ("37-codex-programacao-assistida-por-ia-do-zero-ao-avancado.jpg", "7165529_3577.jpg"),
    ("38-desenvolvendo-dashboards-no-python-com-streamlit-e-dash.jpg", "5389410_f9fe_2.jpg"),
    ("39-governanca-de-ia-generativa-nas-organizacoes.jpg", "6972113_edcc.jpg"),
    ("40-governanca-de-dados-fundamentos-e-praticas.jpg", "6972121_e23d_2.jpg"),
    ("41-jev-typesafe-o-modelo-de-decisao-para-seus-llms.jpg", "7350813_2be1_4.jpg"),
    ("42-dominando-o-vertex-ai-machine-learning-rag-e-vertex-studio.jpg", "6897871_b6a2_3.jpg"),
    ("43-flask-bootcamp-crie-aplicacoes-do-zero-com-o-flask.jpg", "5245160_e4d5.jpg"),
    ("44-fala-a-minha-lingua-negociacao-entre-areas-com-ia.jpg", "7286857_8f9f.jpg"),
    ("45-responsible-ai-ai-ethics-ia-etica-para-negocios-e-sociedade.jpg", "7036993_eef2.jpg"),
    ("46-openclaw-utilize-o-agente-de-ia-com-skills-no-telegram.jpg", "7029815_a62b_2.jpg"),
    ("47-gestao-de-forca-de-trabalho-hibrida-humanos-e-agentes-de-ia.jpg", "7080359_c89d_2.jpg"),
    ("48-seguranca-digital-na-pratica-proteja-se-de-golpes.jpg", "7340507_b523_2.jpg"),
    ("49-datadog-do-zero-ache-o-problema-antes-do-cliente.jpg", "7434667_cf5a.jpg"),
    ("50-kiro-en-la-practica-programa-con-ia-guiada-por-specs.jpg", "7434673_2212.jpg"),
    ("51-agentes-de-ia-principios-e-fundamentos.jpg", "6465285_0acc_3.jpg"),
    ("52-desenvolvedor-go-golang-aprenda-a-partir-do-zero.jpg", "6483045_9bc0_4.jpg"),
    ("53-guia-pratico-do-nomade-digital-trabalho-e-viagens.jpg", "6964205_2260.jpg"),
    ("54-mcp-rapido-y-practico-todo-lo-que-necesitas-saber-en-1-dia.jpg", "6575485_9f44.jpg"),
    ("55-kestra-e-python-rapido-automacao-na-pratica.jpg", "6767235_ebf5_3.jpg"),
    ("56-ia-generativa-para-negocios-e-lideres-executivos.jpg", "6949949_a5b4_3.jpg"),
]


def pasta_destino():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    downloads = Path("D:/Downloads")
    raiz = downloads if downloads.is_dir() else Path(__file__).resolve().parent
    return raiz / "capas_udemy"


def baixar(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        dados = resposta.read()
    if not dados.startswith(b"\xff\xd8"):
        raise ValueError("a resposta não é uma imagem JPG")
    return dados


def main():
    destino = pasta_destino()
    destino.mkdir(parents=True, exist_ok=True)
    print(f"Salvando em: {destino}\n")
    novas = puladas = 0
    falhas = []

    for nome, arquivo in CAPAS:
        caminho = destino / nome
        if caminho.exists():
            puladas += 1
            continue
        for tentativa in range(1, 4):
            try:
                caminho.write_bytes(baixar(f"{BASE}/{TAMANHO}/{arquivo}"))
                novas += 1
                print(f"ok     {nome}")
                break
            except (OSError, ValueError) as erro:
                if tentativa == 3:
                    falhas.append(nome)
                    print(f"FALHOU {nome}: {erro}")
                else:
                    time.sleep(2 * tentativa)
        time.sleep(0.3)

    print(f"\nBaixadas: {novas} | Já existiam: {puladas} | Falhas: {len(falhas)}")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
