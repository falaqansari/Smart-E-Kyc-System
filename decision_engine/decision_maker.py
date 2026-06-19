class DecisionEngine:
    def __init__(self):
        self.decision = None
        self.reason = []
        
    def make_decision(self, risk_score, face_match_score, gate_passed):
        if not gate_passed:
            self.decision = "REJECTED"
            self.reason.append("Identity Gate Failed")
            return self._format_decision()
        
        if face_match_score > 0.6:
            self.decision = "REJECTED"
            self.reason.append("Face match score too low")
            return self._format_decision()
        
        if face_match_score > 0.5 and face_match_score <= 0.6:
            self.decision = "MANUAL_REVIEW"
            self.reason.append("Face match score requires manual verification")
            return self._format_decision()
        
        if face_match_score <= 0.5:
            if risk_score >= 75:
                self.decision = "APPROVED"
                self.reason.append("Face match passed with acceptable risk score")
            else:
                self.decision = "MANUAL_REVIEW"
                self.reason.append("Face match passed but low risk score")
            return self._format_decision()
        
        self.decision = "MANUAL_REVIEW"
        self.reason.append("Edge case - requires manual review")
        return self._format_decision()
    
    def _format_decision(self):
        return {"decision": self.decision, "reasons": self.reason, "explainable": True}
