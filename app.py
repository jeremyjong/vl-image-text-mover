#!/usr/bin/env python3
"""
Move images containing Japanese or English text to a separate folder.
Uses Ollama's vision model for text detection.

Requirements:
    pip install ollama

Usage:
    1. Edit the CONFIG section below
    2. Run: python move_text_images.py
"""

import json
import shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import ollama

# ============================================================
# CONFIG - Edit these settings
# ============================================================

SOURCE_FOLDER = "D:\\(Gallery)"
DESTINATION_FOLDER = "D:\\(Gallery)\\TextImages"

MODEL = "qwen3-vl:8b"
COPY_MODE = False
RECURSIVE = False

# Speed settings
NUM_WORKERS = 4  # Number of parallel requests (adjust based on your GPU/CPU)

# Progress tracking
PROGRESS_FILE = "text_images_progress.json"  # Stores processed files for resume

# ============================================================

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}


def load_progress(source_dir: Path) -> set:
    """Load set of already processed file paths."""
    progress_path = source_dir / PROGRESS_FILE
    if progress_path.exists():
        try:
            with open(progress_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('processed', []))
        except (json.JSONDecodeError, IOError):
            return set()
    return set()


def save_progress(source_dir: Path, processed: set):
    """Save processed file paths to progress file."""
    progress_path = source_dir / PROGRESS_FILE
    try:
        with open(progress_path, 'w', encoding='utf-8') as f:
            json.dump({'processed': list(processed)}, f, indent=2)
    except IOError as e:
        print(f"Warning: Could not save progress: {e}")


def check_for_text(image_path: str) -> dict:
    """Use Ollama vision model to check if image contains Japanese or English text."""
    
    # Shorter, more direct prompt = faster response
    prompt = """/no_think
Does this image contain text?
Reply ONLY in this format:
HAS_TEXT: yes/no"""

    try:
        response = ollama.chat(
            model=MODEL,
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [image_path]
            }],
            options={
                'num_predict': 50,  # Limit response length
            }
        )
        
        result_text = response['message']['content'].lower()
        
        has_text = 'yes' in result_text and 'has_text' in result_text
           
        
        is_target = has_text
        
        return {
            'path': image_path,
            'has_text': has_text,
            'is_target': is_target
        }
        
    except Exception as e:
        print(f"  Error on {Path(image_path).name}: {e}")
        return {'path': image_path, 'has_text': False, 'language': 'error', 'is_target': False}


def get_image_files(source_dir: Path) -> list:
    """Get all image files from source directory."""
    image_files = []
    
    for ext in IMAGE_EXTENSIONS:
        if RECURSIVE:
            image_files.extend(source_dir.rglob(f'*{ext}'))
            image_files.extend(source_dir.rglob(f'*{ext.upper()}'))
        else:
            image_files.extend(source_dir.glob(f'*{ext}'))
            image_files.extend(source_dir.glob(f'*{ext.upper()}'))
    
    return sorted(image_files)


def move_image(source: Path, dest_dir: Path) -> bool:
    """Move or copy image to destination directory."""
    dest_path = dest_dir / source.name
    
    if dest_path.exists():
        stem = source.stem
        suffix = source.suffix
        counter = 1
        while dest_path.exists():
            dest_path = dest_dir / f"{stem}_{counter}{suffix}"
            counter += 1
    
    try:
        if COPY_MODE:
            shutil.copy2(source, dest_path)
        else:
            shutil.move(source, dest_path)
        return True
    except Exception as e:
        print(f"  Error moving file: {e}")
        return False


def main():
    source_dir = Path(SOURCE_FOLDER)
    dest_dir = Path(DESTINATION_FOLDER)
    
    if not source_dir.exists():
        print(f"Error: Source folder does not exist: {source_dir}")
        return
    
    dest_dir.mkdir(parents=True, exist_ok=True)
    
    # Load previously processed files
    processed_files = load_progress(source_dir)
    if processed_files:
        print(f"Resuming: {len(processed_files)} files already processed")
    
    all_image_files = get_image_files(source_dir)
    
    # Filter out already processed files
    image_files = [f for f in all_image_files if str(f) not in processed_files]
    
    if not image_files:
        if all_image_files:
            print(f"All {len(all_image_files)} images already processed!")
            print(f"Delete '{source_dir / PROGRESS_FILE}' to reprocess.")
        else:
            print(f"No images found in {source_dir}")
        return
    
    total = len(image_files)
    total_all = len(all_image_files)
    print(f"Found {total} images to process ({total_all - total} skipped)")
    print(f"Model: {MODEL}")
    print(f"Workers: {NUM_WORKERS}")
    print("-" * 50)
    
    moved_count = 0
    processed = 0
    
    # Process images in parallel
    with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
        futures = {executor.submit(check_for_text, str(p)): p for p in image_files}
        
        try:
            for future in as_completed(futures):
                processed += 1
                result = future.result()
                image_path = Path(result['path'])
                
                # Mark as processed
                processed_files.add(str(image_path))
                
                if result['is_target']:
                    print(f"[{processed}/{total}] ✓ {image_path.name} (text detected)")
                    if move_image(image_path, dest_dir):
                        moved_count += 1
                else:
                    print(f"[{processed}/{total}] - {image_path.name}")
                
                # Save progress periodically (every 10 files)
                if processed % 10 == 0:
                    save_progress(source_dir, processed_files)
                    
        except KeyboardInterrupt:
            print("\n\nInterrupted! Saving progress...")
            save_progress(source_dir, processed_files)
            print(f"Progress saved. Run again to resume.")
            return
    
    # Final save
    save_progress(source_dir, processed_files)
    
    print("-" * 50)
    print(f"Done! {'Copied' if COPY_MODE else 'Moved'} {moved_count} images")
    print(f"Progress saved to: {source_dir / PROGRESS_FILE}")


if __name__ == '__main__':
    main()