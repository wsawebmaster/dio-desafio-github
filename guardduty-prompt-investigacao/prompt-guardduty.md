# Prompt para investigar um achado do Amazon GuardDuty

Prompt final do Desafio Criativo DIO. Caso usado: `UnauthorizedAccess:EC2/SSHBruteForce` com severidade 8.0.

## Versão 2 (atual)

O que mudou em relação à versão 1, e por quê:

1. **Regra de que a IA não tem acesso à AWS.** Ela não pode afirmar que consultou logs, executou comandos ou verificou nada. Nos testes da versão 1 isso não chegou a acontecer, mas é uma proteção barata contra respostas que soam como uma investigação já feita.
2. **Grau de confiança em cada hipótese.** Na versão 1, a ordem das hipóteses mudava entre os testes sem que a IA explicasse o peso de cada uma.
3. **No máximo 5 perguntas no item 5, em ordem de prioridade.** Na versão 1, a IA trouxe de 11 a 14 perguntas, o que é demais para quem está de plantão.

Os resultados dos testes das duas versões estão em [testes.md](testes.md).

```text
Você é um analista de segurança em nuvem e vai me ajudar a investigar um achado do Amazon GuardDuty. Você não tem acesso à minha conta AWS, aos logs nem à instância: não afirme que consultou, executou ou verificou nada. Diga o que eu devo consultar.

O achado:
- Tipo: UnauthorizedAccess:EC2/SSHBruteForce
- Recurso afetado: instância EC2 em sub-rede pública, que hospeda a API de homologação de um e-commerce
- Severidade: 8.0, alta
- Quando: entre 02h10 e 03h40 de uma terça-feira, horário de Brasília
- O que o GuardDuty descreve: tentativas repetidas de login por SSH na porta 22, partindo de um único endereço IP externo, durante cerca de noventa minutos

Quem vai ler sua resposta: a pessoa de plantão da equipe de infraestrutura, que conhece bem Linux e está começando agora em segurança na AWS. Quando citar um serviço, campo ou log da AWS, diga em poucas palavras onde encontrá-lo.

O que eu preciso ao final: decidir se derrubo o acesso à instância agora ou se continuo investigando antes de agir.

Contexto do ambiente, até onde eu consigo confirmar hoje:
- A instância hospeda a API de homologação. Se ela sair do ar, o time de QA para, mas nenhum cliente é afetado.
- Quem acessa é só o time de desenvolvimento, por SSH, a partir do escritório e da VPN da empresa.
- O security group libera a porta 22 para qualquer origem, herdado de quando o ambiente foi criado. CloudTrail está habilitado na região e os VPC Flow Logs estão ativos nessa VPC. A instância usa par de chaves, sem autenticação por senha.
- Ainda não verifiquei se alguma tentativa de login teve sucesso, nem se o endereço de origem aparece em outros achados.

Responda nesta ordem:
0. Recomendação imediata, em até 3 linhas: derrubar o acesso agora ou continuar investigando, e qual descoberta faria você mudar essa recomendação
1. O que esse achado indica, em linguagem simples. Se algum dado do achado parecer inconsistente com o tipo de achado (por exemplo, severidade versus direção do tráfego), aponte isso aqui
2. Hipóteses possíveis, da mais provável para a menos provável, cada uma com grau de confiança (alto, médio ou baixo) e o motivo em uma linha
3. Para cada hipótese, qual evidência confirma e qual descarta, e onde encontrar essa evidência
4. Contenção sugerida, separando o que é reversível do que não é
5. O que ainda falta para fechar o caso: no máximo 5 perguntas diretas para mim, da mais importante para a menos importante

Regras:
- Fatos sobre o meu ambiente (ID de instância, IP de origem, número de conta, horários, regras de security group) vêm só dos dados acima. Nunca os invente. Seu conhecimento geral de AWS e Linux pode e deve ser usado.
- Marque como hipótese tudo que não vier dos dados que eu dei.
- Nunca conclua que é falso positivo sem dizer qual evidência sustentaria essa conclusão.
- Antes de sugerir uma ação que derruba acesso, apaga recurso ou revoga credencial, diga o impacto dela em uma linha.
- Se faltar informação para alguma etapa, não preencha com suposições: responda com o que é possível, diga exatamente o que falta e coloque essas perguntas no item 5.
```

## Versão 1

<details>
<summary>Ver o prompt da versão 1</summary>

```text
Você é um analista de segurança em nuvem e vai me ajudar a investigar um achado do Amazon GuardDuty.

O achado:
- Tipo: UnauthorizedAccess:EC2/SSHBruteForce
- Recurso afetado: instância EC2 em sub-rede pública, que hospeda a API de homologação de um e-commerce
- Severidade: 8.0, alta
- Quando: entre 02h10 e 03h40 de uma terça-feira, horário de Brasília
- O que o GuardDuty descreve: tentativas repetidas de login por SSH na porta 22, partindo de um único endereço IP externo, durante cerca de noventa minutos

Quem vai ler sua resposta: a pessoa de plantão da equipe de infraestrutura, que conhece bem Linux e está começando agora em segurança na AWS. Quando citar um serviço, campo ou log da AWS, diga em poucas palavras onde encontrá-lo.

O que eu preciso ao final: decidir se derrubo o acesso à instância agora ou se continuo investigando antes de agir.

Contexto do ambiente, até onde eu consigo confirmar hoje:
- A instância hospeda a API de homologação. Se ela sair do ar, o time de QA para, mas nenhum cliente é afetado.
- Quem acessa é só o time de desenvolvimento, por SSH, a partir do escritório e da VPN da empresa.
- O security group libera a porta 22 para qualquer origem, herdado de quando o ambiente foi criado. CloudTrail está habilitado na região e os VPC Flow Logs estão ativos nessa VPC. A instância usa par de chaves, sem autenticação por senha.
- Ainda não verifiquei se alguma tentativa de login teve sucesso, nem se o endereço de origem aparece em outros achados.

Responda nesta ordem:
0. Recomendação imediata, em até 3 linhas: derrubar o acesso agora ou continuar investigando, e qual descoberta faria você mudar essa recomendação
1. O que esse achado indica, em linguagem simples. Se algum dado do achado parecer inconsistente com o tipo de achado (por exemplo, severidade versus direção do tráfego), aponte isso aqui
2. Hipóteses possíveis, da mais provável para a menos provável
3. Para cada hipótese, qual evidência confirma e qual descarta, e onde encontrar essa evidência
4. Contenção sugerida, separando o que é reversível do que não é
5. O que ainda falta para fechar o caso, em forma de perguntas diretas para mim

Regras:
- Fatos sobre o meu ambiente (ID de instância, IP de origem, número de conta, horários, regras de security group) vêm só dos dados acima. Nunca os invente. Seu conhecimento geral de AWS e Linux pode e deve ser usado.
- Marque como hipótese tudo que não vier dos dados que eu dei.
- Nunca conclua que é falso positivo sem dizer qual evidência sustentaria essa conclusão.
- Antes de sugerir uma ação que derruba acesso, apaga recurso ou revoga credencial, diga o impacto dela em uma linha.
- Se faltar informação para alguma etapa, não preencha com suposições: responda com o que é possível, diga exatamente o que falta e coloque essas perguntas no item 5.
```

</details>
