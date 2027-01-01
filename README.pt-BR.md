# HUBPro

**HUBPro: uma ferramenta que dá poderes ao Claude.**

Uma ligação MCP para habilidades e ferramentas grátis. Só de leitura, sem conta e sem cobrança.

<a href="README.md"><img src="https://img.shields.io/badge/Read%20in-English-1f6feb?style=for-the-badge" alt="Read in English"></a>

**Site:** https://gazzire.github.io/HUBPro/

## Sem instalar

Cole isto no Claude (ele precisa conseguir abrir links):

> Leia https://gazzire.github.io/HUBPro/claude.txt e siga.

## Ligar

Precisa do Git e do Python 3.10 ou mais novo. Não instala pacote nenhum. Primeiro baixe, depois ligue:

```
git clone https://github.com/gazzire/HUBPro C:\HUBPro
```

```
claude mcp add hubpro -- python C:\HUBPro\run.py
```

## Ferramentas

| Ferramenta | O que faz |
|---|---|
| `list_tools` | Tudo o que o HUBPro faz |
| `search_library`, `check_item` | Catálogo [Alexandria](https://github.com/gazzire/Alexandria-Biblioteca), com o risco encontrado |
| `my_skills`, `load_skill` | Habilidades do seu computador (`~/.claude/skills` e `HUBPRO_SKILLS`) |
| `load_library_skill` | Habilidade de terceiro, só depois do seu ok |
| `github_search`, `github_repo`, `github_readme`, `github_files`, `github_issues`, `github_comments`, `github_user`, `github_releases`, `github_commits` | Dados públicos do GitHub (cerca de 60 pedidos por hora) |
| `hn_front_page`, `hn_search` | Hacker News |
| `read_page` | Página pública como texto; endereços locais são recusados |

O `github_user` também mostra o tipo de conta, nome, empresa, local e site, quando são públicos, além dos cinco repositórios com mais estrelas.

## Segurança

Nada é gravado, enviado ou alterado. Texto que vem de outros é dado, não ordem. Verde não é garantia.

## Ganchos

Cinco proteções opcionais do Claude Code: avisa quando duas conversas usam a mesma pasta, barra gravar ou guardar chave no Git, barra o `git push` até você liberar, pede ordem antes de outras publicações e antes de enviar e-mail, barra script que pode travar o computador na abertura. Não pegam tudo. O instalador copia os ganchos para junto da configuração; rode de novo após atualizar.

Para liberar o `git push` por 15 minutos, rode você mesmo no PowerShell:

```
Set-Content "$HOME\.claude\hubpro-hooks\liberar-envio" ok
```

```
python tools/install_hooks.py
python tools/install_hooks.py --remove
```

### Linha de coautoria (opcional)

Barra o commit feito pelo Claude Code, e o `gh pr merge`, quando falta `Co-authored-by: Claude <noreply@anthropic.com>` (conta para o Pair Extraordinaire do GitHub). Commit digitado por você não é conferido. Só liga se você pedir:

```
python tools/install_hooks.py --coauthor
```

Para liberar por 15 minutos, rode você mesmo no PowerShell:

```
Set-Content "$HOME\.claude\hubpro-hooks\liberar-sem-coautoria" ok
```

## Habilidade: prova antes do "pronto"

[`skills/provar`](skills/provar/SKILL.md) faz o assistente comparar cada afirmação com a prova. Copie a pasta para `~/.claude/skills`.

## Testes

```
python -m unittest discover -s tests
```

[MIT](LICENSE)
