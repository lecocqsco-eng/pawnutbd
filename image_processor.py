"""
Image Processor - Handles OCR and AI analysis of food package images
"""

import pytesseract
from PIL import Image
import re
import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()

class ImageProcessor:
    def __init__(self):
        # Configure Gemini AI
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            self.model = None
            print("Warning: GEMINI_API_KEY not found. AI features will be limited.")
    
    def process_image(self, image_path):
        """Process image and extract nutrient data"""
        
        # Step 1: OCR extraction
        ocr_text = self.extract_text_ocr(image_path)
        
        # Step 2: Parse numeric data from OCR
        parsed_data = self.parse_nutrient_data(ocr_text)
        
        # Step 3: AI analysis for ingredients
        if self.model:
            ai_analysis = self.analyze_with_ai(ocr_text, image_path)
            parsed_data.update(ai_analysis)
        else:
            # Fallback: basic ingredient extraction
            parsed_data.update(self.basic_ingredient_extraction(ocr_text))
        
        return parsed_data
    
    def extract_text_ocr(self, image_path):
        """Extract text from image using Tesseract OCR"""
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang='fra+eng')
            return text
        except Exception as e:
            print(f"OCR Error: {e}")
            return ""
    
    def parse_nutrient_data(self, text):
        """Parse nutrient values from OCR text"""
        data = {}
        
        # Common patterns for nutrient declarations
        patterns = {
            'proteins': r'(?:prot[eé]ines?\s*(?:brutes?)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'lipids': r'(?:lipides?|mati[eè]res?\s*grasses?\s*(?:brutes?)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'fibers': r'(?:fibres?\s*(?:brutes?)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'ash': r'(?:cendres?\s*(?:brutes?)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'moisture': r'(?:humidit[eé]|eau\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'calcium': r'(?:calcium\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'phosphorus': r'(?:phosphore?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*%)',
            'sodium': r'(?:sodium\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:%|g))',
            'energy': r'(?:[eé]nergie?\s*(?:m[eé]tabolisable)?\s*[:=]?\s*(\d+(?:[.,]\d+)?)\s*(?:kcal|kJ))',
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).replace(',', '.')
                try:
                    data[key] = float(value)
                except ValueError:
                    pass
        
        # Extract ingredients list
        ingredients_match = re.search(r'(?:ingr[eé]dients?\s*[:])\s*(.+?)(?:\n\n|analyse|composition|$)', text, re.IGNORECASE | re.DOTALL)
        if ingredients_match:
            data['ingredients'] = ingredients_match.group(1).strip()
        
        return data
    
    def analyze_with_ai(self, ocr_text, image_path):
        """Use Gemini AI to analyze ingredients and quality"""
        try:
            # Prepare prompt for ingredient analysis
            prompt = f"""
            Analyze this dog food ingredient list and provide a JSON response with the following fields:
            
            Ingredients text: {ocr_text}
            
            Return JSON with:
            - protein_category: one of [hydrolysat_named, deshydrate_named, farine_named, frais_named, multi_source, vegetal_dominant, byproduct, unknown]
            - protein_quality_score: 0-5 based on protein source quality
            - protein_cde: digestibility coefficient (0.60-0.92)
            - transformation_score: 0-4 (0=ultra-processed, 4=minimally processed)
            - splitting_detected: boolean
            - splitting_source: string if splitting detected
            - carb_first_position: integer position of first carb source
            - has_BHA_BHT: boolean
            - has_artificial_colors: boolean
            - has_natural_antioxidants: boolean
            - has_added_sugars: boolean
            - has_carrageenan: boolean
            - has_artificial_flavors: boolean
            - toxic_detected: array of toxic substances if any
            - issues: array of quality issues
            - positives: array of positive aspects
            - notes: string with additional observations
            
            Only return the JSON, no other text.
            """
            
            response = self.model.generate_content(prompt)
            response_text = response.text
            
            # Extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                return json.loads(json_match.group(0))
            
        except Exception as e:
            print(f"AI Analysis Error: {e}")
        
        return {}
    
    def basic_ingredient_extraction(self, text):
        """Basic ingredient extraction without AI"""
        data = {}
        
        # Extract ingredients list
        ingredients_match = re.search(r'(?:ingr[eé]dients?\s*[:])\s*(.+?)(?:\n\n|analyse|composition|$)', text, re.IGNORECASE | re.DOTALL)
        if ingredients_match:
            ingredients = ingredients_match.group(1).strip()
            data['ingredients'] = ingredients
            
            # Basic analysis
            ingredients_list = [i.strip().lower() for i in ingredients.split(',')]
            
            # Check for protein sources
            protein_keywords = ['poulet', 'boeuf', 'agneau', 'saumon', 'canard', 'dinde', 'lapin', 'poisson']
            first_ingredient = ingredients_list[0] if ingredients_list else ''
            
            if any(pk in first_ingredient for pk in protein_keywords):
                data['protein_category'] = 'frais_named' if 'frais' in first_ingredient else 'deshydrate_named'
                data['protein_quality_score'] = 4
            else:
                data['protein_category'] = 'vegetal_dominant'
                data['protein_quality_score'] = 2
            
            # Check for splitting (rice, flour, starch)
            rice_variants = sum(1 for i in ingredients_list[:6] if 'riz' in i)
            if rice_variants >= 2:
                data['splitting_detected'] = True
                data['splitting_source'] = 'riz'
            else:
                data['splitting_detected'] = False
            
            # Check for additives
            data['has_BHA_BHT'] = any('bha' in i or 'bht' in i for i in ingredients_list)
            data['has_artificial_colors'] = any('e102' in i or 'e110' in i or 'e124' in i for i in ingredients_list)
            data['has_added_sugars'] = any('sucre' in i or 'saccharose' in i or 'glucose' in i for i in ingredients_list)
            data['has_natural_antioxidants'] = any('tocoph' in i or 'romarin' in i for i in ingredients_list)
            
            # Transformation score (basic)
            if data['has_BHA_BHT'] or data['has_artificial_colors']:
                data['transformation_score'] = 1
            else:
                data['transformation_score'] = 3
            
            # Carb position
            carb_keywords = ['riz', 'blé', 'maïs', 'orge', 'avoine', 'pois', 'soja']
            for i, ing in enumerate(ingredients_list):
                if any(ck in ing for ck in carb_keywords):
                    data['carb_first_position'] = i + 1
                    break
            else:
                data['carb_first_position'] = 0
        
        return data
