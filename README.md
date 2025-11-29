# PDF Transcription with Gemini

This tool splits multi-page PDFs and transcribes them page-by-page using Google's Gemini 3 Pro model. It is designed specifically for handwritten documents and uses serial context passing to improve transcription accuracy and continuity.

## Features

-   **Serial Context**: Passes the transcription of previous pages as context to the next page, helping the model understand the flow of the document.
-   **Handwriting Focus**: Uses a prompt optimized for handwritten text.
-   **Gemini 3 Pro**: Leverages the latest Gemini model for high-quality multimodal understanding.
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
    ```bash
    python process_pdf.py "path/to/your/document.pdf"
    ```

## Output

The script creates a `transcriptions` folder in the same directory as your input PDF. Inside, you'll find a folder named after your PDF containing:

-   `page_1.txt`, `page_2.txt`, ...: Transcription for each page.
-   `full_transcription.txt`: All pages combined.
-   `page_1.pdf`, ...: Temporary split PDF files.

## Configuration

You can modify `process_pdf.py` to change:
-   `MODEL_NAME`: The Gemini model to use (default: `gemini-3-pro-preview`).
-   `DEFAULT_PROMPT`: The prompt sent to the model.
