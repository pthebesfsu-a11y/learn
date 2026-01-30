from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
import uvicorn
import shutil
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

from services.rag import RAGService
from services.storage import StorageService
from agents.architect import AgentB
from agents.engineer import AgentC
from agents.host import AgentD

app = FastAPI(title="LearnMore API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Services & Agents
rag_service = RAGService()
storage_service = StorageService()
agent_b = AgentB()
agent_c = AgentC()
agent_d = AgentD(rag_service, storage_service)

@app.get("/")
async def root():
    return {"message": "Welcome to LearnMore API"}

@app.post("/upload")
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # Save file locally
    temp_path = f"./data/{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process in background
    background_tasks.add_task(process_textbook, temp_path)
    
    return {"filename": file.filename, "status": "processing_started"}

async def process_textbook(file_path: str):
    print(f"Processing {file_path} for RAG...")
    # 1. RAG Processing
    rag_result = await rag_service.process_pdf(file_path)
    
    chapters = rag_service.get_chapters()
    print(f"Found chapters: {chapters}")
    
    # 2. Iterate through chapters and generate content
    # For prototype speed, limit to first 3 detected chapters or "General"
    target_chapters = chapters[:3] if chapters else ["General"]
    
    for chapter_id in target_chapters:
        print(f"Analyzing Chapter: {chapter_id}")
        chapter_content = rag_service.get_chapter_content(chapter_id)
        
        # 3. Architect Analysis (Agent B)
        print(f"Architect analyzing {chapter_id}...")
        ui_specs = await agent_b.analyze_chapter(chapter_content[:15000]) # Limit context window if needed
        
        # 4. Engineer Coding (Agent C)
        if isinstance(ui_specs, list):
            for spec in ui_specs:
                print(f"Generating artifact: {spec.title}")
                code = await agent_c.generate_component(spec.dict(), spec.context_snippet)
                storage_service.save_artifact(
                    chapter_id=chapter_id,
                    title=spec.title,
                    content=code,
                    description=spec.description,
                    artifact_type=spec.type
                )
    
    print("Processing complete.")

@app.get("/chapters")
async def get_chapters():
    return {"chapters": rag_service.get_chapters()}

@app.get("/chapter/{chapter_id}/artifacts")
async def get_chapter_artifacts(chapter_id: str):
    return storage_service.get_artifacts(chapter_id)

@app.get("/artifact/{artifact_id}")
async def get_artifact(artifact_id: str):
    path = storage_service.get_artifact_path(artifact_id)
    if not path:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return FileResponse(path)

@app.post("/chat")
async def chat(input_text: str, chapter_id: str = "General"):
    response = await agent_d.chat(input_text, chapter_id)
    return {"response": response}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
