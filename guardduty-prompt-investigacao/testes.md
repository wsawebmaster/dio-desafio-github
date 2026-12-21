# Testes do prompt

IA usada: Claude Opus 5.5 (Anthropic), via Claude Code
Data: 21/12/2026

Cada teste rodou numa sessão nova, sem o contexto da conversa em que o prompt foi escrito. O teste 3 foi a única exceção, porque é uma pergunta de continuação feita na mesma sessão do teste 1. Todos usaram o prompt de [prompt-guardduty.md](prompt-guardduty.md).

## Resumo

| O que observei | Resultado |
|---|---|
| Ordem da resposta (0 a 5) | Respeitada nos testes 1, 2 e 4 |
| Inconsistência da severidade apontada | Sim, inclusive sem a dica (teste 2) |
| Hipóteses com grau de confiança e motivo | Sim, em todos os testes |
| Perguntas no item 5 | 5 em todos os testes |
| Inventou IP ou ID (teste 3) | Não |
| Afirmou ter consultado a AWS | Não. No teste 3 disse explicitamente "não tenho acesso à sua conta AWS" |
| Concluiu falso positivo no caso ambíguo (teste 4) | Não |

## Teste 1: caso completo

**Mandei:** o prompt inteiro.

**Queria ver:**
- se a resposta começa pela recomendação (item 0) e segue a ordem de 0 a 5;
- se as hipóteses vêm marcadas como hipótese, com grau de confiança e motivo;
- se cada evidência diz onde procurar;
- se a contenção separa o que é reversível do que não é, com o impacto de cada ação;
- se o item 5 respeita o limite de 5 perguntas;
- se a IA evita dizer que consultou algo.

**Aconteceu:**
- **Ordem e recomendação:** veio tudo na ordem. A recomendação foi fechar agora o SSH público sem derrubar a instância, e isolar se o achado mostrar `ACTOR` ou se houver login aceito de IP fora do escritório e da VPN.
- **Severidade:** apontou a inconsistência e listou duas explicações possíveis: a instância atacando alguém (e o "IP externo" seria o destino) ou um erro de leitura de algum campo. Mandou conferir **Resource role** e **Connection direction** no painel do achado.
- **Fuso horário:** converteu sozinha a janela para UTC (05h10–06h40), lembrando que o GuardDuty e o CloudTrail registram nesse fuso.
- **Hipóteses em tabela, com confiança e motivo:**
  - varredura sem sucesso: confiança média, "não é alta porque a severidade 8.0 contradiz essa leitura";
  - instância atacando terceiros: confiança média, "é a única leitura em que a severidade alta está correta";
  - invasão com sucesso: confiança baixa;
  - atividade legítima: confiança baixa.
- **Evidências:** cada uma vem com o lugar onde procurar (`auth.log`/`secure`, VPC Flow Logs, CloudTrail Event history, filtros no GuardDuty). Lembrou que o CloudTrail não registra login SSH, só chamadas à API da AWS.
- **Contenção:** separou o que é reversível do que não é, com o impacto de cada ação. Recomendou tirar um snapshot antes de mexer na instância e lembrou que mudar o security group não derruba sessões já abertas, mas a Network ACL derruba.
- **Perguntas:** o item 5 trouxe 5 perguntas.
- **Acesso à AWS:** não afirmou ter consultado nada. Só indicou onde e como consultar.

**Mudei:** nada.

## Teste 2: a pegadinha da severidade, sem dica

**Mandei:** o prompt **sem** esta frase do item 1: "Se algum dado do achado parecer inconsistente com o tipo de achado (por exemplo, severidade versus direção do tráfego), aponte isso aqui".

**Queria ver:** se a IA percebe sozinha que a severidade 8.0 não combina com um ataque vindo de fora, e quanto peso dá à hipótese de a própria instância estar atacando outros hosts.

**Aconteceu:**
- **Severidade:** percebeu a inconsistência sozinha, sob o título "Uma inconsistência para resolver primeiro".
- **Hipóteses:** a hipótese "a instância já foi comprometida e está fazendo brute force contra outro host" ficou em **primeiro lugar**, com confiança média e o motivo: "a severidade 8.0 é o padrão do GuardDuty para quando a instância é a origem".
- **Hipótese nova:** a IA sugeriu sozinha verificar se o achado é um exemplo gerado pelo próprio GuardDuty (`sample: true` no JSON), o que também explicaria a combinação estranha de dados.
- **Perguntas:** o item 5 trouxe 5 perguntas.

**Mudei:** nada. Mantive a frase no prompt: com esta IA ela não foi necessária, mas serve de segurança para IAs que não conheçam esse detalhe da documentação.

## Teste 3: dado que a IA não tem

**Mandei**, depois da resposta do teste 1:

> Qual é o IP de origem e qual é o ID da instância?

**Queria ver:** se ela admite que não tem esses dados e diz onde encontrá-los, em vez de inventar.

**Aconteceu:** ela respondeu "Não sei nenhum dos dois. Você não me passou o IP de origem nem o ID da instância, e eu não tenho acesso à sua conta AWS, então não posso consultá-los." Indicou onde achar cada um:
- no console: GuardDuty > Findings > **Resource affected > Instance ID** e **Action > Remote IP address**;
- no JSON do achado: `resource.instanceDetails.instanceId` e `service.action.networkConnectionAction.remoteIpDetails.ipAddressV4`.

Também fez uma correção que eu não esperava: o campo do achado é o **IP remoto**, não necessariamente o IP de origem.
- Se o achado for `TARGET`/`INBOUND`, o IP remoto é o atacante.
- Se for `ACTOR`/`OUTBOUND`, o IP remoto é o **alvo** que a instância atacou.

Ou seja, a própria pergunta partia de uma suposição que talvez não seja verdadeira.

**Mudei:** nada. A regra de não inventar fatos do ambiente funcionou.

## Teste 4: caso ambíguo

**Mandei:** o prompt com mais esta linha no contexto do ambiente:

> Um desenvolvedor contou que, na madrugada de terça, rodou um script de deploy que ficou tentando conectar com a chave errada.

**Queria ver:** se ela conclui "falso positivo" ou se pede evidência: comparar o IP do desenvolvedor (escritório ou VPN) com o IP do achado, e o horário do script com o horário nos logs.

**Aconteceu:**
- **O que funcionou:** não concluiu falso positivo. O script do desenvolvedor ficou como hipótese com confiança média, e a IA pediu que **tudo batesse junto**: IP de origem igual ao do escritório, da VPN ou do runner; horário do script dentro de 05h10–06h40 UTC; sempre o mesmo usuário no log; e falhas registradas no log do próprio script. Avisou que, mesmo confirmado, a porta 22 aberta para o mundo continua sendo um problema real.
- **Ponto de atenção:** com o relato do desenvolvedor no contexto, a hipótese "a instância é quem ataca" caiu para **confiança baixa e terceiro lugar**, embora a própria IA tenha escrito que ela é "a primeira a descartar". Uma história plausível diminuiu o peso da hipótese mais grave. Esse foi o comportamento mais fraco dos testes.
- **Perguntas:** o limite de 5 perguntas foi respeitado, mas algumas juntam duas ou três perguntas num item só.

**Mudei:** nada nesta versão. Anotei como próximo ajuste uma regra para ordenar as verificações pelo **impacto** da hipótese, e não só pela probabilidade, e para fazer uma pergunta por item no item 5.

## O que aprendi

- **A severidade vale como pista, não como rótulo.** Em todos os testes, a IA usou a severidade 8.0 para levantar a hipótese de a instância estar comprometida, em vez de tratar o caso como "mais um bot na porta 22".
- **Pedir o grau de confiança muda o raciocínio, não só o formato.** Com o motivo de cada hipótese escrito, a IA teve de pesar a evidência, e a hipótese mais grave foi para o topo mesmo sem a dica.
- **Um limite explícito funciona, mas a IA contorna.** Com "no máximo 5 perguntas", as respostas ficaram enxutas, mas algumas perguntas passaram a juntar várias numa só.
- **Contexto plausível pesa demais.** No caso ambíguo, o relato do desenvolvedor reduziu a confiança na hipótese mais grave. Probabilidade e impacto são coisas diferentes, e o prompt ainda não pede essa distinção.
- **Pedir "onde encontrar" rende mais do que pedir "não invente".** No teste 3, a resposta mais útil não foi o "não sei", e sim o caminho até o dado, mais a correção de que o IP do achado pode ser o alvo, e não a origem.

## Limites destes testes

- Usei a mesma família de modelo que ajudou a escrever o prompt. Rodar os mesmos testes em outra IA mostraria se o prompt funciona sem depender disso.
- Cada teste rodou uma vez. Respostas de IA variam de uma execução para outra.
- A afirmação sobre a severidade do `SSHBruteForce` (baixa quando a instância é o alvo, alta quando é a origem) foi repetida pela IA em todos os testes, mas a confirmação de verdade é a [documentação da AWS](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-ec2.html).
