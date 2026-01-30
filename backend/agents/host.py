from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import Tool
import os

class AgentD:
    def __init__(self, rag_service, storage_service):
        self.llm = ChatOpenAI(model="gpt-4o")
        self.rag = rag_service
        self.storage = storage_service
        
        # Define Tools
        self.tools = [
            Tool(
                name="SearchTextbook",
                func=self.rag.query,
                description="Search the textbook content for specific information."
            ),
            Tool(
                name="GetInteractiveWidgets",
                func=self.storage.get_artifacts,
                description="Retrieve available interactive widgets for a chapter."
            )
        ]
        
        template = """
        You are the LearnMore Host. You help high school students learn from their textbooks.
        You can search the textbook and provide interactive widgets if available.
        If a topic is not in the textbook, politely explain that it's not covered in this course.
        
        TOOLS:
        ------
        {tools}
        
        FORMAT:
        -------
        Use the following format:
        Question: the input question you must answer
        Thought: you should always think about what to do
        Action: the action to take, should be one of [{tool_names}]
        Action Input: the input to the action
        Observation: the result of the action
        ... (this Thought/Action/Action Input/Observation can repeat N times)
        Thought: I now know the final answer
        Final Answer: the final answer to the original input question
        
        Question: {input}
        {agent_scratchpad}
        """
        
        prompt = PromptTemplate.from_template(template)
        agent = create_react_agent(self.llm, self.tools, prompt)
        self.executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    async def chat(self, user_input: str, chapter_id: str = None):
        response = await self.executor.ainvoke({"input": user_input})
        return response["output"]
