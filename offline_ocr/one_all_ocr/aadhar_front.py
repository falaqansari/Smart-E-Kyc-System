import ollama

def extract_aadhar_front(image_path):
    prompt = """You are an expert OCR system. Extract ALL visible text and numbers from this image with maximum accuracy.

Rules:
- Capture every single word, number, and character
- Preserve exact spacing in numbers (e.g., "1234 5678 9012")
- Include all text in any language
- Be extremely careful with digits - extract them exactly as shown
- Include punctuation and special characters

Return everything as comma-separated values."""
    
    response = ollama.chat(
        model='llama3.2-vision:11b',
        messages=[{
            'role': 'user',
            'content': prompt,
            'images': [image_path]
        }]
    )
    
    return response['message']['content']
