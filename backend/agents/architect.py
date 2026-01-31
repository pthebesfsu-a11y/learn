from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field
from typing import List

class UISpec(BaseModel):
    title: str = Field(description="Title of the interactive component")
    type: str = Field(description="Type of UI (simulation, visualization, quiz, game)")
    description: str = Field(description="Detailed description of the interactive behavior and goal")
    context_snippet: str = Field(description="The specific text from the chapter that this interaction is based on")
    learning_objective: str = Field(description="What the user should learn from this interaction")

class UIList(BaseModel):
    specs: List[UISpec]

class AgentB:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o")

    async def analyze_chapter(self, chapter_content: str) -> List[UISpec]:
        prompt = PromptTemplate.from_template("""
        You are an Educational Architect designed to transform static textbooks into active learning experiences.
        Analyze the provided chapter content and identify 1-3 key opportunities for high-value interactive content.
        
        Focus on complex concepts that are hard to understand with text alone, such as:
        - Dynamic processes (e.g., Photosynthesis, Physics engines, Economic cycles)
        - Spatial relationships (e.g., Anatomy, Astronomy, Geometry, Solar System) - for these, suggest 3D visualizations
        - Cause-and-effect systems (e.g., Chemical reactions, Ecological balance)
        
        Do NOT suggest simple flashcards or multiple choice quizzes unless they are gamified or part of a larger simulation.
        Prioritize "Playable Explanations".
        
        Chapter Content:
        {content}
        
        Return a list of detailed UI specifications wrapped in a 'specs' key.
        """)
        
        chain = prompt | self.llm.with_structured_output(UIList)
        result = await chain.ainvoke({"content": chapter_content})
        return result.specs
