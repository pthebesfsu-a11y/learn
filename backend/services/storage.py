import json
import os
import uuid
from typing import Dict, List, Optional

class StorageService:
    def __init__(self, data_dir="./data"):
        self.data_dir = data_dir
        self.artifacts_dir = os.path.join(data_dir, "artifacts")
        self.components_file = os.path.join(data_dir, "components.json")
        
        for d in [self.data_dir, self.artifacts_dir]:
            if not os.path.exists(d):
                os.makedirs(d)
                
        if not os.path.exists(self.components_file):
            with open(self.components_file, "w") as f:
                json.dump({}, f)

    def save_artifact(self, chapter_id: str, title: str, content: str, description: str, artifact_type: str) -> str:
        artifact_id = str(uuid.uuid4())
        filename = f"{artifact_id}.html"
        file_path = os.path.join(self.artifacts_dir, filename)
        
        # Save content to file
        with open(file_path, "w") as f:
            f.write(content)
            
        # Update metadata
        self._update_index(chapter_id, {
            "id": artifact_id,
            "title": title,
            "description": description,
            "type": artifact_type,
            "filename": filename
        })
        
        return artifact_id

    def _update_index(self, chapter_id: str, metadata: Dict):
        with open(self.components_file, "r") as f:
            data = json.load(f)
        
        if chapter_id not in data:
            data[chapter_id] = []
            
        data[chapter_id].append(metadata)
        
        with open(self.components_file, "w") as f:
            json.dump(data, f, indent=2)

    def get_artifacts(self, chapter_id: str) -> List[Dict]:
        with open(self.components_file, "r") as f:
            data = json.load(f)

        # Try exact match first
        if chapter_id in data:
            return data[chapter_id]

        # Fallback: Try matching without subtitle (backward compatibility)
        # e.g., "Chapter 1: Introduction" -> "Chapter 1"
        if ":" in chapter_id:
            chapter_base = chapter_id.split(":")[0].strip()
            if chapter_base in data:
                return data[chapter_base]

        return []

    def get_artifact_path(self, artifact_id: str) -> Optional[str]:
        filename = f"{artifact_id}.html"
        path = os.path.join(self.artifacts_dir, filename)
        return path if os.path.exists(path) else None
