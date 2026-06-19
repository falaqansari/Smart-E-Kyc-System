from google import genai
from PIL import Image

def extract_pan_front(image_path, api_key):
    client = genai.Client(api_key=api_key)
    
    prompt = """Analyze this PAN card image and extract:
    - name: person's full name
    - father_or_husband_name: father's or husband's full name
    - dob: date of birth in DD/MM/YYYY format
    - pan_number_10_digit: 10-character PAN number (format: AAAAA9999A)
    - government_text: "Government of India" or "GOVT. OF INDIA" text if visible
    
    Return ONLY a valid JSON object with these exact keys. No markdown, no explanations."""
    
    img = Image.open(image_path)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, img]
    )
    return response.text
