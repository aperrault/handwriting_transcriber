# PDF & Image Transcription with Gemini

This tool processes multi-page PDFs or directories of JPG images and transcribes them using Google's Gemini 3 Pro model. It is designed specifically for handwritten documents and uses serial context passing to improve transcription accuracy and continuity.

## Features

-   **Flexible Input**: Accepts either a single PDF file or a directory of JPG/JPEG images.
-   **Serial Context**: Passes the transcription of previous pages as context to the next page, helping the model understand the flow of the document.
-   **Handwriting Focus**: Uses a prompt optimized for handwritten text.
-   **Gemini 3 Pro**: Leverages the latest Gemini model for high-quality multimodal understanding.
-   **Separate Notes**: Generates notes about handwriting quality, layout, and unclear text in separate files.
-   **Output**: Generates individual text files for each page and a combined full transcription.

## Prerequisites

-   Python 3.8+
-   A Google AI Studio API Key (Get one [here](https://aistudio.google.com/))

## Installation

1.  **Clone the repository** (or navigate to the directory).

2.  **Create and activate a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install google-generativeai pypdf
    ```

## Usage

1.  **Set your API Key**:
    ```bash
    export GOOGLE_API_KEY='your_api_key_here'
    ```

2.  **Run the script**:
    
    For a PDF:
    ```bash
    python process_pdf.py "path/to/your/document.pdf"
    ```
    
    For a directory of images:
    ```bash
    python process_pdf.py "path/to/your/images_directory"
    ```
    
    Images will be processed in alphabetical order by filename.

## Output

The script creates a `transcriptions` folder in the same directory as your input. Inside, you'll find a folder named after your PDF or directory containing:

**For PDFs:**
-   `page_1.txt`, `page_2.txt`, ...: Transcription for each page.
-   `page_1_notes.txt`, ...: Notes for each page.
-   `full_transcription.txt`: All pages combined.
-   `page_1.pdf`, ...: Temporary split PDF files.

**For Image Directories:**
-   `<filename>.txt`: Transcription for each image (e.g., `image(1).txt`).
-   `<filename>_notes.txt`: Notes for each image (e.g., `image(1)_notes.txt`).
-   `full_transcription.txt`: All transcriptions combined.

## Configuration

You can modify `process_pdf.py` to change:
-   `MODEL_NAME`: The Gemini model to use (default: `gemini-3-pro-preview`).
-   `DEFAULT_PROMPT`: The prompt sent to the model.
