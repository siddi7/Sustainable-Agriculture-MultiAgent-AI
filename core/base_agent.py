"""
Base Agent Classes for Sustainable Agriculture Multi-Agent System
=================================================================

This module defines the base agent architecture and communication protocols
for the multi-agent system.
"""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
import openai
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config import CONFIG
from database.models import DatabaseManager

logger = logging.getLogger(__name__)

class Message:
    """Message class for inter-agent communication."""

    def __init__(self, sender: str, receiver: str, message_type: str,
                 content: Union[str, Dict], metadata: Dict = None):
        self.sender = sender
        self.receiver = receiver
        self.message_type = message_type
        self.content = content
        self.metadata = metadata or {}
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict:
        """Convert message to dictionary."""
        return {
            'sender': self.sender,
            'receiver': self.receiver,
            'message_type': self.message_type,
            'content': self.content,
            'metadata': self.metadata,
            'timestamp': self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Message':
        """Create message from dictionary."""
        msg = cls(
            sender=data['sender'],
            receiver=data['receiver'],
            message_type=data['message_type'],
            content=data['content'],
            metadata=data.get('metadata', {})
        )
        msg.timestamp = data.get('timestamp', datetime.now().isoformat())
        return msg

class BaseAgent(ABC):
    """Base class for all AI agents in the system."""

    def __init__(self, name: str, agent_type: str, config: Dict = None):
        self.name = name
        self.agent_type = agent_type
        self.config = config or CONFIG['agents_config'].get(agent_type, {})
        self.db = DatabaseManager()
        self.message_queue = asyncio.Queue()
        self.active = False
        self.logger = logging.getLogger(f"{self.__class__.__name__}")

        # Initialize OpenAI client
        openai.api_key = CONFIG['api_keys']['openai']

    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming message and return response."""
        pass

    @abstractmethod
    async def perform_task(self, task_data: Dict) -> Dict:
        """Perform the agent's primary task."""
        pass

    async def send_message(self, receiver: str, message_type: str,
                          content: Union[str, Dict], metadata: Dict = None) -> None:
        """Send message to another agent."""
        message = Message(
            sender=self.name,
            receiver=receiver,
            message_type=message_type,
            content=content,
            metadata=metadata
        )

        # Store message in database
        self.db.get_connection().execute('''
            INSERT INTO agent_conversations (session_id, agent_name, message_type,
                                           message_content, metadata, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('system', self.name, 'outgoing', json.dumps(content),
              json.dumps(metadata or {}), message.timestamp))

        self.db.get_connection().commit()

        # Add to receiver's queue (simplified - in real system would use message broker)
        self.logger.info(f"Message sent from {self.name} to {receiver}: {message_type}")

    async def receive_message(self, message: Message) -> None:
        """Receive and queue incoming message."""
        await self.message_queue.put(message)

        # Store incoming message
        self.db.get_connection().execute('''
            INSERT INTO agent_conversations (session_id, agent_name, message_type,
                                           message_content, metadata, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('system', self.name, 'incoming', json.dumps(message.content),
              json.dumps(message.metadata), message.timestamp))

        self.db.get_connection().commit()

    async def call_ai_model(self, prompt: str, system_message: str = None,
                           temperature: float = None, max_tokens: int = None) -> str:
        """Call OpenAI API for AI-powered responses."""
        try:
            messages = []
            if system_message:
                messages.append({"role": "system", "content": system_message})

            messages.append({"role": "user", "content": prompt})

            response = await openai.ChatCompletion.acreate(
                model=self.config.get('model', 'gpt-3.5-turbo'),
                messages=messages,
                temperature=temperature or self.config.get('temperature', 0.7),
                max_tokens=max_tokens or self.config.get('max_tokens', 1000),
                timeout=30
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            self.logger.error(f"AI model call failed: {e}")
            return f"Error: Unable to generate response due to {str(e)}"

    async def run(self):
        """Main agent loop."""
        self.active = True
        self.logger.info(f"Agent {self.name} started")

        try:
            while self.active:
                try:
                    # Wait for message with timeout
                    message = await asyncio.wait_for(
                        self.message_queue.get(),
                        timeout=1.0
                    )

                    # Process message
                    response = await self.process_message(message)

                    # Send response if any
                    if response:
                        await self.send_message(
                            receiver=message.sender,
                            message_type="response",
                            content=response.content,
                            metadata=response.metadata
                        )

                except asyncio.TimeoutError:
                    # No message received, perform maintenance tasks
                    await self.perform_maintenance()
                    continue

        except Exception as e:
            self.logger.error(f"Agent {self.name} error: {e}")
        finally:
            self.logger.info(f"Agent {self.name} stopped")

    async def perform_maintenance(self):
        """Perform periodic maintenance tasks."""
        pass

    def stop(self):
        """Stop the agent."""
        self.active = False
        self.db.close()

class AgentCoordinator:
    """Coordinates communication between agents."""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.tasks = []

    def register_agent(self, agent: BaseAgent):
        """Register an agent with the coordinator."""
        self.agents[agent.name] = agent
        logger.info(f"Agent {agent.name} registered")

    async def send_message(self, sender: str, receiver: str, message_type: str,
                          content: Union[str, Dict], metadata: Dict = None):
        """Send message between agents."""
        if receiver in self.agents:
            message = Message(sender, receiver, message_type, content, metadata)
            await self.agents[receiver].receive_message(message)
        else:
            logger.error(f"Agent {receiver} not found")

    async def broadcast(self, sender: str, message_type: str,
                       content: Union[str, Dict], metadata: Dict = None):
        """Broadcast message to all agents."""
        for agent_name, agent in self.agents.items():
            if agent_name != sender:
                message = Message(sender, agent_name, message_type, content, metadata)
                await agent.receive_message(message)

    async def start_all_agents(self):
        """Start all registered agents."""
        tasks = []
        for agent in self.agents.values():
            task = asyncio.create_task(agent.run())
            tasks.append(task)

        self.tasks = tasks
        logger.info("All agents started")

    def stop_all_agents(self):
        """Stop all agents."""
        for agent in self.agents.values():
            agent.stop()

        # Cancel all tasks
        for task in self.tasks:
            task.cancel()

        logger.info("All agents stopped")

# Global coordinator instance
coordinator = AgentCoordinator()
