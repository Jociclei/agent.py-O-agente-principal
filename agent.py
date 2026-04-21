"""
Workflow Automation Agent
=========================
Agente Python capaz de automatizar tarefas e etapas de um fluxo de trabalho,
integrando ferramentas, lógica de automação e IA (Claude) para aumentar
produtividade e eficiência em processos.
"""

import os
import json
import time
import logging
from datetime import datetime
from typing import Any, Callable
from anthropic import Anthropic

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("agent")


# ══════════════════════════════════════════════════════════════════════════════
# FERRAMENTAS (tools que o agente pode chamar)
# ══════════════════════════════════════════════════════════════════════════════

def read_file(path: str) -> str:
    """Lê o conteúdo de um arquivo de texto."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"[ERRO] Arquivo não encontrado: {path}"
    except Exception as e:
        return f"[ERRO] {e}"


def write_file(path: str, content: str) -> str:
    """Escreve conteúdo em um arquivo (cria ou sobrescreve)."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Arquivo salvo com sucesso: {path}"
    except Exception as e:
        return f"[ERRO] {e}"


def list_files(directory: str = ".") -> str:
    """Lista arquivos em um diretório."""
    try:
        entries = os.listdir(directory)
        files = [e for e in entries if os.path.isfile(os.path.join(directory, e))]
        dirs  = [e for e in entries if os.path.isdir(os.path.join(directory, e))]
        result = {"diretório": directory, "pastas": dirs, "arquivos": files}
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"[ERRO] {e}"


def get_datetime() -> str:
    """Retorna data e hora atuais."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def run_pipeline_step(step_name: str, data: str) -> str:
    """
    Simula a execução de uma etapa de pipeline de dados.
    Em produção, substitua pela lógica real (chamar API, processar DB, etc.).
    """
    time.sleep(0.3)  # simula processamento
    return json.dumps({
        "step": step_name,
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "output_preview": data[:120] + "..." if len(data) > 120 else data,
    }, ensure_ascii=False, indent=2)


def summarize_text(text: str) -> str:
    """
    Placeholder para sumarização local rápida.
    O agente pode chamar essa tool para pré-processar textos longos.
    """
    words = text.split()
    preview = " ".join(words[:50])
    return f"[Prévia — {len(words)} palavras] {preview}{'...' if len(words) > 50 else ''}"


# ══════════════════════════════════════════════════════════════════════════════
# MAPA DE FERRAMENTAS
# ══════════════════════════════════════════════════════════════════════════════

TOOL_REGISTRY: dict[str, Callable] = {
    "read_file":         read_file,
    "write_file":        write_file,
    "list_files":        list_files,
    "get_datetime":      get_datetime,
    "run_pipeline_step": run_pipeline_step,
    "summarize_text":    summarize_text,
}

# Esquema JSON das ferramentas (enviado ao modelo)
TOOLS_SCHEMA = [
    {
        "name": "read_file",
        "description": "Lê o conteúdo de um arquivo de texto.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Caminho do arquivo"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Cria ou sobrescreve um arquivo com o conteúdo fornecido.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path":    {"type": "string", "description": "Caminho do arquivo"},
                "content": {"type": "string", "description": "Conteúdo a escrever"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "list_files",
        "description": "Lista arquivos e pastas em um diretório.",
        "input_schema": {
            "type": "object",
            "properties": {"directory": {"type": "string", "description": "Caminho do diretório (padrão: '.')"}},
            "required": [],
        },
    },
    {
        "name": "get_datetime",
        "description": "Retorna a data e hora atuais do sistema.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "run_pipeline_step",
        "description": "Executa uma etapa nomeada de um pipeline de automação.",
        "input_schema": {
            "type": "object",
            "properties": {
                "step_name": {"type": "string", "description": "Nome da etapa"},
                "data":      {"type": "string", "description": "Dados de entrada da etapa"},
            },
            "required": ["step_name", "data"],
        },
    },
    {
        "name": "summarize_text",
        "description": "Gera uma prévia rápida de um texto longo.",
        "input_schema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Texto a sumarizar"}},
            "required": ["text"],
        },
    },
]


# ══════════════════════════════════════════════════════════════════════════════
# NÚCLEO DO AGENTE
# ══════════════════════════════════════════════════════════════════════════════

SYSTEM_PROMPT = """Você é um agente de automação de fluxo de trabalho altamente eficiente.

Seu objetivo é executar tarefas de forma autônoma usando as ferramentas disponíveis,
sem precisar de confirmação a cada passo. Siga estas diretrizes:

1. PLANEJE antes de agir — decomponha tarefas complexas em etapas claras.
2. USE as ferramentas disponíveis para realizar ações concretas.
3. REPORTE o progresso de forma concisa após cada etapa relevante.
4. CONCLUA a tarefa e apresente um resumo do que foi feito.
5. Se encontrar erros, tente alternativas antes de pedir ajuda.

Responda sempre em português brasileiro.
"""


class WorkflowAgent:
    """Agente de automação de fluxo de trabalho baseado em Claude."""

    def __init__(self, model: str = "claude-opus-4-5", max_iterations: int = 20):
        self.client     = Anthropic()
        self.model      = model
        self.max_iter   = max_iterations
        self.history: list[dict[str, Any]] = []

    # ── Execução de ferramenta ──────────────────────────────────────────────
    def _run_tool(self, name: str, inputs: dict) -> str:
        func = TOOL_REGISTRY.get(name)
        if func is None:
            return f"[ERRO] Ferramenta desconhecida: {name}"
        log.info("  🔧 Tool: %s | inputs: %s", name, inputs)
        result = func(**inputs)
        log.info("  ✅ Resultado: %s", str(result)[:120])
        return result

    # ── Loop principal ──────────────────────────────────────────────────────
    def run(self, task: str) -> str:
        """Executa uma tarefa e retorna a resposta final."""
        log.info("🚀 Nova tarefa: %s", task)
        self.history.append({"role": "user", "content": task})

        for iteration in range(1, self.max_iter + 1):
            log.info("── Iteração %d ──────────────────────────────", iteration)

            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOLS_SCHEMA,
                messages=self.history,
            )

            # Monta conteúdo da resposta do assistente
            assistant_content: list[Any] = []
            tool_calls: list[dict] = []

            for block in response.content:
                if block.type == "text":
                    assistant_content.append({"type": "text", "text": block.text})
                    if block.text:
                        log.info("💬 Agente: %s", block.text[:200])
                elif block.type == "tool_use":
                    assistant_content.append({
                        "type": "tool_use",
                        "id":   block.id,
                        "name": block.name,
                        "input": block.input,
                    })
                    tool_calls.append({
                        "id":     block.id,
                        "name":   block.name,
                        "inputs": block.input,
                    })

            self.history.append({"role": "assistant", "content": assistant_content})

            # Tarefa concluída
            if response.stop_reason == "end_turn":
                final = next(
                    (b["text"] for b in assistant_content if b["type"] == "text"),
                    "Tarefa concluída."
                )
                log.info("🏁 Concluído em %d iteração(ões).", iteration)
                return final

            # Executa ferramentas e devolve resultados
            if tool_calls:
                tool_results = []
                for call in tool_calls:
                    output = self._run_tool(call["name"], call["inputs"])
                    tool_results.append({
                        "type":        "tool_result",
                        "tool_use_id": call["id"],
                        "content":     output,
                    })
                self.history.append({"role": "user", "content": tool_results})

        return "[AVISO] Número máximo de iterações atingido."

    def reset(self):
        """Limpa o histórico para uma nova sessão."""
        self.history = []


# ══════════════════════════════════════════════════════════════════════════════
# INTERFACE DE LINHA DE COMANDO (modo interativo)
# ══════════════════════════════════════════════════════════════════════════════

def main():
    print("\n" + "═" * 60)
    print("  🤖  Workflow Automation Agent  |  powered by Claude")
    print("═" * 60)
    print("  Comandos especiais:")
    print("    reset  — inicia nova sessão")
    print("    sair   — encerra o agente")
    print("═" * 60 + "\n")

    agent = WorkflowAgent()

    while True:
        try:
            task = input("📋 Tarefa > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando...")
            break

        if not task:
            continue
        if task.lower() == "sair":
            print("Até mais! 👋")
            break
        if task.lower() == "reset":
            agent.reset()
            print("✨ Sessão reiniciada.\n")
            continue

        result = agent.run(task)
        print("\n" + "─" * 60)
        print(result)
        print("─" * 60 + "\n")


if __name__ == "__main__":
    main()
