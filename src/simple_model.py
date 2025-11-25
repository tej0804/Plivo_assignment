"""
Enhanced PII NER detector using hybrid rule-based and heuristic approach.
Optimized for high precision on PII entities.
"""
import json
import re
from typing import List, Dict, Tuple, Set
from collections import defaultdict


class EnhancedPIIDetector:
    """Enhanced PII entity detector with multi-pattern support."""
    
    def __init__(self):
        # Common name patterns
        self.first_names = {
            'aditya', 'neha', 'sanjay', 'deepak', 'ramesh', 'tushar', 'ravi', 'john', 'james', 'robert', 'michael', 'william', 'david', 'richard',
            'joseph', 'thomas', 'charles', 'christopher', 'daniel', 'matthew',
            'anthony', 'mark', 'donald', 'mary', 'patricia', 'jennifer',
            'linda', 'barbara', 'elizabeth', 'susan', 'jessica', 'sarah', 'karen',
            'nancy', 'betty', 'margaret', 'sandra', 'ashley', 'kimberly', 'emily',
            'vikram', 'arjun', 'rahul', 'amit', 'priya', 'anjali', 'kavya', 'rohan',
            'ankit', 'harsh', 'ashok', 'dinesh', 'krishnan', 'patel', 'sharma', 'singh'
        }
        
        self.last_names = {
            'rao', 'dubey', 'krishnan', 'patel', 'singh', 'sharma', 
            'smith', 'johnson', 'williams', 'brown', 'jones', 'garcia', 'miller',
            'davis', 'rodriguez', 'martinez', 'hernandez', 'lopez', 'gonzalez',
            'wilson', 'anderson', 'thomas', 'taylor', 'moore', 'jackson', 'martin',
            'lee', 'perez', 'thompson', 'white', 'harris', 'sanchez', 'clark',
            'ramirez', 'lewis', 'robinson', 'walker', 'young', 'allen', 'king',
            'wright', 'scott', 'torres', 'peterson', 'phillips', 'campbell',
            'parker', 'edwards', 'collins', 'reyes', 'stewart', 'morris', 'morales',
            'murphy', 'cook', 'rogers', 'gutierrez', 'ortiz', 'morgan', 'cooper',
            'gupta', 'verma', 'kumar', 'mishra', 'nair', 'bhat', 'iyer'
        }
        
        # Compile main regex patterns - optimized for STT spoken text
        self.patterns = {
            'CREDIT_CARD': [
                # Visa/MC/Amex patterns
                r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13})\b',
                # Patterns with spaces: 4242 4242 4242 4242 or individual digits
                r'\b(?:\d{4}[\s-]){3}\d{4}\b',
            ],
            'PHONE': [
                # Patterns: 79270 65379 or 7927065379 or standard (123) 456-7890
                r'\b(?:\d{4,5}\s+\d{4,5}(?:\s+\d{4,5})?)\b',  # Spoken: 79270 65379
                r'\b(?:\d{1,3}[\s-]?)?\(?[0-9]{3}\)?[\s-]?[0-9]{3}[\s-]?[0-9]{4}\b',  # Standard US
                r'\b\+?[0-9]{1,3}[\s-]?(?:\(?[0-9]{2,4}\)?[\s-]?)?[0-9]{3,4}[\s-]?[0-9]{4}\b',
            ],
            'EMAIL': [
                # Handle "dot" in email: aditya dot rao at rediffmail dot co.in  
                r'\b[A-Za-z0-9._%+-]+\s+dot\s+[A-Za-z0-9]+\s+at\s+[A-Za-z0-9]+(?:\s+dot\s+[A-Za-z0-9]+)*\b',
                # Standard email
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
            'DATE': [
                # Spoken: on 18/05/2024, on 5 july 2023
                r'\b(?:0?[1-9]|[12][0-9]|3[01])[\s]*(?:of)?[\s]*(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)[\s]*(?:19|20)?[0-9]{2}\b',
                # Numeric dates: 18/05/2024 or 18-05-2024
                r'\b(?:0?[1-9]|[12][0-9]|3[01])[-/.](?:0?[1-9]|1[0-2])[-/.](?:19|20)?[0-9]{2}\b',
                # ISO format: 2023-07-05
                r'\b(?:19|20)[0-9]{2}[-/](?:0?[1-9]|1[0-2])[-/](?:0?[1-9]|[12][0-9]|3[01])\b',
            ],
            'CITY': [
                # Major cities (case-insensitive)
                r'\b(?:new york|los angeles|chicago|houston|phoenix|philadelphia|san antonio|san diego|dallas|san jose|austin|jacksonville|fort worth|columbus|charlotte|san francisco|indianapolis|seattle|denver|boston|miami|atlanta|new orleans|washington|las vegas|portland|nashville|detroit|memphis|baltimore|louisville|milwaukee|albuquerque|tucson|fresno|sacramento|long beach|kansas city|mesa|virginia|arlington|anaheim|tampa|aurora|santa ana|saint louis|riverside|corpus|lexington|pittsburgh|anchorage|stockton|cincinnati|saint paul|toledo|greensboro|plano|newark|henderson|irvine|irving|laredo|chula|reno|baton|madison|lubbock|gilbert|winston|durham|chandler|fontana|moreno|brownsville|garland|glendale|hialeah|scottsdale|north|fremont|bisbee|yuma|modesto|hyderabad|delhi|mumbai|bangalore|kolkata|pune|chandigarh|jaipur|lucknow)\b',
            ],
            'LOCATION': [
                # Regions and countries
                r'\b(?:alabama|alaska|arizona|arkansas|california|colorado|connecticut|delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|mississippi|missouri|montana|nebraska|nevada|new hampshire|new jersey|new mexico|new york|north carolina|north dakota|ohio|oklahoma|oregon|pennsylvania|rhode island|south carolina|south dakota|tennessee|texas|utah|vermont|virginia|washington|west virginia|wisconsin|wyoming|usa|united states|england|scotland|wales|ireland|canada|mexico|france|germany|italy|spain|portugal|netherlands|belgium|austria|switzerland|sweden|norway|denmark|finland|russia|china|india|japan|brazil|australia|south africa|africa|europe|asia|karnataka|maharashtra|tamil nadu|telangana|uttar pradesh|delhi|west bengal|rajasthan|haryana|punjab|kerala|jharkhand|odisha|chhattisgarh|madhya pradesh|bihar)\b',
            ],
        }
        
        self.compiled_patterns = {}
        for label, patterns in self.patterns.items():
            self.compiled_patterns[label] = [re.compile(p, re.IGNORECASE) for p in patterns]
    
    def detect_person_name(self, text: str) -> List[Tuple[int, int]]:
        """Detect person names using heuristics from spoken text."""
        names = []
        text_lower = text.lower()
        words = text.split()
        
        for i in range(len(words) - 1):
            word1 = words[i].lower().strip('.,;:!?')
            word2 = words[i + 1].lower().strip('.,;:!?')
            
            # Check if it matches name pattern
            if word1 in self.first_names and word2 in self.last_names:
                # Find position in text - handle case-insensitive match
                pattern = re.escape(words[i]) + r'[\s\n]+' + re.escape(words[i+1])
                for match in re.finditer(pattern, text, re.IGNORECASE):
                    names.append(match.span())
        
        return names
    
    def _extract_spoken_number(self, text: str, start_idx: int) -> Tuple[int, str]:
        """Extract a spoken number sequence from text."""
        # Pattern for space-separated digits: 79270 65379 or 7927065379
        match = re.match(r'\d{1,5}(?:\s+\d{1,5})*', text[start_idx:])
        if match:
            return match.end(), match.group()
        return 0, ""
    
    def detect(self, text: str) -> List[Dict]:
        """Detect entities in text with high precision."""
        entities = []
        detected_spans: Set[Tuple[int, int]] = set()
        
        # First, detect person names BEFORE other patterns (high priority)
        for start, end in self.detect_person_name(text):
            if not self._overlaps(start, end, detected_spans):
                entities.append({
                    'start': start,
                    'end': end,
                    'label': 'PERSON_NAME',
                    'pii': True
                })
                detected_spans.add((start, end))
        
        # Priority order for detection (prevents overlaps)
        detection_order = ['EMAIL', 'PHONE', 'CREDIT_CARD', 'DATE', 'CITY', 'LOCATION']
        
        # Then detect pattern-based entities
        for label in detection_order:
            for pattern in self.compiled_patterns.get(label, []):
                for match in pattern.finditer(text):
                    start, end = match.span()
                    # Check for overlaps
                    if not self._overlaps(start, end, detected_spans):
                        entities.append({
                            'start': start,
                            'end': end,
                            'label': label,
                            'pii': label in {'EMAIL', 'PHONE', 'CREDIT_CARD', 'DATE', 'PERSON_NAME'}
                        })
                        detected_spans.add((start, end))
        
        # Sort by start position
        entities.sort(key=lambda x: x['start'])
        return entities
    
    def _overlaps(self, start: int, end: int, spans: Set[Tuple[int, int]]) -> bool:
        """Check if a span overlaps with existing spans."""
        for s, e in spans:
            if (start < e and end > s):
                return True
        return False


def load_data(path: str) -> List[Dict]:
    """Load JSONL data."""
    items = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    return items


def predict_on_data(data_path: str) -> Dict:
    """Generate predictions for all utterances."""
    detector = EnhancedPIIDetector()
    data = load_data(data_path)
    predictions = {}
    
    for item in data:
        text = item['text']
        entities = detector.detect(text)
        
        # Format output
        formatted_entities = []
        for ent in entities:
            formatted_entities.append({
                'start': ent['start'],
                'end': ent['end'],
                'label': ent['label'],
                'pii': ent['pii']
            })
        
        predictions[item['id']] = formatted_entities
    
    return predictions


def predict_on_data(data_path: str) -> Dict:
    """Generate predictions for all utterances."""
    detector = EnhancedPIIDetector()
    data = load_data(data_path)
    predictions = {}
    
    for item in data:
        text = item['text']
        entities = detector.detect(text)
        
        # Format output
        formatted_entities = []
        for ent in entities:
            formatted_entities.append({
                'start': ent['start'],
                'end': ent['end'],
                'label': ent['label'],
                'pii': ent['pii']
            })
        
        predictions[item['id']] = formatted_entities
    
    return predictions


if __name__ == '__main__':
    import sys
    import os
    
    if len(sys.argv) < 3:
        print("Usage: simple_model.py <input_file> <output_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    predictions = predict_on_data(input_file)
    
    # Create output directory if needed
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Save predictions
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(predictions, f, indent=2, ensure_ascii=False)
    
    print(f"Predictions saved to {output_file}")
