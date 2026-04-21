# 🤖 Workflow Automation Agent

Agente Python capaz de **automatizar tarefas e etapas de um fluxo de trabalho**, integrando ferramentas, lógica de automação e IA (Claude) para aumentar produtividade e eficiência em processos.

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────┐
│                  WorkflowAgent                   │
│                                                  │
│  ┌──────────────┐      ┌───────────────────────┐ │
│  │  Claude API  │◄────►│   Tool Registry       │ │
│  │  (LLM Core)  │      │  ┌─────────────────┐  │ │
│  └──────────────┘      │  │ read_file        │  │ │
│         │              │  │ write_file       │  │ │
│  ┌──────▼───────┐      │  │ list_files       │  │ │
│  │  Agentic     │      │  │ get_datetime     │  │ │
│  │  Loop        │      │  │ run_pipeline_step│  │ │
│  │  (max iter)  │      │  │ summarize_text   │  │ │
│  └──────────────┘      │  └─────────────────┘  │ │
│                        └───────────────────────┘ │
└─────────────────────────────────────────────────┘
```

## ⚙️ Como funciona

O agente opera em um **loop autônomo**:

1. Recebe a tarefa do usuário
2. Consulta Claude com histórico completo da conversa
3. Se Claude chamar uma ferramenta → executa e devolve o resultado
4. Repete até `end_turn` (tarefa concluída) ou limite de iterações
5. Retorna a resposta final ao usuário

## 🚀 Instalação e uso

```bash
# 1. Clone e entre na pasta
git clone <repo> && cd workflow_agent

# 2. Instale a dependência
pip install anthropic

# 3. Configure sua chave de API
export ANTHROPIC_API_KEY="sk-ant-..."

# 4. Execute
python agent.py
```

## 💡 Exemplos de tarefas

```
📋 Tarefa > Liste os arquivos nesta pasta e crie um relatório em relatorio.txt

📋 Tarefa > Leia o arquivo dados.csv, sumarize e salve um resumo em resumo.txt

📋 Tarefa > Execute as etapas: ingestão, transformação e exportação do pipeline
```

## 🔧 Adicionando novas ferramentas

```python
# 1. Implemente a função
def minha_ferramenta(param: str) -> str:
    return f"Resultado: {param}"

# 2. Registre no TOOL_REGISTRY
TOOL_REGISTRY["minha_ferramenta"] = minha_ferramenta

# 3. Adicione o schema JSON em TOOLS_SCHEMA
{
    "name": "minha_ferramenta",
    "description": "Descreve o que a ferramenta faz.",
    "input_schema": {
        "type": "object",
        "properties": {
            "param": {"type": "string", "description": "Parâmetro de entrada"}
        },
        "required": ["param"],
    },
}
```

## 📦 Dependências

| Pacote      | Versão mínima | Uso                     |
|-------------|---------------|-------------------------|
| `anthropic` | 0.25+         | Integração com Claude   |
| Python      | 3.10+         | Type hints, match, etc. |

## 🗂️ Estrutura do projeto

```
workflow_agent/
├── agent.py        # Código principal do agente
└── README.md       # Este arquivo
```

## 🔑 Conceitos explorados

- **Agentic loop** com suporte a múltiplas iterações
- **Tool use** (function calling) com Claude
- **Histórico de conversas** para contexto multi-turno
- **Registry pattern** para extensibilidade de ferramentas
- **Logging estruturado** para rastreabilidade do fluxo
