# Guia Completo: Registro e Autorização de App no Trello com Python

Este guia orienta você no processo de registrar, autorizar e usar as APIs do Trello com Python.

## Pré-requisitos

- Conta ativa no Trello
- Python 3.10 ou superior instalado (exigência do `google-adk`)
- pip (gerenciador de pacotes Python)
- Navegador web

---

## Instalação das Dependências

Primeiro, instale as bibliotecas necessárias:

```bash
pip install -r requirements.txt
```

Ou crie um arquivo `requirements.txt`:

```txt
google-adk
py-trello
python-dotenv
```

> ℹ️ `datetime` faz parte da biblioteca padrão do Python e não deve ser instalado via pip; o pacote correto para ler o `.env` é `python-dotenv` (o pacote `dotenv` do PyPI é outro).

E instale com:

```bash
pip install -r requirements.txt
```

---

## Passo 1: Criar um Novo Power-Up (Aplicativo)

### 1.1 Acessar o Portal de Power-Ups

1. Acesse o portal de administração de Power-Ups do Trello:
   ```
   https://trello.com/power-ups/admin/
   ```

2. Faça login com sua conta Trello

3. Clique no botão **"New"** ou **"Criar novo Power-Up"**

### 1.2 Preencher Informações do Aplicativo

Na tela "Novo aplicativo", preencha os seguintes campos:

| Campo | Valor Exemplo | Descrição |
|-------|---------------|-----------|
| **Nome do aplicativo** | `AppDio` ou `Meu App Python` | Nome que identificará seu aplicativo |
| **Área de trabalho** | Selecione seu workspace | Workspace onde o app será gerenciado |
| **Email** | `me@company.com` | Email para contato sobre o aplicativo |
| **Contato de suporte** | `support@company.com` | Email ou link para suporte aos usuários |
| **Autor** | `Seu Nome` ou `Sua Empresa` | Nome do desenvolvedor/empresa |
| **URL de conector iframe** | `https://seu-dominio.com/` | URL do iframe (opcional para API básica) |

> 💡 **Dica:** Para uso apenas da API REST (sem interface visual), você pode deixar a "URL de conector iframe" em branco ou colocar uma URL placeholder.

### 1.3 Criar o Power-Up

1. Revise as informações preenchidas

2. Clique em **"Criar"** no canto inferior direito

3. Você será redirecionado para a página de gerenciamento do seu Power-Up

---

## Passo 2: Obter a API Key

Após criar o Power-Up:

1. Na página de gerenciamento do seu Power-Up, procure pela seção **"API Key"** ou **"Chave de API"**

2. Você verá sua **API Key** ou **chave de API**(uma string alfanumérica longa) e o ** Secret ** ou ** Segredo ** 

3. **Copie e guarde essa chave** em um local seguro

> ⚠️ **Importante:** A API Key é única para seu Power-Up e deve ser tratada como informação sensível.

**Formato da API Key:**
```
abc123def456ghi789jkl012mno345pqr678
```

---

## Passo 3: Gerar o Token de Autorização

> 🚀 **Atalho:** os Passos 3, 4 e 5 estão automatizados no script `agenttaskmanager/setup_trello.py`. Veja a seção [Configuração automática](#configuração-automática-passos-3-a-5). As instruções manuais abaixo continuam válidas.

### 3.1 Construir a URL de Autorização

Agora você precisa gerar um token de acesso para fazer requisições em nome do usuário.

Use a seguinte URL, substituindo `SUA_API_KEY_AQUI` pela sua API Key:

```
https://trello.com/1/authorize?expiration=never&name=AppDio&scope=read,write&response_type=token&key=SUA_API_KEY_AQUI
```

### 3.2 Parâmetros Explicados

| Parâmetro | Valor | Descrição |
|-----------|-------|-----------|
| `expiration` | `never` | Token não expira<br>Opções: `1hour`, `1day`, `30days`, `never` |
| `name` | `AppDio` | Nome do aplicativo (use o mesmo do Passo 1) |
| `scope` | `read,write` | Permissões solicitadas<br>Opções: `read`, `write`, `account` |
| `response_type` | `token` | Tipo de resposta (sempre `token`) |
| `key` | `SUA_API_KEY` | Sua API Key obtida no Passo 2 |

### 3.3 Exemplo de URL Completa

Se sua API Key for `abc123def456ghi789`, a URL ficaria:

```
https://trello.com/1/authorize?expiration=never&name=AppDio&scope=read,write&response_type=token&key=abc123def456ghi789
```

### 3.4 Escopos de Permissão Disponíveis

| Escopo | Descrição |
|--------|-----------|
| `read` | Permite ler informações de boards, cards, listas, etc. |
| `write` | Permite criar, editar e deletar recursos |
| `account` | Permite acesso a informações da conta do usuário |

Para múltiplos escopos, separe com vírgula: `scope=read,write,account`

---

## Passo 4: Autorizar o Aplicativo

### 4.1 Acessar a URL de Autorização

1. Cole a URL completa (com sua API Key) no navegador

2. Pressione **Enter**

### 4.2 Revisar Permissões

Você será redirecionado para uma página de autorização do Trello que mostrará:

- ✅ Nome do aplicativo (ex: "AppDio")
- ✅ Permissões solicitadas (read, write)
- ✅ Lista de boards e organizações acessíveis
- ✅ Duração do token (never = sem expiração)

### 4.3 Conceder Acesso

1. Revise cuidadosamente as permissões

2. Se estiver de acordo, clique no botão **"Permitir"** ou **"Allow"**

3. Você será redirecionado para uma página de sucesso

---

## Passo 5: Obter o Token

### 5.1 Copiar o Token

Após autorizar, o Trello exibirá seu **Token de Acesso** em texto simples na página.

O token será uma string alfanumérica longa, similar a:

```
a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2
```

### 5.2 Guardar com Segurança

**⚠️ CRÍTICO: Copie e guarde esse token imediatamente!**

Você precisará dele para todas as requisições à API. Se perder o token, será necessário gerar um novo seguindo os Passos 3 e 4 novamente.

---

## Configuração automática (Passos 3 a 5)

A partir da raiz do projeto, rode:

```bash
python agenttaskmanager/setup_trello.py
```

O script:

1. Lê a `TRELLO_API_KEY` do `agenttaskmanager/.env` (ou pede para você colar);
2. Monta a URL de autorização e abre no navegador;
3. Pede o token exibido pelo Trello (a digitação fica oculta);
4. Valida a key/token na API e lista os boards acessíveis;
5. Pergunta um quadro padrão (opcional) e salva `TRELLO_API_KEY`, `TRELLO_API_SECRET`, `TRELLO_TOKEN` e `TRELLO_BOARD_NAME` no `agenttaskmanager/.env`.

Opções úteis:

| Opção | Padrão | Descrição |
|-------|--------|-----------|
| `--name` | `AppDio` | Nome do app exibido na autorização |
| `--scope` | `read,write` | Escopos (`read`, `write`, `account`) |
| `--expiration` | `never` | `1hour`, `1day`, `30days` ou `never` |
| `--no-browser` | — | Só imprime a URL, sem abrir o navegador |

---

## Passo 6: Configurar o `.env`

Copie o exemplo e preencha (ou deixe o script acima preencher a parte do Trello):

```bash
cp agenttaskmanager/.env.exemplo agenttaskmanager/.env
```

| Variável | Descrição |
|----------|-----------|
| `GOOGLE_API_KEY` | Chave do Gemini (https://aistudio.google.com/apikey) |
| `TRELLO_API_KEY` / `TRELLO_API_SECRET` | Obtidos no Passo 2 |
| `TRELLO_TOKEN` | Obtido no Passo 5 |
| `TRELLO_BOARD_NAME` | Quadro padrão (opcional). Vazio: com mais de um quadro, o agente pergunta em qual a tarefa entra |

> ⚠️ O `.env` está no `.gitignore`: nunca faça commit das suas credenciais.

---

## Passo 7: Preparar os Quadros

O agente trabalha com **todos os quadros abertos** da sua conta:

- Com **um só quadro**, usa esse quadro direto.
- Com **mais de um**, pergunta em qual quadro cada tarefa entra (ou usa o `TRELLO_BOARD_NAME`, se definido).
- Para listar, mover, concluir ou remover, procura a tarefa em todos os quadros; se houver tarefas com o mesmo nome em quadros diferentes, pergunta qual é.

Cada quadro precisa ter uma lista para cada status. Nomes de lista e status ditos na conversa são comparados sem diferenciar maiúsculas, acentos ou pontuação:

| Status | Variações aceitas (exemplos) |
|--------|------------------------------|
| a fazer | `A Fazer`, `To Do`, `ToDo`, `Pendente`, `Backlog`, `Não iniciado` |
| em andamento | `Em Andamento`, `Doing`, `In Progress`, `Fazendo`, `Em progresso`, `Em execução` |
| concluido | `Concluído`, `Concluída`, `Done`, `Feito`, `Finalizado`, `Pronto`, `Terminado` |

---

## Passo 8: Executar o Agente

Na raiz do projeto (pasta que contém `agenttaskmanager/`):

```bash
adk web          # interface web em http://localhost:8000
# ou
adk run agenttaskmanager   # modo terminal
```

### Ferramentas disponíveis para o agente

| Tool | O que faz |
|------|-----------|
| `get_temporal_context` | Data, hora e dia da semana atuais |
| `listar_quadros` | Lista os quadros abertos e o quadro padrão |
| `adicionar_tarefa` | Cria um card em "A Fazer" do quadro escolhido (vencimento `AAAA-MM-DD` ou `AAAA-MM-DD HH:MM`) |
| `listar_tarefas` | Lista tarefas de todos os quadros ou de um, com filtro opcional de status |
| `mudar_status_tarefa` | Move a tarefa entre "a fazer", "em andamento" e "concluido" |
| `concluir_tarefa` | Move para "Concluído" e marca o prazo como cumprido |
| `remover_tarefa` | Arquiva o card (ou exclui definitivamente, se solicitado) |

> 📅 **Data de vencimento:** o agente envia o prazo com horário e fuso local (23:59 quando só a data é informada). Enviar só `AAAA-MM-DD` faz o Trello tratar como meia-noite UTC, que no Brasil aparece como o dia anterior.

---

### Bibliotecas Python
- **py-trello:** https://github.com/sarumont/py-trello
---

**Última atualização:** Dezembro 2026  
**Versão da API Trello:** v1  
**Python:** 3.10+