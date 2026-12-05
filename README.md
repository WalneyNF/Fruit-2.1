<p align="center">
  <img src="wmk_engine_logo_capa.png" alt="WMK Engine — Engine de xadrez para estudar, evoluir e criar" width="100%">
</p>
<p align="center">
  <img src="wmk_engine_logo.png" alt="Logo oficial WMK Engine" width="220">
</p>

# WMK Engine ♞

**Engine de xadrez para estudar, evoluir e criar.**

Projeto de Walney Moreira Klein, derivado da Fruit 2.1 (2005), de Fabien Letouzey, sob GPL-2.0-or-later.

## O projeto
Laboratório aberto de C++, algoritmos de busca, avaliação posicional, personalidades e integração com outras ferramentas de xadrez.

## Compilação e uso
Acesse [GitHub Actions](https://github.com/WalneyNF/WMK-Engine/actions). A versão inicial modernizada foi compilada para Windows x64 e testada no Arena. A nova identificação WMK Engine 1.0.0 está em desenvolvimento na [branch de compilação](https://github.com/WalneyNF/WMK-Engine/tree/wmk/github-actions-build). Baixe somente artefatos de execuções aprovadas, extraia e cadastre o executável como UCI.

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
