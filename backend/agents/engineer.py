from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
import os

class AgentC:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o")

    async def generate_component(self, ui_spec: dict, context: str) -> str:
        prompt = PromptTemplate.from_template("""
        You are an Expert Frontend Engineer specializing in Educational Technology.
        Your task is to create a SELF-CONTAINED HTML5 interactive simulation based on the specification.
        
        Requirements:
        1. **Single File**: Output a single HTML string containing all CSS (in <style>) and JS (in <script>).
        2. **Styling**: Use Tailwind CSS via CDN. Make it look modern, clean, and premium.
        3. **Interactivity**: The simulation must be fully functional. Users should be able to click, drag, toggle, or input data to see results.
        4. **Responsive**: Ensure it works well in an iframe container.
        5. **No External Logic**: All logic must be in the vanilla JavaScript within the file. For 3D spatial visualizations (solar system, anatomy, geometry, astronomy), use Three.js via CDN. For 2D visualizations, you can use Chart.js or p5.js if needed. Vanilla JS + DOM manipulation is preferred for simple 2D interactions.
        
        UI Specification:
        {ui_spec}
        
        Context/Content Base:
        {context}
        
        Return ONLY the raw HTML code. Do not wrap in markdown code blocks.
        """)
        
        chain = prompt | self.llm
        response = await chain.ainvoke({
            "ui_spec": str(ui_spec),
            "context": context
        })
        
        content = response.content
        # Strip markdown if present
        if content.startswith("```html"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        return content.strip()
