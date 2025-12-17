"""
Base classes for agent implementation.

Agents are autonomous entities that execute skills to accomplish tasks.
They can communicate with other agents and make decisions within their domain.
"""

from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import json
import logging
from datetime import datetime
from pathlib import Path
import uuid

from .skill_base import Skill, SkillOutput, SkillStatus, skill_registry


class AgentStatus(Enum):
    """Agent status."""
    IDLE = "idle"
    WORKING = "working"
    WAITING = "waiting"
    BLOCKED = "blocked"
    ERROR = "error"


class MessageType(Enum):
    """Agent message types."""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class AgentMessage:
    """Message between agents."""
    message_id: str
    from_agent: str
    to_agent: str  # Or "broadcast" for all
    message_type: MessageType
    topic: str
    payload: Dict[str, Any]
    timestamp: str
    priority: str = "normal"  # low, normal, high, urgent
    request_id: Optional[str] = None  # For responses


@dataclass
class AgentMetadata:
    """Agent metadata."""
    agent_id: str
    name: str
    domain: str
    description: str
    version: str
    autonomy_level: str  # low, medium, high
    skills: List[str]  # Skill IDs this agent can execute
    dependencies: List[str]  # Agent IDs this agent depends on


@dataclass
class AgentConfig:
    """Agent configuration."""
    metadata: AgentMetadata
    can_decide: List[str]  # Things agent can decide autonomously
    must_consult: List[str]  # Things agent must consult about
    cannot_decide: List[str]  # Things agent cannot decide
    communication_protocols: Dict[str, Any]


@dataclass
class TaskAssignment:
    """Task assigned to an agent."""
    task_id: str
    description: str
    skills_required: List[str]
    inputs: Dict[str, Any]
    priority: str
    deadline: Optional[str] = None
    assigned_at: str = field(default_factory=lambda: datetime.now().isoformat())


class Agent(ABC):
    """
    Base class for all agents.

    Each agent must implement:
    - config: Agent configuration
    - plan_task: Plan how to accomplish a task
    - execute_task: Execute a task
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize agent."""
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        self.status = AgentStatus.IDLE
        self.current_task: Optional[TaskAssignment] = None
        self.message_queue: List[AgentMessage] = []
        self.completed_tasks: List[str] = []
        self.failed_tasks: List[str] = []

    @property
    @abstractmethod
    def config(self) -> AgentConfig:
        """Return agent configuration."""
        pass

    @abstractmethod
    def plan_task(self, task: TaskAssignment) -> List[str]:
        """
        Plan how to accomplish a task.

        Args:
            task: Task assignment

        Returns:
            List of skill IDs to execute in order
        """
        pass

    @abstractmethod
    def execute_task(self, task: TaskAssignment) -> Dict[str, Any]:
        """
        Execute a task.

        Args:
            task: Task assignment

        Returns:
            Task execution result
        """
        pass

    def can_execute_skill(self, skill_id: str) -> bool:
        """
        Check if agent can execute a skill.

        Args:
            skill_id: Skill identifier

        Returns:
            True if agent has this skill
        """
        return skill_id in self.config.metadata.skills

    def execute_skill(self, skill_id: str, params: Dict[str, Any]) -> SkillOutput:
        """
        Execute a skill.

        Args:
            skill_id: Skill identifier
            params: Skill parameters

        Returns:
            Skill execution output
        """
        if not self.can_execute_skill(skill_id):
            return SkillOutput(
                status=SkillStatus.FAILED,
                error=f"Agent {self.config.metadata.agent_id} cannot execute skill {skill_id}"
            )

        # Get skill from registry
        skill_class = skill_registry.get(skill_id)
        if not skill_class:
            return SkillOutput(
                status=SkillStatus.FAILED,
                error=f"Skill not found: {skill_id}"
            )

        # Execute skill
        skill_instance = skill_class(logger=self.logger)
        context = {
            "agent_id": self.config.metadata.agent_id,
            "task_id": self.current_task.task_id if self.current_task else None
        }

        return skill_instance.run(params, context)

    def send_message(self, to_agent: str, message_type: MessageType, topic: str, payload: Dict[str, Any]) -> str:
        """
        Send a message to another agent.

        Args:
            to_agent: Target agent ID
            message_type: Type of message
            topic: Message topic
            payload: Message payload

        Returns:
            Message ID
        """
        message_id = str(uuid.uuid4())
        message = AgentMessage(
            message_id=message_id,
            from_agent=self.config.metadata.agent_id,
            to_agent=to_agent,
            message_type=message_type,
            topic=topic,
            payload=payload,
            timestamp=datetime.now().isoformat()
        )

        self.logger.info(f"Sending message to {to_agent}: {topic}")

        # In a real implementation, this would go through a message bus
        # For now, we'll log it
        self._log_message(message)

        return message_id

    def receive_message(self, message: AgentMessage) -> None:
        """
        Receive a message from another agent.

        Args:
            message: Received message
        """
        self.logger.info(f"Received message from {message.from_agent}: {message.topic}")
        self.message_queue.append(message)

        # Process message based on type
        if message.message_type == MessageType.REQUEST:
            self._handle_request(message)
        elif message.message_type == MessageType.RESPONSE:
            self._handle_response(message)
        elif message.message_type == MessageType.NOTIFICATION:
            self._handle_notification(message)
        elif message.message_type == MessageType.ERROR:
            self._handle_error(message)

    def _handle_request(self, message: AgentMessage) -> None:
        """Handle request message."""
        # Subclasses can override
        pass

    def _handle_response(self, message: AgentMessage) -> None:
        """Handle response message."""
        # Subclasses can override
        pass

    def _handle_notification(self, message: AgentMessage) -> None:
        """Handle notification message."""
        # Subclasses can override
        pass

    def _handle_error(self, message: AgentMessage) -> None:
        """Handle error message."""
        self.logger.error(f"Error from {message.from_agent}: {message.payload.get('error_message')}")

    def _log_message(self, message: AgentMessage) -> None:
        """Log a message."""
        log_dir = Path(".agents/logs")
        log_dir.mkdir(parents=True, exist_ok=True)

        log_file = log_dir / f"{self.config.metadata.agent_id}_messages.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps({
                "message_id": message.message_id,
                "from": message.from_agent,
                "to": message.to_agent,
                "type": message.message_type.value,
                "topic": message.topic,
                "payload": message.payload,
                "timestamp": message.timestamp
            }) + "\n")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current agent status.

        Returns:
            Status dictionary
        """
        return {
            "agent_id": self.config.metadata.agent_id,
            "agent_name": self.config.metadata.name,
            "status": self.status.value,
            "current_task": self.current_task.task_id if self.current_task else None,
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "pending_messages": len(self.message_queue)
        }


class AgentRegistry:
    """Registry for all agents."""

    def __init__(self):
        """Initialize agent registry."""
        self._agents: Dict[str, Agent] = {}
        self.logger = logging.getLogger(self.__class__.__name__)

    def register(self, agent: Agent) -> None:
        """
        Register an agent.

        Args:
            agent: Agent to register
        """
        agent_id = agent.config.metadata.agent_id
        if agent_id in self._agents:
            self.logger.warning(f"Agent {agent_id} already registered, overwriting")

        self._agents[agent_id] = agent
        self.logger.info(f"Registered agent: {agent_id}")

    def get(self, agent_id: str) -> Optional[Agent]:
        """
        Get an agent by ID.

        Args:
            agent_id: Agent identifier

        Returns:
            Agent or None if not found
        """
        return self._agents.get(agent_id)

    def list_all(self) -> List[AgentMetadata]:
        """
        List all registered agents.

        Returns:
            List of agent metadata
        """
        return [agent.config.metadata for agent in self._agents.values()]

    def get_status_all(self) -> List[Dict[str, Any]]:
        """
        Get status of all agents.

        Returns:
            List of agent statuses
        """
        return [agent.get_status() for agent in self._agents.values()]


# Global agent registry
agent_registry = AgentRegistry()


def register_agent(agent: Agent) -> Agent:
    """
    Register an agent in the global registry.

    Args:
        agent: Agent to register

    Returns:
        The agent (for chaining)
    """
    agent_registry.register(agent)
    return agent
