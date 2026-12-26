// Utilitários das prévias. Os dados vêm de ../cursos_udemy.json (precisa de servidor local).
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const num = n => n.toLocaleString("pt-BR");
const dec = (n, d = 1) => n.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const horas = h => h.toLocaleString("pt-BR") + " h";
const capa = c => `<img src="../capas_udemy/${esc(c.imagem_arquivo)}" alt="" width="750" height="422">`;
const link = (c, t) => `<a href="${esc(c.url)}" target="_blank" rel="noopener">${t}</a>`;
async function carregar(desenhar) {
  const d = await (await fetch("../cursos_udemy.json")).json();
  d.cursos.sort((a, b) => b.alunos - a.alunos);
  d.temas = [...new Set(d.cursos.map(c => c.tema))]
    .map(nome => ({ nome, cursos: d.cursos.filter(c => c.tema === nome) }));
  d.horas = d.cursos.reduce((s, c) => s + c.duracao_horas, 0);
  desenhar(d);
  document.body.dataset.pronto = "1";
}
