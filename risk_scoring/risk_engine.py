class RiskScoringEngine:
    def __init__(self):
        self.weights = {"otp_verified": 20, "pan_valid": 20, "name_match": 20, "face_match": 25, "kba_correct": 15}
        self.score = 0
        self.breakdown = {}
    
    def calculate_face_score(self, distance):
        """Calculate face match score based on distance (lower is better)"""
        if distance <= 0.3:  # Excellent match
            return 25
        elif distance <= 0.4:  # Very good match
            return 23
        elif distance <= 0.5:  # Good match
            return 20
        elif distance <= 0.6:  # Fair match
            return 15
        elif distance <= 0.7:  # Poor match
            return 10
        else:  # Very poor match
            return 5
    
    def calculate_score(self, verification_results, face_distance=None):
        self.score = 0
        self.breakdown = {}
        
        # Calculate scores for boolean checks
        for check in ["otp_verified", "pan_valid", "name_match", "kba_correct"]:
            weight = self.weights[check]
            if verification_results.get(check, False):
                self.score += weight
                self.breakdown[check] = weight
            else:
                self.breakdown[check] = 0
        
        # Calculate face match score based on distance
        if face_distance is not None:
            face_score = self.calculate_face_score(face_distance)
            self.score += face_score
            self.breakdown["face_match"] = face_score
        elif verification_results.get("face_match", False):
            self.score += self.weights["face_match"]
            self.breakdown["face_match"] = self.weights["face_match"]
        else:
            self.breakdown["face_match"] = 0
        
        return {
            "total_score": self.score,
            "breakdown": self.breakdown,
            "max_score": sum(self.weights.values()),
            "percentage": (self.score / sum(self.weights.values())) * 100
        }
    
    def get_risk_level(self):
        if self.score >= 85:
            return "LOW"
        elif self.score >= 65:
            return "MEDIUM"
        else:
            return "HIGH"
