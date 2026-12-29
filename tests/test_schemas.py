import unittest

from src.schemas.agent import AgentConfig
from src.schemas.messages import Message, MessageType, ToolCall
from src.schemas.response import ModelResponse, Usage
from src.schemas.session import Session
from src.schemas.task import Task, TaskStatus
from src.schemas.tool import Tool, ToolContext, ToolDefinition, ToolResult


class MessageSchemaTests(unittest.TestCase):
    def test_tool_message_round_trips_through_json(self):
        message = Message(
            type=MessageType.AGENT,
            content="I'll use the search tool.",
            tool_call=[
                ToolCall(
                    tool_name="search",
                    tool_id="call-1",
                    tool_input='{"query": "example"}',
                )
            ],
        )

        restored = Message.model_validate_json(message.model_dump_json())

        self.assertEqual(restored, message)


class TaskSchemaTests(unittest.TestCase):
    def test_task_uses_loop_defaults(self):
        task = Task(session_id="session-1", user_input="Do the work")

        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(task.iterations, 0)
        self.assertEqual(task.tool_calls, [])

    def test_tool_call_lists_are_independent_between_tasks(self):
        first = Task(session_id="session-1", user_input="First task")
        second = Task(session_id="session-2", user_input="Second task")

        first.tool_calls.append("search")

        self.assertEqual(first.tool_calls, ["search"])
        self.assertEqual(second.tool_calls, [])

    def test_task_round_trips_through_json(self):
        task = Task(
            session_id="session-1",
            user_input="Do the work",
            tool_calls=["search", "summarize"],
        )

        restored = Task.model_validate_json(task.model_dump_json())

        self.assertEqual(restored, task)


class SchemaModuleTests(unittest.TestCase):
    def test_all_schema_models_are_importable(self):
        self.assertIsNotNone(AgentConfig)
        self.assertIsNotNone(ModelResponse)
        self.assertIsNotNone(Session)
        self.assertIsNotNone(Tool)
        self.assertIsNotNone(ToolContext)
        self.assertIsNotNone(ToolDefinition)
        self.assertIsNotNone(ToolResult)
        self.assertIsNotNone(Usage)
