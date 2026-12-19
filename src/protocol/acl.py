# src/protocol/acl.py
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from src.music.models import Phrase, PhraseSpec

DEFAULT_ONTOLOGY = "blues_12bar_v1"
DEFAULT_PROTOCOL = "contract-net"


class Performative(str, Enum):
    """
    Tipos de mensajes utilizados en el protocolo Contract Net.
    """

    CFP = "CFP"
    PROPOSE = "PROPOSE"
    REFUSE = "REFUSE"
    ACCEPT_PROPOSAL = "ACCEPT_PROPOSAL"
    REJECT_PROPOSAL = "REJECT_PROPOSAL"
    INFORM = "INFORM"
    FAILURE = "FAILURE"


def _serialize_value(value: Any) -> Any:
    """
    Prepara los valores del mensaje para poder guardarlos en JSON.

    Args:
        value: Valor que se quiere convertir.

    Returns:
        Valor convertido a una estructura compatible con JSON.
    """
    if isinstance(value, PhraseSpec):
        return {
            "type": "PhraseSpec",
            "phrase_id": value.phrase_id,
            "num_steps": value.num_steps,
            "tonic": value.tonic,
            "mode": value.mode,
            "prev_pitch": value.prev_pitch,
            # Se guardan los acordes inicial y final de la frase
            "chords": [value.chords_by_step[0].name, value.chords_by_step[-1].name],
        }

    if isinstance(value, Phrase):
        return {
            "type": "Phrase",
            "phrase_id": value.phrase_id,
            "author_id": value.author_id,
            "claimed_utility": value.claimed_utility,
            "num_events": len(value.events),
            "num_sounded": len(value.sounded_events),
            "total_steps": value.total_steps,
        }

    if isinstance(value, list):
        return [_serialize_value(item) for item in value]

    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}

    if isinstance(value, Enum):
        return value.value

    # Los valores que ya son compatibles se devuelven tal cual
    return value


@dataclass(frozen=True)
class ACLMessage:
    """
    Representa un mensaje intercambiado entre agentes.

    Attributes:
        performative: Tipo de mensaje y acción que representa.
        sender: Identificador del agente que envía el mensaje.
        receiver: Identificador del agente que lo recibe.
        conversation_id: Identificador de la conversación.
        content: Datos que contiene el mensaje.
        ontology: Ontología utilizada para interpretar los datos.
        protocol: Protocolo de comunicación utilizado.
        timestamp: Momento en el que se crea el mensaje.
    """

    performative: Performative
    sender: str
    receiver: str
    conversation_id: str
    content: dict[str, Any] = field(default_factory=dict)
    ontology: str = DEFAULT_ONTOLOGY
    protocol: str = DEFAULT_PROTOCOL
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        """
        Convierte el mensaje en un diccionario para exportarlo a JSON.

        Returns:
            Diccionario con los datos del mensaje y su contenido serializado.
        """
        return {
            "timestamp": round(self.timestamp, 6),
            "conversation_id": self.conversation_id,
            "protocol": self.protocol,
            "ontology": self.ontology,
            "performative": self.performative.value,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": _serialize_value(self.content),
        }
