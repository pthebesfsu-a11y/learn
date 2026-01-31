from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from typing import Dict, List

class AgentD:
    def __init__(self, rag_service, storage_service):
        self.llm = ChatOpenAI(model="gpt-4o")
        self.rag = rag_service
        self.storage = storage_service

        # Session storage: chapter_id -> conversation history
        self.sessions: Dict[str, List[Dict]] = {}

    def _create_tools(self, chapter_id: str):
        """Create tools that automatically use the current chapter context."""
        return [
            Tool(
                name="SearchTextbook",
                func=lambda query: self.rag.query(query, chapter_id),
                description="Search textbook content for information. Input: search query text."
            ),
            Tool(
                name="GetInteractiveWidgets",
                func=lambda _: self.storage.get_artifacts(chapter_id),
                description="Get interactive widgets for this chapter. Input: empty or chapter name."
            )
        ]

    def _get_system_prompt(self, chapter_id: str, chat_history: str) -> str:
        """Build the system prompt."""
        return f"""You are the LearnMore Host, a helpful teaching assistant for high school students.

CURRENT CHAPTER: {chapter_id}

CONVERSATION HISTORY:
{chat_history}

Your goal is to help students learn from their textbooks. When they ask questions:
1. Use SearchTextbook to find relevant information
2. Use GetInteractiveWidgets to show available interactive tools
3. Provide clear, educational answers

If a topic is not covered in the textbook, say so politely."""

    async def chat(self, user_input: str, chapter_id: str = "General"):
        """
        Chat with context awareness of the current chapter.
        Uses LLM tool calling.
        """
        # Initialize session if needed
        if chapter_id not in self.sessions:
            self.sessions[chapter_id] = []

        # Build chat history string
        chat_history = "\n".join(
            f"{msg['user']}: {msg['assistant']}"
            for msg in self.sessions[chapter_id]
        ) or "No previous conversation."

        # Create tools
        tools = self._create_tools(chapter_id)

        # Bind tools to LLM
        llm_with_tools = self.llm.bind_tools(tools)

        # First LLM call
        messages = [
            SystemMessage(content=self._get_system_prompt(chapter_id, chat_history)),
            HumanMessage(content=user_input)
        ]

        response = await llm_with_tools.ainvoke(messages)

        # Handle tool calls
        if response.tool_calls:
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]

                # Execute tool
                if tool_name == "SearchTextbook":
                    result = self.rag.query(tool_args.get("query", ""), chapter_id)
                elif tool_name == "GetInteractiveWidgets":
                    result = self.storage.get_artifacts(chapter_id)
                else:
                    result = f"Unknown tool: {tool_name}"

                # Add tool result as message
                messages.append(AIMessage(content=response.content))
                messages.append(
                    HumanMessage(
                        content=f"Tool {tool_name} returned: {result}",
                        tool_calls=[tool_call]
                    )
                )

            # Get final response
            final_response = await llm_with_tools.ainvoke(messages)
            answer = final_response.content
        else:
            answer = response.content

        # Store in session history
        self.sessions[chapter_id].append({
            "user": user_input,
            "assistant": answer
        })

        return answer

    def get_session_history(self, chapter_id: str) -> List[Dict]:
        """Retrieve conversation history for a specific chapter."""
        return self.sessions.get(chapter_id, [])

    def clear_session(self, chapter_id: str):
        """Clear conversation history for a specific chapter."""
        if chapter_id in self.sessions:
            del self.sessions[chapter_id]
