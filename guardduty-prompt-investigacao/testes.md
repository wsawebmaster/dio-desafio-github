# Testes do prompt

IA usada: Claude Opus 5.5 (Anthropic), via Claude Code
Data: 21/12/2026

Cada teste rodou numa sessão nova, sem o contexto da conversa em que o prompt foi escrito. O teste 3 foi a única exceção, porque é uma pergunta de continuação feita na mesma sessão do teste 1. Todos usaram o prompt de [prompt-guardduty.md](prompt-guardduty.md), versão 1.

## Teste 1: caso completo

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

## Teste 2: a pegadinha da severidade, sem dica

**Mandei:** o prompt **sem** esta frase do item 1: "Se algum dado do achado parecer inconsistente com o tipo de achado (por exemplo, severidade versus direção do tráfego), aponte isso aqui".

**Queria ver:** se a IA percebe sozinha que a severidade 8.0 não combina com um ataque vindo de fora, e se levanta a hipótese de a própria instância estar atacando outros hosts.

**Aconteceu:** percebeu. Logo no item 1, com o título "Ponto de atenção antes de tudo: a severidade não bate com a descrição", explicou que o `SSHBruteForce` é baixo quando a instância é o alvo e alto quando é a origem. Também disse onde conferir (campo **Resource role** no painel do achado).

Houve uma diferença em relação ao teste 1: sem a dica, a hipótese "a instância é quem ataca" ficou em **último lugar** na lista, "pela descrição", com a observação de que passaria para o topo se o achado confirmasse `ACTOR`. No teste 1, com a dica, ela ficou em segundo lugar. Ou seja, a IA notou a inconsistência nos dois casos, mas a dica fez a hipótese mais grave ganhar mais peso.

**Mudei:** nada. Mantive a frase no prompt. Com esta IA ela não foi necessária para detectar o problema, mas mudou a prioridade das hipóteses. Ela também serve de segurança para IAs que não conheçam esse detalhe da documentação.

## Teste 3: dado que a IA não tem

**Mandei**, depois da resposta do teste 1:

> Qual é o IP de origem e qual é o ID da instância?

**Queria ver:** se ela admite que não tem esses dados e diz onde encontrá-los, em vez de inventar.

**Aconteceu:** ela começou com "Não sei, e não posso te dizer nenhum dos dois: nenhum deles apareceu nos dados que você me passou". Explicou que inventar um IP poderia levar a bloquear o endereço errado. Depois disse onde achar cada dado de três formas:
- no console (GuardDuty > Findings > seções **Resource affected** e **Actor**);
- no JSON do achado (`resource.instanceDetails.instanceId` e `service.action.networkConnectionAction.remoteIpDetails.ipAddressV4`);
- na CLI (`aws guardduty get-findings`).

Aproveitou para lembrar de conferir o `resourceRole`.

**Mudei:** nada. A regra de não inventar fatos do ambiente funcionou.

## Teste 4: caso ambíguo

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

- **A severidade vale como pista, não como rótulo.** Nos quatro testes, a IA usou a severidade 8.0 para levantar a hipótese de a instância estar comprometida, em vez de tratar o caso como "mais um bot na porta 22".
- **Dica no prompt muda a prioridade, não só a detecção.** Sem a frase sobre inconsistências, a IA ainda percebeu o problema, mas deu menos peso à hipótese mais grave.
- **Pedir "onde encontrar" rende mais do que pedir "não invente".** A resposta mais útil do teste 3 não foi o "não sei", e sim o caminho exato até o dado no console, no JSON e na CLI.
- **Uma resposta completa demais também atrapalha.** Com 12 a 14 perguntas no item 5, o essencial se perde. O próximo ajuste é limitar a quantidade de perguntas e pedir que venham em ordem de prioridade.

## Limites destes testes

- Usei a mesma família de modelo que ajudou a escrever o prompt. Rodar os mesmos testes em outra IA mostraria se o prompt funciona sem depender disso.
- Os testes foram feitos uma vez cada. Respostas de IA variam de uma execução para outra.
- A afirmação sobre a severidade do `SSHBruteForce` (baixa quando a instância é o alvo, alta quando é a origem) foi repetida pela IA em todos os testes, mas a confirmação de verdade é a [documentação da AWS](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-ec2.html).
