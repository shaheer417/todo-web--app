"""
Base classes and utilities for skills implementation.

Skills are atomic, reusable capabilities that agents can execute.
Each skill has clear inputs, outputs, and success criteria.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
from abc import ABC, abstractmethod
import json
import logging
from datetime import datetime
from pathlib import Path


class SkillStatus(Enum):
    """Skill execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class SkillInput:
    """Input parameters for skill execution."""
    params: Dict[str, Any]
    context: Dict[str, Any]


@dataclass
class SkillOutput:
    """Output from skill execution."""
    status: SkillStatus
    result: Optional[Any] = None
    error: Optional[str] = None
    artifacts: Optional[List[str]] = None  # Paths to created files
    logs: Optional[List[str]] = None
    duration: Optional[float] = None  # Execution time in seconds


@dataclass
class SkillMetadata:
    """Metadata about a skill."""
    skill_id: str
    name: str
    description: str
    category: str
    version: str
    dependencies: List[str]  # Other skill IDs this depends on
    inputs_schema: Dict[str, Any]  # JSON schema for inputs
    outputs_schema: Dict[str, Any]  # JSON schema for outputs


class Skill(ABC):
    """
    Base class for all skills.

    Each skill must implement:
    - metadata: Skill information
    - validate_inputs: Check if inputs are valid
    - execute: Perform the skill's action
    - get_success_criteria: Define what success looks like
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize skill."""
        self.logger = logger or logging.getLogger(self.__class__.__name__)
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None

    @property
    @abstractmethod
    def metadata(self) -> SkillMetadata:
        """Return skill metadata."""
        pass

    @abstractmethod
    def validate_inputs(self, inputs: SkillInput) -> tuple[bool, Optional[str]]:
        """
        Validate input parameters.

        Returns:
            (is_valid, error_message)
        """
        pass

    @abstractmethod
    def execute(self, inputs: SkillInput) -> SkillOutput:
        """
        Execute the skill.

        Args:
            inputs: Skill input parameters

        Returns:
            Skill execution output
        """
        pass

    @abstractmethod
    def get_success_criteria(self) -> List[str]:
        """
        Get checklist of success criteria.

        Returns:
            List of criteria that must be met for success
        """
        pass

    def run(self, params: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> SkillOutput:
        """
        Run the skill with given parameters.

        This is the main entry point for skill execution.
        Handles validation, execution, timing, and error handling.

        Args:
            params: Skill parameters
            context: Execution context (optional)

        Returns:
            Skill execution output
        """
        self._start_time = datetime.now()
        context = context or {}

        # Create input
        skill_input = SkillInput(params=params, context=context)

        # Validate inputs
        is_valid, error_message = self.validate_inputs(skill_input)
        if not is_valid:
            self.logger.error(f"Invalid inputs: {error_message}")
            return SkillOutput(
                status=SkillStatus.FAILED,
                error=f"Input validation failed: {error_message}"
            )

        # Execute skill
        try:
            self.logger.info(f"Executing skill: {self.metadata.skill_id}")
            output = self.execute(skill_input)

            # Calculate duration
            self._end_time = datetime.now()
            duration = (self._end_time - self._start_time).total_seconds()
            output.duration = duration

            self.logger.info(f"Skill completed in {duration:.2f}s with status: {output.status}")
            return output

        except Exception as e:
            self.logger.exception(f"Skill execution failed: {str(e)}")
            self._end_time = datetime.now()
            duration = (self._end_time - self._start_time).total_seconds()

            return SkillOutput(
                status=SkillStatus.FAILED,
                error=str(e),
                duration=duration
            )

    def verify_success_criteria(self, output: SkillOutput) -> tuple[bool, List[str]]:
        """
        Verify if success criteria are met.

        Args:
            output: Skill execution output

        Returns:
            (all_criteria_met, failed_criteria)
        """
        criteria = self.get_success_criteria()
        failed = []

        # Basic check: status must be SUCCESS
        if output.status != SkillStatus.SUCCESS:
            failed.append("Skill status is not SUCCESS")

        # Check for errors
        if output.error:
            failed.append(f"Skill produced error: {output.error}")

        # Subclasses can override to add more checks

        return len(failed) == 0, failed


class SkillRegistry:
    """Registry for all available skills."""

    def __init__(self):
        """Initialize skill registry."""
        self._skills: Dict[str, type[Skill]] = {}
        self.logger = logging.getLogger(self.__class__.__name__)

    def register(self, skill_class: type[Skill]) -> None:
        """
        Register a skill class.

        Args:
            skill_class: Skill class to register
        """
        # Instantiate to get metadata
        skill_instance = skill_class()
        skill_id = skill_instance.metadata.skill_id

        if skill_id in self._skills:
            self.logger.warning(f"Skill {skill_id} already registered, overwriting")

        self._skills[skill_id] = skill_class
        self.logger.info(f"Registered skill: {skill_id}")

    def get(self, skill_id: str) -> Optional[type[Skill]]:
        """
        Get a skill class by ID.

        Args:
            skill_id: Skill identifier

        Returns:
            Skill class or None if not found
        """
        return self._skills.get(skill_id)

    def list_all(self) -> List[SkillMetadata]:
        """
        List all registered skills.

        Returns:
            List of skill metadata
        """
        metadata_list = []
        for skill_class in self._skills.values():
            skill_instance = skill_class()
            metadata_list.append(skill_instance.metadata)
        return metadata_list

    def list_by_category(self, category: str) -> List[SkillMetadata]:
        """
        List skills in a specific category.

        Args:
            category: Category name

        Returns:
            List of skill metadata for that category
        """
        all_skills = self.list_all()
        return [s for s in all_skills if s.category == category]


# Global skill registry
skill_registry = SkillRegistry()


def register_skill(skill_class: type[Skill]) -> type[Skill]:
    """
    Decorator to register a skill.

    Usage:
        @register_skill
        class MySkill(Skill):
            ...
    """
    skill_registry.register(skill_class)
    return skill_class


# Utility functions

def load_skills_from_directory(directory: Path) -> int:
    """
    Load all skill modules from a directory.

    Args:
        directory: Directory containing skill modules

    Returns:
        Number of skills loaded
    """
    import importlib.util
    import sys

    count = 0
    for skill_file in directory.rglob("*.py"):
        if skill_file.name.startswith("_"):
            continue

        # Load module
        module_name = f"skills.{skill_file.stem}"
        spec = importlib.util.spec_from_file_location(module_name, skill_file)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            count += 1

    return count


def execute_skill(skill_id: str, params: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> SkillOutput:
    """
    Execute a skill by ID.

    Args:
        skill_id: Skill identifier
        params: Skill parameters
        context: Execution context

    Returns:
        Skill execution output
    """
    skill_class = skill_registry.get(skill_id)
    if not skill_class:
        return SkillOutput(
            status=SkillStatus.FAILED,
            error=f"Skill not found: {skill_id}"
        )

    skill_instance = skill_class()
    return skill_instance.run(params, context)
