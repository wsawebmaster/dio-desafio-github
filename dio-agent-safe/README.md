# 🤖 DIO Agent

> Seu mentor com Inteligência Artificial para aprender mais e melhor na [DIO](https://dio.me).

O **DIO Agent** é um agente de IA que acompanha você na sua jornada de estudos. Ele conhece as experiências da DIO (Bootcamps, Formações, Cursos, Desafios e muito mais) e ajuda você a estudar, praticar e planejar a sua carreira.

Você não precisa saber programar nem instalar nada complicado. Em **3 passos**, o seu mentor está pronto para usar.

---

## ✨ Três palavras para começar

- 🧠 **Agente de IA:** um chatbot responde perguntas. Um *agente* vai além: lê, planeja e executa passos para ajudar você a alcançar um objetivo. É a diferença entre alguém que explica o caminho e alguém que caminha junto com você.
- 🖥️ **Harness:** é o programa onde o agente roda. O agente é o mentor, e o harness é a sala onde vocês se encontram. O mesmo mentor atende em salas diferentes, por isso o DIO Agent funciona em vários harnesses.
- 🧩 **Skill:** é uma habilidade do agente, descrita em um guia passo a passo. Você não precisa chamar a skill: o agente percebe o que você precisa e usa a certa sozinho.

Esses e outros termos estão no [Glossário](docs/glossary.md).

---

## 🚀 Comece em 3 passos

### 1️⃣ Instale um harness

Recomendamos o **Google Antigravity**, que tem limites de uso generosos para quem está começando. Mas qualquer harness da lista funciona: escolha um e siga a instalação da documentação oficial dele.

| Harness | Documentação oficial |
|---------|----------------------|
| Google Antigravity (recomendado) | https://antigravity.google/docs |
| Claude Code | https://code.claude.com/docs |
| Codex | https://developers.openai.com/codex |
| OpenCode | https://opencode.ai/docs |
| Hermes | https://hermes-agent.nousresearch.com/docs |

### 2️⃣ Baixe o DIO Agent e abra no harness

Baixe este repositório do jeito mais simples para você:

- **Com Git:** no terminal, rode `git clone https://github.com/digitalinnovationone/dio-agent.git`
- **Sem Git:** no topo desta página, clique no botão verde **Code**, depois em **Download ZIP**, e extraia a pasta.

Depois, abra no harness a pasta do projeto, a que tem o arquivo `AGENTS.md` (pelo Git, ela se chama `dio-agent`; pelo .zip, `dio-agent-main`). O harness lê esse arquivo sozinho, e o agente já sabe quem é: o seu mentor de estudos da DIO.

### 3️⃣ Converse

Fale naturalmente, com as suas palavras. Nas primeiras vezes, vale usar um dos [modelos de prompt](#-modelos-de-prompt) abaixo: quanto mais contexto você dá, melhor o agente ajuda.

---

## 🧩 As skills do agente

| Skill | Para que serve | Experimente pedir |
|-------|----------------|-------------------|
| [Plano de estudos](skills/study-plan/SKILL.md) | Organiza o que estudar, em que ordem e em quanto tempo | "Quero concluir este Bootcamp em 2 meses, me ajuda?" |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Conduz você até a solução de um desafio, sem dar a resposta pronta | "Travei nesse desafio, me ajuda?" |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Explica conceitos de forma simples, com analogias e exemplos | "Não entendi o que é uma API." |
| [Pesquisa na web](skills/web-search/SKILL.md) | Responde dúvidas atuais (versões, lançamentos, mercado) com fontes citadas | "Qual a versão estável do Node hoje?" |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Dá feedback sobre o seu portfólio e GitHub antes de buscar vagas | "O que falta no meu GitHub para uma vaga júnior?" |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Ajuda você a escolher o próximo passo na Carreira AI Builder | "Qual Formação AI Builder combina comigo?" |
| [Análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) | Ajuda você a encontrar, entender e corrigir falhas de segurança em código e laboratórios seus | "Meu login tem alguma falha de segurança?" |

A pesquisa na web usa a busca do seu harness. Se ele não tiver busca própria, veja [como conectar o You.com](docs/youcom-mcp.md), que tem uma opção gratuita.

---

## 📝 Modelos de prompt

Copie, preencha o que está entre colchetes e envie. Não precisa de formato perfeito: o agente pede mais detalhes se precisar.

**🗺️ Plano de estudos**

```
Quero montar um plano de estudos.
- Meu objetivo: [ex: ser dev back-end, concluir um Bootcamp]
- O que quero fazer na DIO: [link ou nome do Bootcamp, Formação, Aceleração ou Carreira]
- O que já tenho: [um plano de ação ou de estudos, se tiver]
- Meu nível hoje: [iniciante, intermediário, avançado]
- Tempo disponível: [ex: 1 hora por dia, de segunda a sexta]
```

**🔓 Destravar desafio**

```
Estou travado em um Desafio de [Código, Projeto ou Criativo] da DIO.
- O que o desafio pede: [cole o enunciado ou, no Desafio de Projeto, o link do repositório do desafio]
- Onde eu travei: [explique o ponto da dificuldade]
- Meu código ou repositório: [cole o código ou o link, se tiver]
Me ajuda a destravar sem dar a resposta pronta.
```

**💡 Explicar conceito**

```
Me explica o conceito de [ex: API, laço de repetição, herança].
- Meu nível: [nunca vi, já ouvi falar, quero aprofundar]
```

**🧭 Caminho AI Builder**

```
Quero escolher meu próximo passo na Carreira AI Builder.
- O que quero construir com IA: [ex: um produto para o meu negócio, um software, agentes que automatizam processos, ainda não sei]
- Minha experiência com programação: [nenhuma, o básico, trabalho com desenvolvimento]
- Meu objetivo: [ex: mudar de carreira, tirar uma ideia do papel]
```

---

## 🔐 Laboratório de segurança

Esta versão parte do [DIO Agent oficial](https://github.com/digitalinnovationone/dio-agent) e acrescenta a skill de [análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) e um laboratório de login para praticar.

Desenvolvido com apoio do Claude Code, com testes e revisão a cada etapa.

| | [`app_vulneravel.py`](agent/app_vulneravel.py) | [`app.py`](agent/app.py) |
|---|---|---|
| Consulta SQL | Junta o texto digitado ao comando | Parametrizada com `?` |
| Senha no banco | Texto puro | Hash PBKDF2 com salt |
| Tentativas de login | Sem limite | Bloqueio de 15 minutos após 5 erros |
| Ataque `' OR '1'='1` | **Permitido** | **Negado** |

> ⚠️ O `app_vulneravel.py` é inseguro de propósito. Use só para estudo, no seu computador.

A falha é a [CWE-89](https://cwe.mitre.org/data/definitions/89.html) (SQL injection). Em um login exposto na internet, ela corresponde à técnica [T1190](https://attack.mitre.org/techniques/T1190/) do MITRE ATT&CK. O limite de tentativas dificulta a força bruta ([T1110](https://attack.mitre.org/techniques/T1110/)).

### Como rodar

Com Python 3, na pasta do projeto:

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

python agent/app_vulneravel.py   # o ataque funciona
python agent/app.py              # o ataque é negado
python -m unittest discover -s agent -v
```

Para mudar os limites, copie o [`.env-example`](.env-example) para `.env`.

### Resultado dos testes

![Terminal: ataque permitido no código vulnerável e negado no corrigido](docs/prints/04-testes-terminal.png)

| Pergunta ao agente | Resposta |
|---|---|
| Como proteger um servidor exposto? | [Pergunta o contexto antes de sugerir comandos](docs/prints/01-servidor-contexto.png) |
| Analise o código vulnerável | [Análise](docs/prints/02a-codigo-vulneravel-analise.png) e [correção](docs/prints/02b-codigo-vulneravel-correcao.png) |
| O SQL injection foi mitigado? | [Confirma pela leitura do código](docs/prints/03-nova-varredura.png) |

As respostas são de sessões novas do agente, salvas e reexibidas no terminal para o print.

**O que o teste ensinou:** na primeira rodada, o agente sugeriu um comando antes de perguntar o contexto do servidor. A regra da skill foi reforçada, e ele passou na rodada seguinte.

Outro ajuste veio da avaliação de risco: nos primeiros testes, a mesma falha saiu com severidade Crítica em uma resposta e Alta em outra. Por isso a skill ganhou critérios e uma matriz de Impacto × Probabilidade: em três sessões novas com o código vulnerável, a severidade foi a mesma.

### Checagem automática (DevSecOps)

A cada push na `main` ou pull request que altere esta pasta, o [GitHub Actions](../.github/workflows/dio-agent-safe-seguranca.yml) roda três checagens:

| Checagem | O que faz |
|---|---|
| Testes | Confirma que o login continua seguro |
| [Bandit](https://bandit.readthedocs.io/) | Procura falhas no código e confirma que ainda detecta o SQL injection do `app_vulneravel.py` |
| [pip-audit](https://pypi.org/project/pip-audit/) | Procura dependências com vulnerabilidades conhecidas |

### Limitações conhecidas

- O bloqueio é por usuário: alguém pode errar de propósito para bloquear a conta de outra pessoa. Em um sistema real, combine com limite por IP e MFA (segundo fator de autenticação).
- É um laboratório local, sem interface web, sessão ou HTTPS.

---

## 🔄 Mantenha o DIO Agent atualizado

O DIO Agent evolui com o tempo. Se você usou Git, rode `git pull` no terminal, dentro da pasta (ou peça para o próprio agente rodar). Se baixou o .zip, baixe de novo.

---

## 🗂️ Estrutura do repositório

```
dio-agent/
├── README.md                Este guia
├── AGENTS.md                Definição do agente (lida pelo harness)
├── CLAUDE.md                Atalho para o Claude Code
├── .env-example             Exemplo de configuração do login
├── requirements.txt         Dependências do Python
├── mise.toml                Ambiente Python e tarefas (opcional)
├── agent/
│   ├── persona.md           A personalidade e o tom do agente
│   ├── knowledge/           O que o agente sabe sobre a DIO e cibersegurança
│   ├── app_vulneravel.py    Login inseguro de propósito, para estudo
│   ├── app.py               Login corrigido
│   └── test_app.py          Testes do login
├── skills/                  Uma pasta por skill, cada uma com o seu SKILL.md
└── docs/
    ├── glossary.md          Glossário de termos
    ├── prints/              Prints dos testes de segurança
    └── youcom-mcp.md        Como conectar a busca do You.com
```

---

## 🤝 Contribua

Tem uma ideia de skill? Veja [como criar uma skill](skills/README.md) e abra um pull request.

---

## 💬 Sobre este projeto

O DIO Agent foi criado para acompanhar você nos Bootcamps e Formações da DIO. A ideia é simples: aprender na era da IA fica mais fácil quando você tem um mentor disponível a qualquer hora.

Bons estudos, e vem com a gente. 🚀
