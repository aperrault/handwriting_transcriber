import os
import sys
import time
import json
from pathlib import Path
import google.generativeai as genai
from pypdf import PdfReader, PdfWriter

# Configuration
MODEL_NAME = "gemini-3-pro-preview" 
DEFAULT_PROMPT = """Transcribe this handwritten page. 
Also provide any useful notes. 
Return a JSON object with two keys: 
1. 'transcription': The full text transcription.
2. 'notes': A string containing your notes.
Use the context from previous pages to help with continuity and unclear words."""
OUTPUT_DIR = "transcriptions"

def setup_api():
    """Configures the Gemini API."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY environment variable not set.")
        print("Please export your Google AI Studio API key: export GOOGLE_API_KEY='your_key'")
        sys.exit(1)
    genai.configure(api_key=api_key)

def process_single_item(item_path, display_name, output_dir, model, context):
    """Processes a single item (PDF page or image file) with Gemini."""
    
    try:
        # Upload file to Gemini
        print(f"Uploading {display_name}...")
        sample_file = genai.upload_file(path=item_path, display_name=display_name)
        
        # Wait for file to be active
        while sample_file.state.name == "PROCESSING":
            print(".", end="", flush=True)
            time.sleep(2)
            sample_file = genai.get_file(sample_file.name)
        
        if sample_file.state.name == "FAILED":
            print(f"\nError: File processing failed for {display_name}")
            return None, None

        # Generate content with context
        print(f"Generating content...")
        
        prompt_parts = [sample_file, DEFAULT_PROMPT]
        if context:
            prompt_parts.append(f"\n\n--- Context from previous pages ---\n{context}")

        max_retries = 3
        retry_delay = 10
        
        for attempt in range(max_retries):
            try:
                response = model.generate_content(
                    prompt_parts,
                    generation_config={"response_mime_type": "application/json"}
                )
                break # Success
            except Exception as e:
                if "429" in str(e) or "Quota exceeded" in str(e):
                    if attempt < max_retries - 1:
                        print(f"\nRate limit hit. Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{max_retries})")
                        time.sleep(retry_delay)
                        retry_delay *= 2 # Exponential backoff
                    else:
                        print(f"\nError: Rate limit exceeded after {max_retries} attempts.")
                        return None, None
                else:
                    raise e # Re-raise other errors
        
        try:
            data = json.loads(response.text)
            transcription = data.get("transcription", "")
            notes = data.get("notes", "")
            print("Success!")
            return transcription, notes
        except json.JSONDecodeError:
            print("Error: Failed to parse JSON response. Saving raw text.")
            return response.text, "Failed to parse notes."

    except Exception as e:
        print(f"Error processing {display_name}: {e}")
        return None, None

def process_input(input_path):
    """Processes a PDF or directory of images."""
    input_path = Path(input_path)
    if not input_path.exists():
        print(f"Error: Path not found: {input_path}")
        sys.exit(1)

    print(f"Processing: {input_path.name}")
    
    # Create output directory
    if input_path.is_file():
        output_dir = input_path.parent / OUTPUT_DIR / input_path.stem
    else:
        output_dir = input_path.parent / OUTPUT_DIR / input_path.name
        
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}")

    full_transcription = []
    accumulated_context = ""
    model = genai.GenerativeModel(MODEL_NAME)

    items_to_process = []

    if input_path.is_dir():
        # Find all jpg/jpeg files
        images = sorted([f for f in input_path.iterdir() if f.suffix.lower() in ['.jpg', '.jpeg']])
        print(f"Found {len(images)} images.")
        for img in images:
            items_to_process.append({
                "path": img,
                "display_name": img.name,
                "output_name": img.stem
            })
    elif input_path.suffix.lower() == '.pdf':
        reader = PdfReader(input_path)
        total_pages = len(reader.pages)
        print(f"Total pages: {total_pages}")
        
        for i, page in enumerate(reader.pages):
            page_num = i + 1
            temp_pdf_path = output_dir / f"page_{page_num}.pdf"
            writer = PdfWriter()
            writer.add_page(page)
            with open(temp_pdf_path, "wb") as f:
                writer.write(f)
            
            items_to_process.append({
                "path": temp_pdf_path,
                "display_name": f"Page {page_num}",
                "output_name": f"page_{page_num}"
            })
    else:
        print("Error: Input must be a PDF file or a directory of images.")
        sys.exit(1)

    # Process items
    total_items = len(items_to_process)
    for i, item in enumerate(items_to_process):
        print(f"\n--- Processing Item {i+1}/{total_items}: {item['display_name']} ---")
        
        transcription, notes = process_single_item(
            item["path"], 
            item["display_name"], 
            output_dir, 
            model, 
            accumulated_context
        )

        if transcription:
            # Save individual page transcription
            output_file = output_dir / f"{item['output_name']}.txt"
            with open(output_file, "w") as f:
                f.write(transcription)
            
            # Save notes
            notes_file = output_dir / f"{item['output_name']}_notes.txt"
            with open(notes_file, "w") as f:
                f.write(notes)

            # Update context and full transcription
            page_text_block = f"--- {item['display_name']} ---\n{transcription}\n"
            full_transcription.append(page_text_block)
            accumulated_context += f"\n{page_text_block}"

    # Save full transcription
    full_output_file = output_dir / "full_transcription.txt"
    with open(full_output_file, "w") as f:
        f.write("\n".join(full_transcription))
    
    print(f"\nDone! Full transcription saved to: {full_output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process_pdf.py <path_to_pdf_or_directory>")
        sys.exit(1)
    
    setup_api()
    process_input(sys.argv[1])
