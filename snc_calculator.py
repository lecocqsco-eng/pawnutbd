"""
SNC Calculator - Implements the Pawnut Score de Nutrition Canine algorithm
Based on PDF methodology v2.0 - April 2026
"""

class SNCCalculator:
    def __init__(self):
        self.cde_values = {
            'hydrolysat_named': 0.92,
            'deshydrate_named': 0.84,
            'farine_named': 0.84,
            'frais_named': 0.82,
            'multi_source': 0.76,
            'vegetal_dominant': 0.65,
            'byproduct': 0.60,
            'unknown': 0.60
        }
    
    def calculate_full_score(self, data):
        """Calculate the complete SNC score based on all components"""
        
        # Extract data
        proteins = data.get('proteins')
        lipids = data.get('lipids')
        fibers = data.get('fibers', 3)
        ash = data.get('ash', 7)
        moisture = data.get('moisture', 10)
        calcium = data.get('calcium')
        phosphorus = data.get('phosphorus')
        sodium = data.get('sodium')
        energy_declared = data.get('energy')
        
        # Fatty acids
        la = data.get('la')  # Omega-6
        ala = data.get('ala')  # Omega-3
        epa_dha = data.get('epa_dha')
        
        # Trace elements (mg/kg)
        zinc = data.get('zinc')
        iron = data.get('iron')
        copper = data.get('copper')
        selenium = data.get('selenium')
        iodine = data.get('iodine')
        
        # Vitamins
        vit_d3 = data.get('vit_d3')  # UI/kg
        vit_a = data.get('vit_a')  # UI/kg
        vit_e = data.get('vit_e')  # mg/kg
        
        # AI analysis results
        protein_category = data.get('protein_category', 'unknown')
        protein_quality_score = data.get('protein_quality_score', 0)
        splitting_detected = data.get('splitting_detected', False)
        transformation_score = data.get('transformation_score', 0)
        carb_first_position = data.get('carb_first_position', 0)
        has_bha_bht = data.get('has_bha_bht', False)
        has_artificial_colors = data.get('has_artificial_colors', False)
        has_natural_antioxidants = data.get('has_natural_antioxidants', False)
        has_added_sugars = data.get('has_added_sugars', False)
        toxic_detected = data.get('toxic_detected', [])
        
        # Step 1: Calculate Metabolizable Energy (EM)
        em = self.calculate_em(proteins, lipids, fibers, ash, moisture, energy_declared)
        
        # Step 2: Check for disqualifications
        disqualification = self.check_disqualification(calcium, phosphorus, vit_d3, toxic_detected, em)
        if disqualification:
            return {
                'snc_score': 0,
                'rating': 'DISQUALIFIÉ',
                'disqualification_reason': disqualification,
                'components': {},
                'details': {}
            }
        
        # Step 3: Calculate 10 components
        components = {}
        
        # 6.1 Proteins (18 pts)
        components['proteins'] = self.score_proteins(proteins, em, protein_category, protein_quality_score)
        
        # 6.2 Lipids (8 pts)
        components['lipids'] = self.score_lipids(lipids, em)
        
        # 6.3 Essential fatty acids (10 pts)
        components['fatty_acids'] = self.score_fatty_acids(la, ala, epa_dha, em)
        
        # 6.4 Carbohydrates and fibers (5 pts)
        components['carbs_fibers'] = self.score_carbs_fibers(proteins, lipids, fibers, ash, moisture, em)
        
        # 6.5 Minerals and Ca:P ratio (15 pts)
        components['minerals'] = self.score_minerals(calcium, phosphorus, sodium, em)
        
        # 6.6 Trace elements (9 pts)
        components['trace_elements'] = self.score_trace_elements(zinc, iron, copper, selenium, iodine, em)
        
        # 6.7 Vitamins (6 pts)
        components['vitamins'] = self.score_vitamins(vit_d3, vit_a, vit_e, em)
        
        # 6.8 Ingredient quality (19 pts)
        components['ingredient_quality'] = self.score_ingredient_quality(
            protein_category, protein_quality_score, carb_first_position,
            splitting_detected, transformation_score, has_bha_bht,
            has_artificial_colors, has_natural_antioxidants, has_added_sugars
        )
        
        # 6.9 Energy density (5 pts)
        components['energy_density'] = self.score_energy_density(em, moisture)
        
        # 6.10 Water content (5 pts)
        components['water_content'] = self.score_water_content(moisture)
        
        # Calculate raw score
        s_brut = sum(components.values())
        
        # Step 4: Calculate penalties
        penalties = self.calculate_penalties(
            calcium, phosphorus, proteins, sodium, splitting_detected,
            transformation_score, protein_category, components['carbs_fibers'],
            la, ala, epa_dha, em
        )
        f_penalite = max(0.50, 1 - penalties)
        
        # Step 5: Calculate reliability score
        f_fiabilite = self.calculate_reliability(data)
        
        # Final score
        snc_final = min(s_brut * f_penalite, 100) * f_fiabilite
        
        # Rating
        rating = self.get_rating(snc_final)
        
        return {
            'snc_score': round(snc_final, 1),
            'rating': rating,
            'components': components,
            's_brut': round(s_brut, 1),
            'f_penalite': round(f_penalite, 2),
            'f_fiabilite': round(f_fiabilite, 2),
            'em': round(em, 2),
            'penalties': penalties,
            'details': {
                'disqualification': disqualification,
                'splitting_detected': splitting_detected,
                'protein_category': protein_category
            }
        }
    
    def calculate_em(self, proteins, lipids, fibers, ash, moisture, energy_declared):
        """Calculate metabolizable energy in kcal/100g"""
        if energy_declared:
            return energy_declared / 10  # Convert kcal/kg to kcal/100g
        
        if proteins is not None and lipids is not None:
            # Atwater formula
            ena = max(0, 100 - proteins - lipids - fibers - moisture - ash)
            em = (proteins * 3.5 + lipids * 8.5 + ena * 3.5) / 100
            return em * 10  # Convert to kcal/100g
        
        # Default values
        if moisture and moisture > 50:
            return 8.5  # Wet food
        return 35.0  # Dry food
    
    def check_disqualification(self, calcium, phosphorus, vit_d3, toxic_detected, em):
        """Check for automatic disqualification conditions"""
        
        # Toxic substances
        if toxic_detected and len(toxic_detected) > 0:
            return f"Substance toxique détectée: {', '.join(toxic_detected)}"
        
        # Convert to g/1000 kcal
        if calcium and em:
            ca_g1000 = calcium / em * 10
            if ca_g1000 > 6.0:
                return "Calcium excessif (> 6.0 g/1000 kcal)"
        
        # Ca:P ratio
        if calcium and phosphorus and em:
            ca_g = calcium / em * 10
            p_g = phosphorus / em * 10
            if p_g > 0:
                ratio = ca_g / p_g
                if ratio < 0.6 or ratio > 3.0:
                    return f"Ratio Ca:P déséquilibré ({ratio:.2f})"
        
        # Vitamin D3 excessive
        if vit_d3 and em:
            vit_d_ug = vit_d3 * 0.025 / em / 10  # Convert UI/kg to µg/1000 kcal
            if vit_d_ug > 20:
                return "Vitamine D3 excessive (> 20 µg/1000 kcal)"
        
        return None
    
    def score_proteins(self, proteins, em, protein_category, protein_quality_score):
        """Score proteins (18 pts max)"""
        if proteins is None:
            return 0  # Critical data missing
        
        # Convert to g/1000 kcal
        prot_g = proteins / em * 10
        
        # A - Quantity (8 pts)
        if prot_g < 20 or prot_g > 90:
            score_quantity = 0
        elif 25 <= prot_g <= 50:
            score_quantity = 8
        elif 20 <= prot_g < 25:
            score_quantity = (prot_g - 20) / 5 * 8
        elif 50 < prot_g <= 90:
            score_quantity = (1 - (prot_g - 50) / 40) * 8
        else:
            score_quantity = 0
        
        # B - Quality (5 pts) - from AI
        score_quality = min(5, max(0, protein_quality_score))
        
        # C - Digestibility (5 pts)
        cde = self.cde_values.get(protein_category, 0.60)
        score_digestibility = ((cde - 0.60) / 0.32) * 5
        
        return score_quantity + score_quality + score_digestibility
    
    def score_lipids(self, lipids, em):
        """Score lipids (8 pts max)"""
        if lipids is None:
            return 0  # Critical data missing
        
        lip_g = lipids / em * 10
        
        min_abs, opt_min, opt_max, max_abs = 13.8, 20, 40, 82.5
        pts_max = 8
        
        if lip_g < min_abs or lip_g > max_abs:
            return 0
        elif opt_min <= lip_g <= opt_max:
            return pts_max
        elif lip_g < opt_min:
            return (lip_g - min_abs) / (opt_min - min_abs) * pts_max
        else:
            return (1 - (lip_g - opt_max) / (max_abs - opt_max)) * pts_max
    
    def score_fatty_acids(self, la, ala, epa_dha, em):
        """Score essential fatty acids (10 pts max)"""
        score = 0
        
        # LA (Omega-6) - 3 pts
        if la is not None:
            la_g = la / em * 10
            if 3.3 <= la_g <= 8.0:
                score += 3
            elif 2.8 <= la_g < 3.3:
                score += (la_g - 2.8) / 0.5 * 3
            elif 8.0 < la_g <= 16.3:
                score += (1 - (la_g - 8.0) / 8.3) * 3
            else:
                score += 0
        else:
            score += 1.5  # 50% if absent
        
        # ALA (Omega-3) - 2 pts
        if ala is not None:
            ala_g = ala / em * 10
            if 0.20 <= ala_g <= 1.5:
                score += 2
            elif 0.11 <= ala_g < 0.20:
                score += (ala_g - 0.11) / 0.09 * 2
            elif 1.5 < ala_g <= 3.0:
                score += (1 - (ala_g - 1.5) / 1.5) * 2
            else:
                score += 0
        else:
            score += 1.0
        
        # EPA + DHA - 3 pts
        if epa_dha is not None:
            epa_dha_g = epa_dha / em * 10
            if 0.30 <= epa_dha_g <= 2.0:
                score += 3
            elif 0.11 <= epa_dha_g < 0.30:
                score += (epa_dha_g - 0.11) / 0.19 * 3
            elif 2.0 < epa_dha_g <= 2.8:
                score += (1 - (epa_dha_g - 2.0) / 0.8) * 3
            else:
                score += 0
        else:
            score += 1.5
        
        # Omega-6:Omega-3 ratio - 2 pts
        if la is not None and (ala is not None or epa_dha is not None):
            omega3 = (ala or 0) + (epa_dha or 0)
            if omega3 > 0:
                ratio = la / omega3
                if 4 <= ratio <= 10:
                    score += 2
                elif 3 <= ratio < 4 or 10 < ratio <= 15:
                    score += 1
                else:
                    score += 0
        else:
            score += 1.0
        
        return score
    
    def score_carbs_fibers(self, proteins, lipids, fibers, ash, moisture, em):
        """Score carbohydrates and fibers (5 pts max)"""
        score = 0
        
        # Calculate ENA
        if proteins is not None and lipids is not None:
            ena = max(0, 100 - proteins - lipids - fibers - moisture - ash)
            
            # Score ENA (2 pts)
            if ena <= 25:
                score += 2.0
            elif ena <= 40:
                score += 1.5
            elif ena <= 55:
                score += 1.0
            elif ena <= 65:
                score += 0.5
            else:
                score += 0
        else:
            score += 1.0  # Neutral if data missing
        
        # Score fibers (3 pts)
        if fibers is not None:
            min_abs, opt_min, opt_max, max_abs = 0.5, 1.5, 4.0, 8.0
            pts_max = 3
            
            if fibers < min_abs or fibers > max_abs:
                score += 0
            elif opt_min <= fibers <= opt_max:
                score += pts_max
            elif fibers < opt_min:
                score += (fibers - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (fibers - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.5  # 50% if absent
        
        return score
    
    def score_minerals(self, calcium, phosphorus, sodium, em):
        """Score minerals and Ca:P ratio (15 pts max)"""
        score = 0
        
        # Calcium (4 pts) - CRITICAL
        if calcium is not None:
            ca_g = calcium / em * 10
            min_abs, opt_min, opt_max, max_abs = 0.5, 1.0, 2.5, 4.5
            pts_max = 4
            
            if ca_g < min_abs or ca_g > max_abs:
                score += 0
            elif opt_min <= ca_g <= opt_max:
                score += pts_max
            elif ca_g < opt_min:
                score += (ca_g - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (ca_g - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 0  # Critical = 0 if absent
        
        # Phosphorus (3 pts) - CRITICAL
        if phosphorus is not None:
            p_g = phosphorus / em * 10
            min_abs, opt_min, opt_max, max_abs = 0.5, 0.75, 1.5, 4.0
            pts_max = 3
            
            if p_g < min_abs or p_g > max_abs:
                score += 0
            elif opt_min <= p_g <= opt_max:
                score += pts_max
            elif p_g < opt_min:
                score += (p_g - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (p_g - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 0  # Critical = 0 if absent
        
        # Ca:P ratio (4 pts) - CRITICAL
        if calcium is not None and phosphorus is not None:
            ca_g = calcium / em * 10
            p_g = phosphorus / em * 10
            if p_g > 0:
                ratio = ca_g / p_g
                if 1.2 <= ratio <= 1.8:
                    score += 4
                elif (1.0 <= ratio < 1.2) or (1.8 < ratio <= 2.0):
                    score += 3
                elif (0.8 <= ratio < 1.0) or (2.0 < ratio <= 2.5):
                    score += 1
                else:
                    score += 0
            else:
                score += 0
        else:
            score += 0  # Critical = 0 if absent
        
        # Sodium (1 pt) - SECONDARY
        if sodium is not None:
            na_mg = sodium * 1000 / em * 10
            min_abs, opt_min, opt_max, max_abs = 75, 200, 500, 1000
            pts_max = 1
            
            if na_mg < min_abs or na_mg > max_abs:
                score += 0
            elif opt_min <= na_mg <= opt_max:
                score += pts_max
            elif na_mg < opt_min:
                score += (na_mg - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (na_mg - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 0.5  # 50% if absent
        
        # Potassium (2 pts) - ABSENT = neutral
        score += 1.0
        
        # Magnesium (1 pt) - ABSENT = neutral
        score += 0.5
        
        return score
    
    def score_trace_elements(self, zinc, iron, copper, selenium, iodine, em):
        """Score trace elements (9 pts max) - SECONDARY"""
        score = 0
        
        # Zinc (3 pts)
        if zinc is not None:
            zn_ug = zinc / em * 10
            min_abs, opt_min, opt_max, max_abs = 12, 15, 50, 100
            pts_max = 3
            
            if zn_ug < min_abs or zn_ug > max_abs:
                score += 0
            elif opt_min <= zn_ug <= opt_max:
                score += pts_max
            elif zn_ug < opt_min:
                score += (zn_ug - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (zn_ug - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.5
        
        # Iron (2 pts)
        if iron is not None:
            fe_ug = iron / em * 10
            min_abs, opt_min, opt_max, max_abs = 5, 7.5, 40, 80
            pts_max = 2
            
            if fe_ug < min_abs or fe_ug > max_abs:
                score += 0
            elif opt_min <= fe_ug <= opt_max:
                score += pts_max
            elif fe_ug < opt_min:
                score += (fe_ug - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (fe_ug - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.0
        
        # Copper (2 pts)
        if copper is not None:
            cu_ug = copper / em * 10
            min_abs, opt_min, opt_max, max_abs = 1, 1.5, 7.5, 25
            pts_max = 2
            
            if cu_ug < min_abs or cu_ug > max_abs:
                score += 0
            elif opt_min <= cu_ug <= opt_max:
                score += pts_max
            elif cu_ug < opt_min:
                score += (cu_ug - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (cu_ug - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.0
        
        # Selenium + Iodine (2 pts) - neutral if absent
        score += 1.0
        
        return score
    
    def score_vitamins(self, vit_d3, vit_a, vit_e, em):
        """Score vitamins (6 pts max) - SECONDARY"""
        score = 0
        
        # Vitamin D3 (2 pts)
        if vit_d3 is not None:
            vit_d_ug = vit_d3 * 0.025 / em / 10
            min_abs, opt_min, opt_max, max_abs = 1.5, 3.4, 15, 20
            pts_max = 2
            
            if vit_d_ug < min_abs or vit_d_ug > max_abs:
                score += 0
            elif opt_min <= vit_d_ug <= opt_max:
                score += pts_max
            elif vit_d_ug < opt_min:
                score += (vit_d_ug - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (vit_d_ug - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.0
        
        # Vitamin A (2 pts)
        if vit_a is not None:
            vit_a_ug = vit_a * 0.3 / em / 10
            min_abs, opt_min, opt_max, max_abs = 200, 379, 2500, 16000
            pts_max = 2
            
            if vit_a_ug < min_abs or vit_a_ug > max_abs:
                score += 0
            elif opt_min <= vit_a_ug <= opt_max:
                score += pts_max
            elif vit_a_ug < opt_min:
                score += (vit_a_ug - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (vit_a_ug - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.0
        
        # Vitamin E (2 pts)
        if vit_e is not None:
            vit_e_mg = vit_e / em * 10
            min_abs, opt_min, opt_max, max_abs = 5, 7.5, 50, 250
            pts_max = 2
            
            if vit_e_mg < min_abs or vit_e_mg > max_abs:
                score += 0
            elif opt_min <= vit_e_mg <= opt_max:
                score += pts_max
            elif vit_e_mg < opt_min:
                score += (vit_e_mg - min_abs) / (opt_min - min_abs) * pts_max
            else:
                score += (1 - (vit_e_mg - opt_max) / (max_abs - opt_max)) * pts_max
        else:
            score += 1.0
        
        return score
    
    def score_ingredient_quality(self, protein_category, protein_quality_score, carb_first_position,
                                 splitting_detected, transformation_score, has_bha_bht,
                                 has_artificial_colors, has_natural_antioxidants, has_added_sugars):
        """Score ingredient quality (19 pts max) - AI analysis"""
        score = 0
        
        # A - Protein source quality (5 pts)
        score += min(5, max(0, protein_quality_score))
        
        # B - Carb position (2 pts)
        if carb_first_position >= 4 or carb_first_position == 0:
            score += 2
        elif carb_first_position == 3:
            score += 1.5
        elif carb_first_position == 2:
            score += 0.5
        elif carb_first_position == 1:
            score += 0
        
        # C - Splitting (3 pts)
        if not splitting_detected:
            score += 3
        else:
            score += 0
        
        # D - Transformation level (4 pts)
        score += min(4, max(0, transformation_score))
        
        # E - Preservatives and additives (3 pts)
        if not has_bha_bht:
            score += 1
        if not has_artificial_colors:
            score += 1
        if has_natural_antioxidants:
            score += 1
        
        # F - No added sugars (2 pts)
        if not has_added_sugars:
            score += 2
        
        return score
    
    def score_energy_density(self, em, moisture):
        """Score energy density (5 pts max)"""
        em_kcal_kg = em * 10
        
        # Determine food type
        if moisture and moisture >= 70:
            # Wet food
            if 800 <= em_kcal_kg <= 1500:
                return 5
            elif 600 <= em_kcal_kg <= 1800:
                return 3
            else:
                return 1
        elif moisture and moisture < 70:
            # Dry food
            if 3200 <= em_kcal_kg <= 4200:
                return 5
            elif 2800 <= em_kcal_kg <= 4600:
                return 3
            else:
                return 1
        else:
            # Semi-moist or treat
            return 3
    
    def score_water_content(self, moisture):
        """Score water content (5 pts max)"""
        if moisture is None:
            return 2  # Default neutral
        
        if moisture >= 70:
            return 5
        elif moisture >= 50:
            return 4
        elif moisture >= 10:
            return 3
        elif moisture < 10:
            return 2
        
        return 2
    
    def calculate_penalties(self, calcium, phosphorus, proteins, sodium, splitting_detected,
                           transformation_score, protein_category, carbs_score, la, ala, epa_dha, em):
        """Calculate global penalties"""
        penalties = 0
        
        # Ca:P ratio borderline
        if calcium and phosphorus and em:
            ca_g = calcium / em * 10
            p_g = phosphorus / em * 10
            if p_g > 0:
                ratio = ca_g / p_g
                if ratio < 0.8 or ratio > 2.5:
                    penalties += 0.10
        
        # Low proteins
        if proteins and em:
            prot_g = proteins / em * 10
            if prot_g < 20:
                penalties += 0.10
        
        # High sodium
        if sodium and em:
            na_mg = sodium * 1000 / em * 10
            if na_mg > 700:
                penalties += 0.08
        
        # Splitting
        if splitting_detected:
            penalties += 0.08
        
        # Ultra-processed
        if transformation_score == 0:
            penalties += 0.10
        
        # Vegetable dominant with high carbs
        if protein_category == 'vegetal_dominant' and carbs_score > 2:
            penalties += 0.08
        
        # Artificial flavors (would need AI detection)
        # Omega-6:Omega-3 ratio > 20:1
        if la and (ala or epa_dha) and em:
            omega3 = (ala or 0) + (epa_dha or 0)
            if omega3 > 0:
                ratio = la / omega3
                if ratio > 20:
                    penalties += 0.10
        
        return penalties
    
    def calculate_reliability(self, data):
        """Calculate reliability factor based on data completeness"""
        weights = {
            'proteins': 3, 'calcium': 3, 'phosphorus': 3,
            'lipids': 2, 'fibers': 2, 'ash': 2, 'moisture': 2, 'energy': 2,
            'la': 1, 'ala': 1, 'epa_dha': 1, 'sodium': 1,
            'zinc': 1, 'iron': 1, 'copper': 1, 'selenium': 1, 'iodine': 1,
            'vit_d3': 1, 'vit_a': 1, 'vit_e': 1
        }
        
        total_weight = sum(weights.values())
        declared_weight = 0
        
        for field, weight in weights.items():
            if data.get(field) is not None:
                declared_weight += weight
        
        reliability = (declared_weight / total_weight) * 100
        f_fiabilite = 0.70 + 0.30 * (reliability / 100)
        
        return f_fiabilite
    
    def get_rating(self, score):
        """Get rating based on score"""
        if score >= 90:
            return 'EXCELLENT'
        elif score >= 75:
            return 'TRÈS BON'
        elif score >= 60:
            return 'CORRECT'
        elif score >= 45:
            return 'MÉDIOCRE'
        elif score >= 30:
            return 'INSUFFISANT'
        else:
            return 'DANGEREUX'
