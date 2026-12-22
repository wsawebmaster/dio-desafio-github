# Fundamentos de Cibersegurança

## Conceitos Essenciais
- **Vulnerabilidade:** fraqueza em código, configuração, processo ou arquitetura que pode ser explorada.
- **Ameaça:** evento, ator ou condição com potencial de explorar uma vulnerabilidade e causar dano.
- **Risco:** combinação entre a **probabilidade** de uma ameaça explorar uma vulnerabilidade e o **impacto** resultante para o negócio ou sistema.

## Tríade CIA
- **Confidencialidade:** garantir que apenas pessoas ou sistemas autorizados acessem a informação.
- **Integridade:** garantir que dados e configurações não sejam alterados de forma indevida.
- **Disponibilidade:** garantir que o serviço ou dado esteja acessível quando necessário.

## Classificação de Risco (Resumo)
- **Impacto:** extensão do dano (Baixo, Médio, Alto, Crítico).
- **Probabilidade:** chance de ocorrência considerando exposição e facilidade (Baixa, Média, Alta).
- **Severidade:** prioridade de tratamento derivada de Impacto × Probabilidade. Os critérios e a matriz estão em `skills/vulnerability-analysis/SKILL.md`.

## Boas Práticas Defensivas
- **Menor privilégio:** conceder apenas as permissões estritamente necessárias.
- **Validação e parametrização:** nunca concatenar entrada do usuário diretamente em queries SQL, comandos de shell ou templates.
- **Defesa em profundidade:** combinar múltiplas camadas (rede, aplicação, autenticação, logs e monitoramento).
- **Isolamento de testes:** realizar validações de segurança apenas em ambientes controlados/de laboratório.