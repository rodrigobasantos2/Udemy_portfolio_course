---
name: atualizar-cursos
description: Sincroniza o portfólio com o cursos_udemy.json. Atualiza o array de cursos do index.html, a lista CAPAS do baixar_capas_udemy.py e baixa as capas que faltam. Use sempre que um curso for adicionado, alterado ou removido no cursos_udemy.json, ou quando o usuário pedir para adicionar ou atualizar um curso no portfólio ou no site, disser que lançou um curso novo ou que um curso não aparece na página, mesmo sem citar o nome da skill.
---

# Atualizar cursos

O `cursos_udemy.json` é a fonte dos dados. O `index.html` e o `baixar_capas_udemy.py` guardam cópias deles, e o script desta skill regrava essas cópias. Não edite as cópias à mão: a próxima sincronização apagaria a mudança.

O script localiza a pasta `Portfolio` sozinho. Os comandos abaixo partem dela.

## Passos

1. **Confira o curso no JSON.** Se o usuário passou os dados na conversa, inclua-os em `cursos`, no fim da lista, seguindo o formato dos cursos existentes, e atualize `total_cursos`. Não invente dados: pergunte o que faltar. Curso ainda sem avaliações usa `"nota": null`.

2. **Simule**, sem gravar nada:

   ```
   python .claude/skills/atualizar-cursos/scripts/sincronizar.py --checar
   ```

   - **Erros:** corrija no JSON o que tiver resposta clara, como `total_cursos`, `ordem` ou `imagem_arquivo` (o script sugere o nome). Para os demais, pergunte ao usuário.
   - **Tema novo:** cria um botão de filtro na página. Confirme com o usuário se não é só uma grafia diferente de um tema existente.
   - **Cursos removidos:** se o usuário não pediu remoção, pare e confirme antes de gravar.

3. **Leia o resumo dos cursos novos ou alterados.** Ele aparece para os alunos. Se tiver comentário interno (nota baixa, poucas avaliações, preço, idade, numeração como "nº 8"), inclua o trecho exato em `scripts/cortes.json`, usando o `id` do curso como chave. O JSON de cursos fica intacto e a página mostra o resumo sem o trecho. Avise o usuário do corte.

4. **Grave e baixe as capas:**

   ```
   python .claude/skills/atualizar-cursos/scripts/sincronizar.py
   ```

   Se uma capa falhar, a página e a lista já foram atualizadas. Confira a `imagem_url` e rode de novo, porque só o que falta é baixado.

5. **Verifique a página** no navegador (Playwright, se disponível): busque o curso novo pelo título, veja se a capa carrega e se não há erros no console.

6. **Responda** com os cursos adicionados, alterados e removidos, as capas baixadas e o que ficou pendente.

## Campos usados

| Campo | Regra |
|---|---|
| `id`, `ordem` | inteiros, sem repetir |
| `titulo`, `resumo`, `tema` | texto |
| `url` | começa com `https://www.udemy.com/course/` |
| `nivel` | `Todos os níveis`, `Iniciante`, `Intermediário` ou `Avançado` |
| `nota` | 0 a 5, ou `null` |
| `alunos`, `duracao_horas` | números |
| `publicado_em` | `AAAA-MM-DD` |
| `idioma` | `pt`, `es`, `en`... |
| `topicos` | lista de textos, usada na busca |
| `imagem_url` | capa `.jpg` em `https://img-c.udemycdn.com/course/` |
| `imagem_arquivo` | `NN-slug-do-titulo.jpg`, sem repetir |

Os totais do cabeçalho (alunos, nota, avaliações) vêm do `instrutor_udemy.json` e não são alterados por esta skill.
