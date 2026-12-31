---
name: paralelo
description: Dividir trabalho entre agentes ou conversas sem um pisar no outro, com um dono por arquivo. Use antes de abrir agentes em paralelo e antes de trocar de ramo em uma pasta que outra conversa pode estar usando.
---

# Um dono por arquivo

1. Antes de começar, veja se a pasta está livre: `python <esta pasta>/conferir.py <projeto>`. Arquivo alterado sem commit ou cópia de trabalho extra indica outra conversa: não troque de ramo, não use stash e não apague nada. Trabalhe em uma cópia própria (`git worktree add`).
2. Escreva o plano em um arquivo JSON: `{"tarefa": ["arquivo ou pasta/", ...]}`.
3. Confira: `python <esta pasta>/conferir.py <projeto> --plano plano.json`. Um arquivo com dois donos: junte as tarefas ou faça uma depois da outra.
4. Cada tarefa diz o que recebe, o que entrega e como testar.
5. No fim, junte uma de cada vez e rode os testes depois de cada uma.
