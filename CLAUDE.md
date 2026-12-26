# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Practice project for a Claude Code course. Two static pages (`index.html` in this folder and an unrelated `../index.html`) with no build system, package manager, or tests. This folder is a git repository (branch `main`, remote `https://github.com/rodrigobasantos2/Udemy_portfolio_course`, public); `../index.html` is outside it. The only runnable code besides the pages is two Python scripts: the cover downloader and the sync script of the `atualizar-cursos` skill. Paths below are relative to this folder (`Portfolio`).

## Running

- Pages: open the `index.html` directly in a browser — there is nothing to build, lint, or test. Verify changes by loading the page (filter buttons, mobile width ~375px, console errors).
- Cover downloader: `python baixar_capas_udemy.py [destination_dir]` (stdlib only, Python 3). Skips images that already exist, retries 3 times. Default destination is `D:/Downloads/capas_udemy` if `D:/Downloads` exists, else next to the script.

## Structure

- `../index.html` — self-contained page: HTML5 with inline `<style>` (no external CSS/JS files). Layout is a flex column `body` with `header`, `main` (max-width 800px, centered) and `footer`.
- `index.html` — course catalog of Rodrigo Macedo's Udemy courses (white theme, blue header, CSS variables in `:root`). Inline `<style>` and `<script>`, works from `file://`. All 56 courses live in the inline `cursos` array, with theme/level filters, accent-insensitive search, sorting and "Mostrar mais" (12 at a time). Cards are built with `createElement`/`textContent`. The header (photo, title, social links, totals) and the Sobre section are hard-coded from `instrutor_udemy.json`.
- `capas_udemy/` — the 56 downloaded covers used by the page.
- `layouts/` — the 3 layout proposals (HTML + PNG); option B was chosen. They `fetch` the JSON, so they need a local server.
- `cursos_udemy.json` — real data for all 56 courses, scraped on 2026-12-26 from the instructor page. Top-level keys: `instrutor` (alunos, nota, avaliacoes), `total_cursos`, `cursos`. Each course has `titulo`, `url`, `tema`, `resumo`, `nota`, `alunos`, `nivel`, `preco_atual`, `duracao_horas`, `imagem_url`, `imagem_arquivo`, among others. The page holds a copy of this data: after changing the JSON, run the `atualizar-cursos` skill instead of editing the copies by hand.
- `instrutor_udemy.json` — instructor data (title, bio, teaching areas, social links, stats). Its totals take precedence over `instrutor` in `cursos_udemy.json`. The photo is saved as `foto-instrutor.jpg`.
- `.claude/skills/atualizar-cursos/` — skill whose `scripts/sincronizar.py` regenerates the `cursos` array and the `CAPAS` list from the JSON and downloads missing covers (`--checar` for a dry run).
- `baixar_capas_udemy.py` — downloads the 56 cover JPGs (750x422) from `img-c.udemycdn.com`. Its `CAPAS` list pairs the saved filename (`NN-slug.jpg`, matching `imagem_arquivo` in the JSON) with the Udemy filename.

## Data mapping (JSON → `cursos` array)

The page's fields differ from the JSON's: `categoria` ← `tema` (8 themes), `descricao` ← `resumo`, `link` ← `url`, `horas` ← `duracao_horas`, `publicado` ← `publicado_em`, `imagem` ← `capas_udemy/` + `imagem_arquivo`, `topicos` ← `topicos` joined (search only). `nivel`, `nota`, `alunos` and `idioma` carry over by name. Nine `descricao` values drop internal remarks found in `resumo` (ratings, review counts, price, age, numbering; `ordem` 11, 12, 13, 17, 26, 29, 34, 51, 54); the removed phrases are listed by course `id` in the skill's `scripts/cortes.json`. The JSON is UTF-8; read it with `encoding="utf-8"` (the Windows default codepage garbles accents).

## Conventions

- Content and UI text are in Brazilian Portuguese (`lang="pt-BR"`); the user communicates in Portuguese.
- Keep a single `<h1>` per page.
- Do not invent course data; use `cursos_udemy.json` or ask the user.
