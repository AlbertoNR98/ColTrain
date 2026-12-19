# src/agents/base.py
from __future__ import annotations

from abc import ABC, abstractmethod

from src.music.models import Phrase, PhraseSpec


class BaseAgent(ABC):
    """
    Clase base abstracta para todos los agentes autónomos de ColTrain.

    Attributes:
        agent_id: Identificador único del agente dentro del sistema multiagente.
    """

    def __init__(self, agent_id: str) -> None:
        """
        Inicializa el agente con su identificador único.

        Args:
            agent_id: Nombre identificador del agente (ej. 'formal_soloist').

        Raises:
            ValueError: Si agent_id está vacío.
        """
        if not agent_id.strip():
            raise ValueError("agent_id no puede estar vacío.")
        self.agent_id: str = agent_id


class BaseSoloist(BaseAgent):
    """
    Interfaz base para agentes capaces de generar frases melódicas.
    """

    @abstractmethod
    def generate_phrase(self, spec: PhraseSpec) -> Phrase:
        """
        Genera una frase melódica completa a partir de su especificación.

        Args:
            spec: Especificación de la frase (acordes, escala, rango y nota previa).

        Returns:
            Objeto Phrase con los eventos musicales generados.
        """
