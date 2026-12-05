# WMK Engine 2.1.0 — experimental

Branch de pesquisa preservando 2.0.0. LMR seletiva opcional (desligada por padrão), re-busca em profundidade integral quando supera alpha, saída antecipada em mate em 1 exato. Não há ganho Elo comprovado. [Manual](manuais/19-busca-experimental.html).

# WMK Engine 2.0.0 — candidata a release

Engine UCI derivada da Fruit 2.1 (Fabien Letouzey), extensões de Walney Moreira Klein. GPL conforme copying.txt.

Novidades: MultiPV nativo experimental, livro guia + principal, relógio curto corrigido, API com bestmove UCI, SDK JS e Studio. Consulte [manual 2.0](manuais/18-versao-2.html). Não há alegação de ganho de Elo sem torneios. NNUE, WASM e novas podas permanecem no roadmap.

<p align="center">
  <img src="wmk_engine_logo_capa.png" alt="WMK Engine — Engine de xadrez para estudar, evoluir e criar" width="100%">
</p>
<p align="center">
  <img src="wmk_engine_logo.png" alt="Logo oficial WMK Engine" width="220">
</p>

# WMK Engine ♞

**Engine de xadrez para estudar, evoluir e criar.**

Projeto de Walney Moreira Klein, derivado da Fruit 2.1 (2005), de Fabien Letouzey, sob GPL-2.0-or-later.

## ♞ Download — WMK Engine 1.0.0

[![WMK Engine 1.0.0](https://img.shields.io/badge/Windows%20x64-1.0.0-26734d)](https://github.com/WalneyNF/WMK-Engine/releases/tag/1.0.0)

A primeira edição pública experimental está disponível no GitHub Releases, marcada como **pré-release**.

- **[Baixar WMK-Engine-1.0.0-Windows-x64.zip (4,19 MB)](https://github.com/WalneyNF/WMK-Engine/releases/download/1.0.0/WMK-Engine-1.0.0-Windows-x64.zip)**
- [Página da versão 1.0.0](https://github.com/WalneyNF/WMK-Engine/releases/tag/1.0.0)
- [Todas as versões](https://github.com/WalneyNF/WMK-Engine/releases)

### Recursos da linha 1.0

- Núcleo C++ derivado da Fruit 2.1, modernizado para Windows x64.
- Comunicação UCI, análise FEN, variantes, avaliação e melhor lance.
- 20 opções UCI, com parâmetros de busca e avaliação traduzidos para português.
- Livros de abertura Polyglot.
- Laboratório HTTP/JSON com FastAPI, interface web e painéis flutuantes.
- Tela Levels Lab inspirada no Arena: tempo por lance, profundidade, relógio Blitz, nós, mate e limite experimental de força.
- API JSON converte os níveis em limites UCI; manual 17 explica os campos, exemplos e limitações.
- Academia com manuais HTML em português, exemplos e exercícios.

### Instalação e primeiros testes

1. Baixe o ZIP compilado acima e extraia em uma pasta de sua escolha.
2. No Arena Chess GUI, cadastre o executável `wmk-engine.exe` como engine UCI.
3. Para testar pelo PowerShell, abra a pasta do executável, execute `.\wmk-engine.exe` e digite `uci`. Aguarde `uciok`.
4. Para o laboratório web, quando presente no pacote, execute `INSTALAR-API.bat` (Python 3.10+) e `INICIAR-API.bat`. Abra http://127.0.0.1:8788 e utilize o token exibido no terminal.
5. Para estudar, abra `manuais/index.html` no navegador. O [Manual 09 da API](https://github.com/WalneyNF/WMK-Engine/blob/wmk/github-actions-build/manuais/09-api-web.html), o [Manual 17 — Levels na aplicação](https://github.com/WalneyNF/WMK-Engine/blob/wmk/github-actions-build/manuais/17-levels-aplicacao.html) e a [tela Levels Lab](https://github.com/WalneyNF/WMK-Engine/blob/wmk/github-actions-build/api/web/levels.html) estão na branch de desenvolvimento.

**Atenção:** esta é uma pré-release educacional, não uma versão de força comprovada por Elo. Os recursos mais recentes do laboratório podem variar conforme o pacote. O botão Code → Download ZIP baixa fontes, não o executável compilado.

## O projeto
Laboratório aberto de C++, algoritmos de busca, avaliação posicional, personalidades e integração com outras ferramentas de xadrez.

## Compilação e uso
Acesse [GitHub Actions](https://github.com/WalneyNF/WMK-Engine/actions). A versão inicial modernizada foi compilada para Windows x64 e testada no Arena. A nova identificação WMK Engine 1.0.0 está em desenvolvimento na [branch de compilação](https://github.com/WalneyNF/WMK-Engine/tree/wmk/github-actions-build). Para a versão pública, utilize o link de Releases acima. Os artefatos de execuções aprovadas em Actions são builds de desenvolvimento.

## Licença e créditos
- Fruit 2.1: Copyright 2004–2005 Fabien Letouzey.
- Extensões WMK e projeto educacional: Walney Moreira Klein.
- Licença GPL versão 2 ou posterior: [aviso original](readme.txt), [texto da GPL](copying.txt).
- É permitido estudar, modificar, vender e redistribuir o programa, desde que sejam respeitadas as condições da GPL, inclusive a disponibilização dos fontes correspondentes ao distribuir binários. Não substitua a licença original por MIT ou licença proprietária.

## Identidade visual

- [Logo oficial](wmk_engine_logo.png)
- [Capa para redes sociais](wmk_engine_logo_capa.png)

## Academia e manuais HTML

Acesse o [índice dos manuais](manuais/index.html) após clonar ou baixar o projeto e abrir o arquivo no navegador. O GitHub exibe os fontes HTML; para a versão visual, abra localmente.

## Próximas etapas
Documentação HTML em português, testes de regressão, personalidades JSON, avaliação explicável e integração com a EVA.

A WMK Engine é um derivado da Fruit, não uma engine criada integralmente do zero.

## Laboratório API (experimental)
Execute `INSTALAR-API.bat` e `INICIAR-API.bat`. Consulte [Manual 09](manuais/09-api-web.html). Requer executável WMK compilado e Python 3.10+.

## Download do executável Windows

**Não use Code → Download ZIP para obter o executável.** Esse ZIP contém os fontes. Baixe o artefato de uma execução aprovada em [Actions](https://github.com/WalneyNF/WMK-Engine/actions), extraia também o ZIP interno e execute `wmk-engine.exe`. O executável legado da Fruit foi retirado da árvore atual; permanece no histórico Git para referência. O pacote oficial contém apenas `wmk-engine.exe`.
