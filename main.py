import asyncio
from enum import Enum, auto
import getpass
import json
import logging
import shutil
from pathlib import Path

import requests
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, Footer, Header, Static

ENDPOINT_REGENCIA = "https://api.mange.ifrn.edu.br/regencia"
DIR_CONF = Path.home() / ".config" / "festta-master"
ARQUIVO_CONF = DIR_CONF / "festta-conf.json"
SCRIPT_CONF = Path(__file__).resolve().parent / "festta-master-conf.ps1"

def configurar_logging() -> logging.Logger:
    DIR_CONF.mkdir(parents=True, exist_ok=True)
    log_file = DIR_CONF / f"festta-master-log-{getpass.getuser()}.log"

    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8",
    )

    return logging.getLogger("festta")

logger = configurar_logging()

class Estado(Enum):
    SEM_AULA = auto()
    AULA_INICIADA = auto()
    AULA_FINALIZADA = auto()


class FesttaMaster(App):
    CSS = """
    Screen {
        align: center middle;
    }

    Vertical {
        width: 50;
        height: auto;
        align: center middle;
        border: round $primary;
        padding: 2;
    }

    Static {
        width: 100%;
        text-align: center;
        margin-bottom: 2;
    }

    Button {
        width: 100%;
        margin-bottom: 1;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self.estado = Estado.SEM_AULA

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical():
            yield Static("Festta's Master App", id="titulo")
            yield Static("", id="status")
            yield Button(
                "Iniciar aula",
                id="iniciar",
                variant="success",
            )
            yield Button(
                "Finalizar aula",
                id="finalizar",
                variant="error",
            )
        yield Footer()

    def on_mount(self) -> None:
        self.atualizar_interface()

    def atualizar_interface(self) -> None:
        status = self.query_one("#status", Static)
        iniciar = self.query_one("#iniciar", Button)
        finalizar = self.query_one("#finalizar", Button)

        if self.estado == Estado.SEM_AULA:
            status.update("Estado: Sem aula")
            iniciar.display = True
            finalizar.display = False

        elif self.estado == Estado.AULA_INICIADA:
            status.update("Estado: Aula iniciada")
            iniciar.display = False
            finalizar.display = True

        elif self.estado == Estado.AULA_FINALIZADA:
            status.update("Estado: Aula finalizada")
            iniciar.display = False
            finalizar.display = False

    def mudar_estado(self, novo_estado: Estado) -> None:
        logger.info("FSM: %s -> %s", self.estado.name, novo_estado.name)
        self.estado = novo_estado
        self.atualizar_interface()

    async def executar_script_conf(self) -> None:
        if not SCRIPT_CONF.exists():
            raise FileNotFoundError(f"Script não encontrado: {SCRIPT_CONF}")

        executavel_ps = shutil.which("powershell") or shutil.which("pwsh")
        if not executavel_ps:
            raise RuntimeError("Executável do PowerShell não encontrado no PATH.")

        processo = await asyncio.create_subprocess_exec(
            executavel_ps,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(SCRIPT_CONF),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await processo.communicate()
        if processo.returncode != 0:
            erro = stderr.decode("utf-8", errors="replace").strip()
            saida = stdout.decode("utf-8", errors="replace").strip()
            raise RuntimeError(
                f"Falha ao executar {SCRIPT_CONF.name} "
                f"(código {processo.returncode}): {erro or saida}"
            )

    async def obter_configuracao_regencia(self) -> dict[str, object]:
        if not ARQUIVO_CONF.exists():
            logger.info(
                "Arquivo %s não encontrado. Executando %s...",
                ARQUIVO_CONF,
                SCRIPT_CONF.name,
            )
            await self.executar_script_conf()
            if not ARQUIVO_CONF.exists():
                raise FileNotFoundError(
                    f"O script finalizou, mas {ARQUIVO_CONF} não foi criado."
                )
        else:
            logger.info("Carregando configuração existente de %s", ARQUIVO_CONF)

        conteudo = ARQUIVO_CONF.read_text(encoding="utf-8-sig")
        configuracao = json.loads(conteudo)
        if not isinstance(configuracao, dict):
            raise ValueError("A configuração de regência deve ser um objeto JSON.")
        return configuracao

    @work(exclusive=True)
    async def iniciar_aula_worker(self) -> None:
        botao_iniciar = self.query_one("#iniciar", Button)
        botao_iniciar.disabled = True
        self.notify("Preparando dados e iniciando a aula...")

        try:
            payload = await self.obter_configuracao_regencia()
            logger.info("Enviando solicitação para iniciar a regência.")
            # resposta = await asyncio.to_thread(
            #     requests.post,
            #     ENDPOINT_REGENCIA,
            #     json=payload,
            #     timeout=15,
            # )
            # resposta.raise_for_status()
            # logger.info(
            #     "Regência iniciada com sucesso | status=%s",
            #     resposta.status_code,
            # )
            self.notify("Aula iniciada com sucesso.")
            self.mudar_estado(Estado.AULA_INICIADA)
        except json.JSONDecodeError:
            logger.exception("Conteúdo inválido em %s", ARQUIVO_CONF)
            self.notify("Erro: arquivo de configuração inválido.", severity="error")
        except requests.RequestException:
            logger.exception("Erro na requisição HTTP ao iniciar a regência.")
            self.notify(
                "Falha de comunicação com o servidor de regência.",
                severity="error",
            )
        except (OSError, RuntimeError, ValueError) as exc:
            logger.exception("Erro ao preparar os dados da regência.")
            self.notify(f"Erro ao iniciar a aula: {exc}", severity="error")
        finally:
            botao_iniciar.disabled = False

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "iniciar" and self.estado == Estado.SEM_AULA:
            self.iniciar_aula_worker()
        elif (
            event.button.id == "finalizar"
            and self.estado == Estado.AULA_INICIADA
        ):
            self.mudar_estado(Estado.AULA_FINALIZADA)
            self.exit()


def main() -> None:
    logger.info("Aplicação iniciada.")
    try:
        FesttaMaster().run()
    except Exception:
        logger.exception("Erro durante a execução da aplicação.")
        raise
    finally:
        logger.info("Aplicação encerrada.")


if __name__ == "__main__":
    main()
