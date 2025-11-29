import os
import sys
import time
from pathlib import Path
import google.generativeai as genai
from pypdf import PdfReader, PdfWriter

# Configuration
# Configuration
MODEL_NAME = "gemini-3-pro-preview" 
DEFAULT_PROMPT = "Transcribe this handwritten page. Output only the transcription. Use the context from previous pages to help with continuity and unclear words."
OUTPUT_DIR = "transcriptions"

def setup_api():
    """Configures the Gemini API."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY environment variable not set.")
        print("Please export your Google AI Studio API key: export GOOGLE_API_KEY='your_key'")
        sys.exit(1)
    genai.configure(api_key=api_key)

def process_pdf(pdf_path):
    """Splits PDF and processes each page with Gemini, passing context serially."""
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)

    print(f"Processing: {pdf_path.name}")
    
    # Create output directory
    output_dir = pdf_path.parent / OUTPUT_DIR / pdf_path.stem
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}")

    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    print(f"Total pages: {total_pages}")

    full_transcription = []
    accumulated_context = ""

    model = genai.GenerativeModel(MODEL_NAME)

    for i, page in enumerate(reader.pages):
        page_num = i + 1
        print(f"\n--- Processing Page {page_num}/{total_pages} ---")

        # Save single page as PDF
        temp_pdf_path = output_dir / f"page_{page_num}.pdf"
        writer = PdfWriter()
        writer.add_page(page)
        with open(temp_pdf_path, "wb") as f:
            writer.write(f)
        
        try:
            # Upload file to Gemini
            print(f"Uploading page {page_num}...")
            sample_file = genai.upload_file(path=temp_pdf_path, display_name=f"Page {page_num}")
            
            # Wait for file to be active
            while sample_file.state.name == "PROCESSING":
                print(".", end="", flush=True)
                time.sleep(2)
                sample_file = genai.get_file(sample_file.name)
            
            if sample_file.state.name == "FAILED":
                print(f"\nError: File processing failed for page {page_num}")
                continue

            # Generate content with context
            print(f"Generating content...")
            
            prompt_parts = [sample_file, DEFAULT_PROMPT]
            if accumulated_context:
                prompt_parts.append(f"\n\n--- Context from previous pages ---\n{accumulated_context}")

            response = model.generate_content(prompt_parts)
            
            text = response.text
            print("Success!")
            
            # Save individual page transcription
            output_file = output_dir / f"page_{page_num}.txt"
            with open(output_file, "w") as f:
                f.write(text)
            
            # Update context and full transcription
            page_text_block = f"--- Page {page_num} ---\n{text}\n"
            full_transcription.append(page_text_block)
            accumulated_context += f"\n{page_text_block}"

            # Cleanup remote file
            # sample_file.delete() 

        except Exception as e:
            print(f"Error processing page {page_num}: {e}")

    # Save full transcription
    full_output_file = output_dir / "full_transcription.txt"
    with open(full_output_file, "w") as f:
        f.write("\n".join(full_transcription))
    
    print(f"\nDone! Full transcription saved to: {full_output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process_pdf.py <path_to_pdf>")
        sys.exit(1)
    
    setup_api()
    process_pdf(sys.argv[1])
