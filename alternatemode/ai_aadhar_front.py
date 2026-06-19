from google import genai
from PIL import Image

def extract_aadhar_front(image_path, api_key):
    client = genai.Client(api_key=api_key)
    
    prompt = """Analyze this Aadhaar card front image and extract:
    - name: person's full name
    - dob: date of birth in DD/MM/YYYY format
    - gender: Male/Female
    - number_12_digit: 12-digit Aadhaar number (remove all spaces and dashes)
    - government_text: "Government of India" text if visible
    
    Return ONLY a valid JSON object with these exact keys. No markdown, no explanations."""
    
    img = Image.open(image_path)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, img]
    )
    return response.text
