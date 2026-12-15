from enum import Enum, auto
import getpass
import json
import logging
import shutil
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, Footer, Header, Static

ENDPOINT_PRESENCA = "https://api.mange.ifrn.edu.br/regencia"
DIR_CONF = Path.home() / ".config" / "festta-master"
ARQUIVO_CONF = DIR_CONF / "festta-master-conf.json"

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

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "iniciar" and self.estado == Estado.SEM_AULA:
            self.estado = Estado.AULA_INICIADA
            self.atualizar_interface()
        elif (
            event.button.id == "finalizar"
            and self.estado == Estado.AULA_INICIADA
        ):
            self.estado = Estado.AULA_FINALIZADA
            self.atualizar_interface()
            self.exit()


if __name__ == "__main__":
    FesttaMaster().run()
