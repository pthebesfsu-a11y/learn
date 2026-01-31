#!/usr/bin/env python3
"""
Test script to verify chapter detection fix.
Tests the two-pass algorithm with mock data.
"""

import re
from typing import List

class MockDocument:
    def __init__(self, page_content, page_num):
        self.page_content = page_content
        self.metadata = {"page": page_num, "chapter_id": None}

def test_chapter_detection():
    """Test the two-pass chapter detection algorithm."""

    # Create mock chunks simulating a textbook (in page order like PyPDFLoader returns)
    raw_chunks = [
        MockDocument("Some introductory content without a chapter header...", 0),
        MockDocument("Chapter 1: Introduction to Science\n\nThis chapter covers the basics of scientific inquiry...", 1),
        MockDocument("The scientific method involves observation, hypothesis, and testing...", 2),
        MockDocument("Chapter 2: The Scientific Method\n\nIn this chapter we'll learn about controlled experiments...", 5),
        MockDocument("Variables are important in experiments. We have independent and dependent variables...", 6),
        MockDocument("Chapter 3: Matter and Energy\n\nEverything is made of matter...", 10),
        MockDocument("Energy cannot be created or destroyed...", 11),
        MockDocument("Chapter 10: Life Cycles\n\nAnimals go through different life stages...", 20),
        MockDocument("Metamorphosis is a dramatic change in form...", 21),
    ]

    # Pass 1: Discover all chapters with full titles
    chapter_registry = []
    for idx, chunk in enumerate(raw_chunks):
        first_lines = '\n'.join(chunk.page_content.split('\n')[:5]).strip()
        match = re.match(r"^(Chapter|Unit|Section)\s+(\d+)[\s:]*(.*)$",
                       first_lines, re.IGNORECASE | re.MULTILINE)
        if match:
            prefix = match.group(1)
            number = int(match.group(2))
            subtitle = match.group(3).strip()
            full_title = f"{prefix} {number}"
            if subtitle:
                full_title += f": {subtitle}"
            chapter_registry.append({
                'title': full_title,
                'number': number,
                'chunk_index': idx
            })

    # Sort by chapter number
    chapter_registry.sort(key=lambda c: c['number'])

    print("Discovered chapters:")
    for ch in chapter_registry:
        print(f"  {ch['title']} (number={ch['number']}, chunk_index={ch['chunk_index']})")

    # Pass 2: Assign chunks to chapters
    # Create a mapping of chunk index to chapter title
    index_to_chapter = {}
    for chapter in chapter_registry:
        index_to_chapter[chapter['chunk_index']] = chapter['title']

    chunks = []
    current_chapter = "General"
    for idx, chunk in enumerate(raw_chunks):
        # Check if this chunk starts a new chapter
        if idx in index_to_chapter:
            current_chapter = index_to_chapter[idx]
        chunk.metadata["chapter_id"] = current_chapter
        chunks.append(chunk)

    print("\n\nChunk assignments:")
    for idx, chunk in enumerate(chunks):
        preview = chunk.page_content[:60].replace('\n', ' ')
        print(f"  Chunk {idx}: '{preview}...' -> {chunk.metadata['chapter_id']}")

    # Get unique chapters (simulating get_chapters method)
    chapter_set = set(c.metadata["chapter_id"] for c in chunks)
    chapters = [ch for ch in chapter_set if ch != "General"]

    # Extract numeric value for sorting
    def extract_number(chapter_str):
        match = re.search(r'\d+', chapter_str)
        return int(match.group()) if match else 0

    chapters.sort(key=extract_number)

    # Add General at end if exists
    if "General" in chapter_set:
        chapters.append("General")

    print("\n\nFinal chapter order:")
    for i, ch in enumerate(chapters):
        print(f"  {i+1}. {ch}")

    # Verify expectations
    print("\n\n=== VERIFICATION ===")

    # Check 1: Chapters are in numeric order
    chapter_numbers = []
    for ch in chapters:
        if ch != "General":
            match = re.search(r'\d+', ch)
            if match:
                chapter_numbers.append(int(match.group()))

    is_sorted = chapter_numbers == sorted(chapter_numbers)
    print(f"✓ Chapters in numeric order: {is_sorted} (order: {chapter_numbers})")

    # Check 2: Full titles captured
    has_full_titles = any(":" in ch for ch in chapters if ch != "General")
    print(f"✓ Full chapter titles captured: {has_full_titles}")

    # Check 3: General appears last
    general_last = chapters[-1] == "General" if "General" in chapters else True
    print(f"✓ 'General' appears last: {general_last}")

    # Check 4: No duplicates
    no_duplicates = len(chapters) == len(set(chapters))
    print(f"✓ No duplicate chapters: {no_duplicates}")

    # Check 5: Expected chapters present
    expected = {"Chapter 1: Introduction to Science", "Chapter 2: The Scientific Method",
                "Chapter 3: Matter and Energy", "Chapter 10: Life Cycles", "General"}
    actual = set(chapters)
    all_present = expected == actual
    print(f"✓ All expected chapters present: {all_present}")

    if all_present and is_sorted and has_full_titles and general_last and no_duplicates:
        print("\n✅ ALL TESTS PASSED!")
        return True
    else:
        print("\n❌ SOME TESTS FAILED!")
        return False

if __name__ == "__main__":
    success = test_chapter_detection()
    exit(0 if success else 1)
