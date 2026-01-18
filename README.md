# VL Image Text Mover

A Python tool that automatically detects and moves/copies images containing text to a separate folder using Ollama's vision language models.

## Features

- Detects text in images using local AI (Ollama vision models)
- Parallel processing for faster batch operations
- Resume support - interrupts save progress and can continue later
- Copy or move mode
- Recursive directory scanning (optional)
- Handles duplicate filenames automatically

## Requirements

- Python 3.7+
- [Ollama](https://ollama.ai/) installed and running
- A vision-capable model (default: `qwen3-vl:8b`)

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/vl-image-text-mover.git
   cd vl-image-text-mover
   ```

2. Install the required Python package:
   ```bash
   pip install ollama
   ```

3. Pull a vision model in Ollama:
   ```bash
   ollama pull qwen3-vl:8b
   ```

## Configuration

Edit the `CONFIG` section in `app.py`:

```python
SOURCE_FOLDER = "D:\\(Gallery)"           # Folder to scan for images
DESTINATION_FOLDER = "D:\\(Gallery)\\TextImages"  # Where to move text images

MODEL = "qwen3-vl:8b"    # Ollama vision model to use
COPY_MODE = False        # False = move files, True = copy files
RECURSIVE = False        # True = scan subdirectories

NUM_WORKERS = 4          # Parallel requests (adjust for your hardware)
```

## Usage

```bash
python app.py
```

The script will:
1. Scan the source folder for images (.jpg, .jpeg, .png, .gif, .webp, .bmp)
2. Use the vision model to detect if each image contains text
3. Move (or copy) images with text to the destination folder
4. Save progress to `text_images_progress.json` for resume capability

### Resuming Interrupted Runs

If interrupted (Ctrl+C), progress is automatically saved. Simply run the script again to continue where you left off.

To reprocess all images, delete the `text_images_progress.json` file in the source folder.

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- WebP (.webp)
- BMP (.bmp)

## License

MIT
