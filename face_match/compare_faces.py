from deepface import DeepFace
import os

def compare_faces(image1_path, image2_path, model='Facenet512'):
    try:
        # Verify files exist
        if not os.path.exists(image1_path):
            return {"match": False, "error": f"Image 1 not found: {image1_path}"}
        if not os.path.exists(image2_path):
            return {"match": False, "error": f"Image 2 not found: {image2_path}"}
        
        print(f"Comparing {image1_path} with {image2_path}...")
        
        result = DeepFace.verify(
            img1_path=image1_path,
            img2_path=image2_path,
            model_name=model,
            distance_metric='cosine',
            enforce_detection=False
        )
        
        print(f"Comparison result: {result}")
        
        distance = result['distance']
        threshold = result['threshold']
        confidence = max(0, (1 - distance / threshold) * 100)
        return {
            "match": result['verified'],
            "distance": float(distance),
            "confidence": float(confidence),
            "tolerance": float(threshold),
            "model": model
        }
    except Exception as e:
        print(f"Error in compare_faces: {str(e)}")
        return {"match": False, "error": str(e)}
