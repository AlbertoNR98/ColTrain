# src/protocol/bus.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.protocol.acl import ACLMessage, Performative


class MessageBus:
    """
    Gestiona el envío y la recepción de mensajes entre agentes.

    Attributes:
        _inboxes: Buzones con los mensajes pendientes de cada agente.
        _history: Historial de todos los mensajes enviados.
    """

    def __init__(self) -> None:
        """
        Crea un bus de mensajes vacío.
        """
        self._inboxes: dict[str, list[ACLMessage]] = {}
        self._history: list[ACLMessage] = []

    def register(self, agent_id: str) -> None:
        """
        Registra un agente y crea su buzón si todavía no existe.

        Args:
            agent_id: Identificador del agente.

        Raises:
            ValueError: Si el identificador está vacío.
        """
        if not agent_id.strip():
            raise ValueError("agent_id no puede estar vacío.")
        self._inboxes.setdefault(agent_id, [])

    @property
    def registered_agents(self) -> list[str]:
        """
        Devuelve los identificadores de los agentes registrados.
        """
        return list(self._inboxes.keys())

    def send(self, message: ACLMessage) -> None:
        """
        Envía un mensaje al buzón del destinatario y lo guarda en el historial.

        Args:
            message: Mensaje ACL que se quiere enviar.

        Raises:
            KeyError: Si el destinatario no está registrado.
        """
        if message.receiver not in self._inboxes:
            raise KeyError(
                f"El destinatario '{message.receiver}' no está registrado en el MessageBus."
            )

        self._inboxes[message.receiver].append(message)
        self._history.append(message)

    def broadcast(
        self,
        sender: str,
        receivers: list[str],
        performative: Performative,
        conversation_id: str,
        content: dict[str, Any],
    ) -> list[ACLMessage]:
        """
        Envía un mismo mensaje a varios agentes.

        Args:
            sender: Identificador del agente que envía el mensaje.
            receivers: Agentes que recibirán el mensaje.
            performative: Tipo de mensaje ACL.
            conversation_id: Identificador de la conversación.
            content: Datos que se quieren enviar.

        Returns:
            Lista de mensajes enviados.
        """
        sent: list[ACLMessage] = []

        for receiver in receivers:
            msg = ACLMessage(
                performative=performative,
                sender=sender,
                receiver=receiver,
                conversation_id=conversation_id,
                content=content,
            )
            self.send(msg)
            sent.append(msg)

        return sent

    def receive(
        self,
        agent_id: str,
        performative: Performative | None = None,
        conversation_id: str | None = None,
    ) -> list[ACLMessage]:
        """
        Recoge los mensajes pendientes de un agente.

        Se pueden aplicar filtros por tipo de mensaje y conversación. Los mensajes
        que no coincidan se mantienen en el buzón.

        Args:
            agent_id: Identificador del agente que recibe los mensajes.
            performative: Tipo de mensaje que se quiere recibir.
            conversation_id: Conversación a la que deben pertenecer los mensajes.

        Returns:
            Mensajes que coinciden con los filtros, en orden de llegada.

        Raises:
            KeyError: Si el agente no está registrado.
        """
        if agent_id not in self._inboxes:
            raise KeyError(
                f"El agente '{agent_id}' no está registrado en el MessageBus."
            )

        matched: list[ACLMessage] = []
        remaining: list[ACLMessage] = []

        for msg in self._inboxes[agent_id]:
            # Comprueba si el mensaje cumple los filtros indicados
            perf_ok = performative is None or msg.performative == performative
            conv_ok = conversation_id is None or msg.conversation_id == conversation_id

            if perf_ok and conv_ok:
                matched.append(msg)
            else:
                remaining.append(msg)

        # Los mensajes que no coinciden siguen pendientes
        self._inboxes[agent_id] = remaining
        return matched

    def get_trace(self, conversation_id: str | None = None) -> list[dict[str, Any]]:
        """
        Devuelve el historial de mensajes en formato de diccionario.

        Args:
            conversation_id: Identificador de la conversación que se quiere consultar.
                Si no se indica, devuelve todos los mensajes.

        Returns:
            Lista de mensajes serializados en orden cronológico.
        """
        messages = (
            self._history
            if conversation_id is None
            else [m for m in self._history if m.conversation_id == conversation_id]
        )
        return [m.to_dict() for m in messages]

    def export_trace(self, output_path: str | Path) -> Path:
        """
        Guarda el historial de mensajes en un archivo JSON.

        Args:
            output_path: Ruta donde se guardará el archivo.

        Returns:
            Ruta del archivo JSON generado.
        """
        dest = Path(output_path)

        # Crea las carpetas necesarias si todavía no existen
        dest.parent.mkdir(parents=True, exist_ok=True)

        with dest.open("w", encoding="utf-8") as fh:
            json.dump(self.get_trace(), fh, indent=2, ensure_ascii=False)

        return dest

    def clear(self) -> None:
        """
        Vacía los buzones y elimina el historial de mensajes.
        """
        for inbox in self._inboxes.values():
            inbox.clear()

        self._history.clear()
