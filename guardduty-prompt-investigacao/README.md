# Desafio Criativo DIO: do alerta à resposta

Esta é a minha entrega do Desafio Criativo da trilha AWS Cibersegurança da DIO. O objetivo é montar um prompt que pegue um achado do Amazon GuardDuty e o transforme numa investigação de verdade: hipóteses, evidências para checar e uma decisão que dê para justificar.

Engenheiro de Software Full Stack com mais de 6 anos de experiência em sistemas corporativos, APIs REST e automação de processos. Atuação sólida em C#, Java, Node.js, PHP, Angular e TypeScript, com uso de IA Generativa para otimização de código e aceleração de entregas.

## O caso escolhido

`UnauthorizedAccess:EC2/SSHBruteForce` numa instância EC2 de homologação, em sub-rede pública, com a porta 22 aberta para a internet.

À primeira vista é o caso mais básico possível. Mas há um detalhe: o achado veio com **severidade 8.0 (alta)**.

Pela documentação da AWS, esse tipo de achado tem:

- **severidade baixa** quando a instância é o **alvo** da força bruta;
- **severidade alta** quando a própria instância é a **origem** do ataque, ou seja, quando ela está tentando entrar via SSH em outros hosts.

A descrição do cenário fala em tentativas vindas de um IP externo, mas a severidade sugere que a máquina pode já estar comprometida e atacando outros hosts. As duas leituras levam a decisões bem diferentes:

| Leitura | O que significa | Decisão provável |
|---|---|---|
| A instância é o alvo | Mais um bot varrendo a porta 22. Com login só por chave, o risco é baixo | Fechar a porta 22 para a internet e seguir investigando |
| A instância é a origem | A máquina provavelmente já foi invadida | Isolar a instância agora e preservar evidências |

Eu quis testar se a IA percebe essa inconsistência ou se responde no automático com "bloqueie a porta 22 e pronto".

O cenário é fictício. Nenhum dado aqui vem de conta real.

## Como o prompt está montado

O prompt está em [prompt-guardduty.md](prompt-guardduty.md) e tem quatro partes:

1. **O achado e quem vai ler.** Tipo, recurso, severidade, horário e o que o GuardDuty descreve. Deixo claro que quem lê é o plantonista de infraestrutura: domina Linux, mas está começando em segurança na AWS. Por isso peço que a IA diga onde fica cada log ou campo que citar.
2. **O contexto do ambiente.** O que eu consigo confirmar e, principalmente, o que ainda não verifiquei. Sem essa parte, a IA preenche as lacunas por conta própria.
3. **A ordem da resposta.** A **recomendação vem primeiro** (item 0), porque às três da manhã quem está de plantão precisa saber o que fazer antes de ler o resto. Depois vêm o que o achado indica, as hipóteses, as evidências com o lugar onde procurar, a contenção (reversível ou não) e o que falta para fechar o caso.
4. **As regras.** Não inventar fatos do ambiente (IP, ID de instância, conta, horário, regra de security group), marcar o que é hipótese, não concluir "falso positivo" sem evidência e avisar o impacto antes de sugerir qualquer ação que derrube acesso.

### Decisões que tomei

- **Os fatos do ambiente ficam separados do conhecimento técnico.** "Use apenas os dados que eu forneci" seria amplo demais, porque impediria a IA de usar o que sabe de AWS e Linux, e as hipóteses dependem disso. A regra vale só para os fatos do meu ambiente.
- **Faltar dado não trava a resposta.** Uma regra do tipo "pergunte antes de responder" faria a IA devolver só perguntas. O prompt pede a análise com o que existe e deixa as perguntas para o fim.
- **A IA deve apontar inconsistências.** O item 1 pede que ela diga se algum dado do achado não combina com o tipo de achado. Testei também sem essa dica (veja o teste 2).
- **Cada hipótese vem com grau de confiança e motivo.** Isso obriga a IA a pesar a evidência em vez de só listar possibilidades.
- **No máximo 5 perguntas no fim, em ordem de prioridade.** Para quem está de plantão, uma lista longa esconde o essencial.
- **A IA não tem acesso à AWS.** O prompt diz isso explicitamente, para que ela não escreva como se já tivesse consultado logs ou executado comandos.

## Testes

Rodei quatro testes usando Claude e registrei os resultados em [testes.md](testes.md): caso completo, a pegadinha da severidade sem a dica, uma pergunta sobre dados que a IA não tem e um caso ambíguo.

O ponto ainda fraco: quando o contexto traz uma explicação plausível (um desenvolvedor dizendo que rodou um script com a chave errada), a IA reduz demais o peso da hipótese mais grave. O próximo ajuste seria pedir que ela ordene as verificações pelo impacto, e não só pela probabilidade.

## Como usar

1. Copie o prompt de [prompt-guardduty.md](prompt-guardduty.md).
2. Troque os dados do achado e do ambiente pelos do seu caso.
3. Antes de colar na IA, abra o achado no console do GuardDuty e confira no JSON o campo `resourceRole`: `TARGET` quer dizer que a instância foi atacada, `ACTOR` quer dizer que ela atacou. Se puder, acrescente esse dado ao prompt.
4. Se a IA responder fora da ordem ou inventar dado, quase sempre é uma regra que está faltando no prompt.

## Referências

- [Tipos de achado do GuardDuty para EC2](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-ec2.html)
- [Níveis de severidade do GuardDuty](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html)
