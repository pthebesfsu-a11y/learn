# Session State Management - Implementation Guide

## Overview

The LearnMore chatbot now has **per-chapter session state management**, allowing it to maintain context awareness of which chapter the student is viewing and separate conversation histories for each chapter.

## Architecture

### Backend: Per-Chapter Sessions (`agents/host.py`)

**Key Features:**
1. **Session Storage**: Maintains separate conversation history for each chapter
2. **Chapter Context**: Automatically passes chapter context to the AI agent
3. **Scoped Tools**: Search and widget retrieval automatically filtered by current chapter

**Implementation:**

```python
class AgentD:
    def __init__(self, rag_service, storage_service):
        # Session storage: chapter_id -> conversation history
        self.sessions: Dict[str, List[Dict]] = {}

    async def chat(self, user_input: str, chapter_id: str = "General"):
        # Initialize session for this chapter if needed
        if chapter_id not in self.sessions:
            self.sessions[chapter_id] = []

        # Create chapter-specific tools
        chapter_tools = self._create_chapter_tools(chapter_id)

        # Execute with chapter context
        response = await executor.ainvoke({
            "input": user_input,
            "chapter_context": f"The student is currently viewing '{chapter_id}'"
        })

        # Store in session history
        self.sessions[chapter_id].append({
            "user": user_input,
            "assistant": response["output"]
        })

        return response["output"]
```

**Chapter-Specific Tools:**
- `SearchTextbook`: Automatically searches only the current chapter
- `GetInteractiveWidgets`: Returns widgets for the current chapter

### Frontend: Per-Chapter Message History (`components/ChatInterface.tsx`)

**Key Features:**
1. **Message Storage by Chapter**: Separate message arrays for each chapter
2. **Chapter Context Indicator**: Visual display of current chapter
3. **Auto-Switch**: Conversation context switches when user selects different chapter
4. **Auto-Scroll**: Automatically scrolls to latest message

**Implementation:**

```typescript
// Per-chapter message storage
const [messagesByChapter, setMessagesByChapter] = useState<Record<string, Message[]>>({
    "default": [/* initial messages */]
});

// Get current chapter's messages
const currentChapterKey = selectedChapterId || "default";
const messages = messagesByChapter[currentChapterKey] || messagesByChapter["default"];

// Pass chapter_id to backend
const chapterId = selectedChapterId || "General";
const url = `http://localhost:8000/chat?input_text=${input}&chapter_id=${chapterId}`;
```

## User Experience Flow

### 1. **No Chapter Selected**
```
UI: "Select a chapter for contextual answers"
Placeholder: "Ask anything about the textbook..."
Context: "General" chapter (searches all content)
```

### 2. **Chapter Selected**
```
UI: "Context: Chapter 1: Introduction to Science"
Placeholder: "Ask about Chapter 1: Introduction to Science..."
Bot: "Now viewing Chapter 1: Introduction to Science. Ask me anything about this chapter!"
```

### 3. **Switching Chapters**
```
User selects Chapter 2
- Frontend loads Chapter 2's conversation history (if exists)
- Or creates new conversation with welcome message
- Previous chapter's messages preserved
- Backend creates new session for Chapter 2
```

### 4. **Asking Questions**
```
User: "What is photosynthesis?"
- Frontend sends: chapter_id="Chapter 3: Plants and Energy"
- Backend searches only Chapter 3 content
- Host Agent knows chapter context in prompt
- Response specific to Chapter 3
```

## Benefits

### For Students
✅ **Contextual Answers**: Questions automatically scoped to current chapter
✅ **No Manual Specification**: Don't need to say "In Chapter 1..."
✅ **Conversation Continuity**: Each chapter has its own conversation thread
✅ **Visual Context**: Clear indicator of which chapter they're asking about

### For Accuracy
✅ **Reduced Confusion**: Agent doesn't mix content from different chapters
✅ **Better Retrieval**: Semantic search filtered by chapter improves relevance
✅ **Focused Responses**: Agent knows exact context, gives targeted answers

### For Learning Flow
✅ **Topic Isolation**: Each chapter feels like separate tutoring session
✅ **Easy Review**: Can go back to previous chapter conversations
✅ **Natural Navigation**: Follows textbook reading flow

## API Changes

### Before (No Chapter Context)
```bash
POST http://localhost:8000/chat?input_text=What%20is%20photosynthesis
# Searches all chapters, no context awareness
```

### After (With Chapter Context)
```bash
POST http://localhost:8000/chat?input_text=What%20is%20photosynthesis&chapter_id=Chapter%203%3A%20Plants%20and%20Energy
# Searches only Chapter 3, agent knows chapter context
```

## Technical Details

### Session Storage Structure (Backend)
```python
self.sessions = {
    "Chapter 1: Introduction to Science": [
        {"user": "What is science?", "assistant": "Science is..."},
        {"user": "Give me examples", "assistant": "Examples include..."}
    ],
    "Chapter 2: The Scientific Method": [
        {"user": "What are the steps?", "assistant": "The steps are..."}
    ],
    "General": [
        {"user": "What is this textbook about?", "assistant": "This textbook..."}
    ]
}
```

### Message Storage Structure (Frontend)
```typescript
messagesByChapter = {
    "Chapter 1: Introduction to Science": [
        { role: "bot", content: "Now viewing Chapter 1..." },
        { role: "user", content: "What is science?" },
        { role: "bot", content: "Science is..." }
    ],
    "Chapter 2: The Scientific Method": [
        { role: "bot", content: "Now viewing Chapter 2..." },
        { role: "user", content: "What are the steps?" },
        { role: "bot", content: "The steps are..." }
    ],
    "default": [
        { role: "bot", content: "Hi! Upload your textbook..." }
    ]
}
```

## Edge Cases Handled

### 1. No PDF Uploaded
- Uses "default" conversation
- Agent responds: "Please upload a textbook first"

### 2. Empty Chapter
- Still maintains session
- Agent can respond: "This chapter has no content yet"

### 3. Rapid Chapter Switching
- Frontend preserves all conversations
- No message loss
- Smooth transition between chapters

### 4. Backend Restart
- Sessions are in-memory (will be lost)
- Frontend messages preserved in browser
- User can continue where they left off in frontend

## Future Enhancements

### Potential Improvements:
1. **Persistent Sessions**: Store backend sessions in database/Redis
2. **Cross-Chapter Context**: Allow agent to reference other chapters when relevant
3. **Conversation Export**: Download chapter conversations for study
4. **Session Analytics**: Track which chapters students ask most questions about
5. **Multi-User Support**: Add user authentication and per-user sessions

## Testing the Feature

### 1. Start Backend
```bash
cd backend
source .venv/bin/activate
python main.py
```

### 2. Start Frontend
```bash
cd frontend
npm run dev
```

### 3. Test Flow
1. Open http://localhost:3000
2. Upload a PDF textbook
3. Select "Chapter 1" - notice welcome message
4. Ask: "What is this chapter about?"
5. Select "Chapter 2" - notice new welcome message
6. Ask: "Summarize this chapter"
7. Go back to "Chapter 1" - see previous conversation preserved

### 4. Verify Chapter Context
- Check that responses are specific to selected chapter
- Verify that "Context: Chapter X" shows in UI
- Confirm that switching chapters loads correct conversation

## Code Files Modified

### Backend
- `agents/host.py` - Added session management and chapter-scoped tools

### Frontend
- `app/page.tsx` - Pass `selectedChapterId` to `ChatInterface`
- `components/ChatInterface.tsx` - Complete rewrite with per-chapter state management

## Summary

The session state management implementation ensures that:
1. ✅ The chatbot knows which chapter the user is viewing
2. ✅ Each chapter has separate conversation history
3. ✅ Search results are scoped to current chapter
4. ✅ User experience is contextual and natural
5. ✅ No need to manually specify chapter in questions

This makes LearnMore feel like a personalized tutor that follows along with the student's reading progress!
