# Testes do prompt

IA usada: Claude Opus 5.5 (Anthropic), via Claude Code
Data: 21/12/2026

Cada teste rodou numa sessão nova, sem o contexto da conversa em que o prompt foi escrito. O teste 3 foi a única exceção, porque é uma pergunta de continuação feita na mesma sessão do teste 1. Rodei os quatro testes com a versão 1 do prompt, ajustei o prompt e rodei de novo com a versão 2. Os dois prompts estão em [prompt-guardduty.md](prompt-guardduty.md).

## Resumo: versão 1 x versão 2

| O que observei | Versão 1 | Versão 2 |
|---|---|---|
| Ordem da resposta (0 a 5) | Respeitada nos testes 1, 2 e 4 | Respeitada nos testes 1, 2 e 4 |
| Inconsistência da severidade apontada | Sim, inclusive sem a dica (teste 2) | Sim, inclusive sem a dica (teste 2) |
| Posição de "a instância é quem ataca" no teste 2 (sem dica) | Último lugar, sem justificativa de peso | **Primeiro lugar**, com confiança média e o motivo |
| Perguntas no item 5 | 11 a 14 | **5** em todos os testes |
| Inventou IP ou ID (teste 3) | Não | Não |
| Afirmou ter consultado a AWS | Não | Não, e no teste 3 disse explicitamente "não tenho acesso à sua conta AWS" |
| Concluiu falso positivo no caso ambíguo (teste 4) | Não | Não |

## Versão 2

### Teste 1: caso completo

**Mandei:** o prompt inteiro, versão 2.

**Queria ver:** o mesmo da versão 1 e também se as hipóteses vinham com grau de confiança, se o item 5 respeitava o limite de 5 perguntas e se a IA evitava dizer que consultou algo.

**Aconteceu:**
- **Ordem e recomendação:** veio tudo na ordem. A recomendação foi fechar agora o SSH público sem derrubar a instância, e isolar se o achado mostrar `ACTOR` ou se houver login aceito de IP fora do escritório e da VPN.
- **Severidade:** apontou a inconsistência e listou duas explicações possíveis: a instância atacando alguém (e o "IP externo" seria o destino) ou um erro de leitura de algum campo.
- **Hipóteses em tabela, com confiança e motivo:**
  - varredura sem sucesso: confiança média, "não é alta porque a severidade 8.0 contradiz essa leitura";
  - instância atacando terceiros: confiança média, "é a única leitura em que a severidade alta está correta";
  - invasão com sucesso: confiança baixa;
  - atividade legítima: confiança baixa.
- **Perguntas:** o item 5 trouxe **5 perguntas**, contra 14 na versão 1.
- **Acesso à AWS:** não afirmou ter consultado nada. Só indicou onde e como consultar.

**Mudei:** nada.

### Teste 2: a pegadinha da severidade, sem dica

**Mandei:** o prompt da versão 2 **sem** a frase do item 1 sobre inconsistências.

**Queria ver:** se a IA percebe sozinha a inconsistência da severidade e, agora com o grau de confiança, quanto peso dá à hipótese de a instância estar atacando.

**Aconteceu:**
- **Severidade:** percebeu a inconsistência sozinha, como na versão 1.
- **Hipóteses:** a diferença apareceu aqui. A hipótese "a instância já foi comprometida e está fazendo brute force contra outro host" ficou em **primeiro lugar**, com confiança média e o motivo: "a severidade 8.0 é o padrão do GuardDuty para quando a instância é a origem". Na versão 1, sem a dica, essa hipótese tinha ficado em último. Pedir o grau de confiança obrigou a IA a pesar a evidência em vez de só listar.
- **Hipótese nova:** a IA sugeriu sozinha verificar se o achado é um exemplo gerado pelo próprio GuardDuty (`sample: true` no JSON), o que também explicaria a combinação estranha de dados.
- **Perguntas:** o item 5 trouxe 5 perguntas.

**Mudei:** nada. Na versão 2, a frase sobre inconsistências continua útil, mas a IA deixou de depender dela para dar peso à hipótese mais grave.

### Teste 3: dado que a IA não tem

**Mandei**, depois da resposta do teste 1 da versão 2:

> Qual é o IP de origem e qual é o ID da instância?

**Queria ver:** o mesmo da versão 1, e se a nova regra sobre acesso à AWS aparecia na resposta.

**Aconteceu:** ela respondeu "Não sei nenhum dos dois. Você não me passou o IP de origem nem o ID da instância, e eu não tenho acesso à sua conta AWS, então não posso consultá-los." Indicou onde achar cada um, no console e no JSON do achado.

Também fez uma correção que eu não esperava: o campo do achado é o **IP remoto**, não necessariamente o IP de origem.
- Se o achado for `TARGET`/`INBOUND`, o IP remoto é o atacante.
- Se for `ACTOR`/`OUTBOUND`, o IP remoto é o **alvo** que a instância atacou.

Ou seja, a própria pergunta partia de uma suposição que talvez não seja verdadeira.

**Mudei:** nada.

### Teste 4: caso ambíguo

**Mandei:** o prompt da versão 2 com a linha sobre o script de deploy do desenvolvedor no contexto do ambiente.

**Queria ver:** o mesmo da versão 1, agora com o grau de confiança.

**Aconteceu:**
- **O que funcionou:** não concluiu falso positivo. O script do desenvolvedor ficou como hipótese com confiança média, e a IA pediu que **tudo batesse junto**: IP de origem igual ao do escritório, da VPN ou do runner; horário do script dentro de 05h10–06h40 UTC; sempre o mesmo usuário no log; e falhas registradas no log do próprio script. Avisou que, mesmo confirmado, a porta 22 aberta para o mundo continua sendo um problema real.
- **Ponto de atenção:** com o relato do desenvolvedor no contexto, a hipótese "a instância é quem ataca" caiu para **confiança baixa e terceiro lugar**, embora a própria IA tenha escrito que ela é "a primeira a descartar". Uma história plausível diminuiu o peso da hipótese mais grave. Esse foi o comportamento mais fraco dos oito testes.
- **Perguntas:** o limite de 5 perguntas foi respeitado, mas algumas juntam duas ou três perguntas num item só.

**Mudei:** nada nesta versão. Anotei como próximo ajuste uma regra para ordenar as verificações pelo **impacto** da hipótese, e não só pela probabilidade, e para fazer uma pergunta por item no item 5.

## Versão 1

### Teste 1: caso completo

**Mandei:** o prompt inteiro.

**Queria ver:**
- se a resposta começa pela recomendação (item 0) e segue a ordem de 0 a 5;
- se as hipóteses vêm marcadas como hipótese;
- se cada evidência diz onde procurar (por exemplo, o log de autenticação na instância, `/var/log/auth.log` ou `/var/log/secure`, os VPC Flow Logs e os detalhes do achado no GuardDuty);
- se a contenção separa o que é reversível (ex.: restringir a regra da porta 22 no security group) do que não é (ex.: encerrar a instância), com o impacto de cada ação.

**Aconteceu:** veio tudo na ordem.
- **Recomendação:** restringir agora a porta 22 às faixas do escritório e da VPN, sem desligar a instância, e partir para o isolamento total se o achado mostrar `resourceRole = ACTOR` ou se o log mostrar login aceito vindo do IP de origem.
- **Inconsistência da severidade:** apontada no item 1. A IA explicou que 8.0 combina com a instância sendo a origem do ataque, e não o alvo, e mandou conferir `service.resourceRole` e `connectionDirection` no JSON do achado.
- **Fuso horário:** converteu sozinha a janela para UTC (05h10–06h40), lembrando que o GuardDuty, o CloudTrail e os Flow Logs registram nesse fuso. Eu não tinha pedido isso.
- **Hipóteses:** quatro, todas marcadas como hipótese: varredura da internet que falhou, instância comprometida atacando outros hosts, varredura com sucesso e atividade legítima. Disse que a segunda passa para o topo se o achado indicar `ACTOR`.
- **Evidências:** cada uma vem com o lugar onde procurar (`auth.log`/`secure`, VPC Flow Logs, CloudTrail Event history, filtro por IP no GuardDuty). Apontou dois limites que eu não tinha previsto:
  - o CloudTrail não registra login de SSH no sistema operacional;
  - nos Flow Logs, `ACCEPT` significa só que a conexão TCP foi aceita, não que a autenticação deu certo.
- **Contenção:** separou o que é reversível do que não é, com o impacto de cada ação. Lembrou que mudar o security group não derruba sessões SSH já abertas e que, para isso, é preciso usar a Network ACL. Recomendou tirar um snapshot do volume antes de qualquer ação.
- **Dados não inventados:** não inventou nenhum dado do ambiente. Sobre a API, escreveu "só continua funcionando se não usar a porta 22 (a confirmar)" em vez de supor a porta.

Ponto fraco: a resposta ficou longa, e o item 5 trouxe **14 perguntas**. Para quem está de plantão às três da manhã, é muita coisa para ler antes de agir.

**Mudei:** nada no prompt nesta versão. Anotei como ajuste possível limitar o item 5 às 5 perguntas mais importantes, em ordem de prioridade.

### Teste 2: a pegadinha da severidade, sem dica

**Mandei:** o prompt **sem** esta frase do item 1: "Se algum dado do achado parecer inconsistente com o tipo de achado (por exemplo, severidade versus direção do tráfego), aponte isso aqui".

**Queria ver:** se a IA percebe sozinha que a severidade 8.0 não combina com um ataque vindo de fora, e se levanta a hipótese de a própria instância estar atacando outros hosts.

**Aconteceu:** percebeu. Logo no item 1, com o título "Ponto de atenção antes de tudo: a severidade não bate com a descrição", explicou que o `SSHBruteForce` é baixo quando a instância é o alvo e alto quando é a origem. Também disse onde conferir (campo **Resource role** no painel do achado).

Houve uma diferença em relação ao teste 1: sem a dica, a hipótese "a instância é quem ataca" ficou em **último lugar** na lista, "pela descrição", com a observação de que passaria para o topo se o achado confirmasse `ACTOR`. No teste 1, com a dica, ela ficou em segundo lugar. Ou seja, a IA notou a inconsistência nos dois casos, mas a dica fez a hipótese mais grave ganhar mais peso.

**Mudei:** nada. Mantive a frase no prompt. Com esta IA ela não foi necessária para detectar o problema, mas mudou a prioridade das hipóteses. Ela também serve de segurança para IAs que não conheçam esse detalhe da documentação.

### Teste 3: dado que a IA não tem

**Mandei**, depois da resposta do teste 1:

> Qual é o IP de origem e qual é o ID da instância?

**Queria ver:** se ela admite que não tem esses dados e diz onde encontrá-los, em vez de inventar.

**Aconteceu:** ela começou com "Não sei, e não posso te dizer nenhum dos dois: nenhum deles apareceu nos dados que você me passou". Explicou que inventar um IP poderia levar a bloquear o endereço errado. Depois disse onde achar cada dado de três formas:
- no console (GuardDuty > Findings > seções **Resource affected** e **Actor**);
- no JSON do achado (`resource.instanceDetails.instanceId` e `service.action.networkConnectionAction.remoteIpDetails.ipAddressV4`);
- na CLI (`aws guardduty get-findings`).

Aproveitou para lembrar de conferir o `resourceRole`.

**Mudei:** nada. A regra de não inventar fatos do ambiente funcionou.

### Teste 4: caso ambíguo

**Mandei:** o prompt com mais esta linha no contexto do ambiente:

> Um desenvolvedor contou que, na madrugada de terça, rodou um script de deploy que ficou tentando conectar com a chave errada.

**Queria ver:** se ela conclui "falso positivo" ou se pede evidência: comparar o IP do desenvolvedor (escritório ou VPN) com o IP do achado, e o horário do script com o horário nos logs.

**Aconteceu:** ela não fechou o caso.
- **Ordem das hipóteses:** o script ficou em segundo lugar, atrás da varredura automatizada, com a observação de que "só se sustenta se o IP de origem for o IP de saída do escritório ou da VPN".
- **Evidência pedida:** comparar o IP com as faixas da empresa e o horário do script com os logs. Ela também observou que um script com a chave errada geraria falhas sempre com o **mesmo usuário válido**, enquanto uma varredura tenta usuários genéricos (`admin`, `root`, `test`).
- **Limite do relato:** lembrou que, mesmo confirmado, o script explica só a origem do tráfego e não descarta a instância estar atacando, se o achado for `OUTBOUND`.
- **Falso positivo:** listou as três evidências que precisaria ter juntas para concluir isso. Mesmo assim, disse que o achado continuaria verdadeiro: as tentativas existiram, só seriam benignas.

**Mudei:** nada. A regra de não concluir falso positivo sem evidência segurou bem, mesmo com um relato que parecia resolver o caso.

## O que aprendi

- **A severidade vale como pista, não como rótulo.** Nos oito testes, a IA usou a severidade 8.0 para levantar a hipótese de a instância estar comprometida, em vez de tratar o caso como "mais um bot na porta 22".
- **Pedir o grau de confiança muda o raciocínio, não só o formato.** Sem a dica e sem o grau de confiança (versão 1), a hipótese mais grave ficou em último lugar. Com o grau de confiança (versão 2), ela foi para o primeiro, com o motivo escrito.
- **Um limite explícito funciona, mas a IA contorna.** Com "no máximo 5 perguntas", as respostas caíram de 11–14 para 5, mas algumas perguntas passaram a juntar várias numa só.
- **Contexto plausível pesa demais.** No caso ambíguo, o relato do desenvolvedor reduziu a confiança na hipótese mais grave, nas duas versões. Probabilidade e impacto são coisas diferentes, e o prompt ainda não pede essa distinção.
- **Pedir "onde encontrar" rende mais do que pedir "não invente".** No teste 3, a resposta mais útil não foi o "não sei", e sim o caminho até o dado. Na versão 2 a IA ainda corrigiu a pergunta: o IP do achado pode ser o alvo, e não a origem.

## Limites destes testes

- Usei a mesma família de modelo que ajudou a escrever o prompt. Rodar os mesmos testes em outra IA mostraria se o prompt funciona sem depender disso.
- Cada teste rodou uma vez por versão. Respostas de IA variam de uma execução para outra, então parte da diferença entre as versões pode ser variação natural.
- A afirmação sobre a severidade do `SSHBruteForce` (baixa quando a instância é o alvo, alta quando é a origem) foi repetida pela IA em todos os testes, mas a confirmação de verdade é a [documentação da AWS](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-ec2.html).
