"""
AGENTS 4, 5, 6 PERSHOP PILOTE
Agent 4: Context Genius - Analyse situation client
Agent 5: Geo-Sync - Logistique géographique  
Agent 6: Harmony Engine - Matching final
"""

import os
import json
import re
import math
import ssl
import time
from typing import Dict, List, Optional, Tuple
import certifi
from dotenv import load_dotenv
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

# Charge la configuration
load_dotenv()

# ==================== AGENT 4: CONTEXT GENIUS ====================
class ContextGenius:
    """
    Agent 4: Analyse le contexte situationnel du client
    Utilise Groq pour comprendre le VRAI besoin
    """
    
    def __init__(self):
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.model = os.environ.get("GROQ_MODEL", "mixtral-8x7b-32768")
        
        if not self.api_key or self.api_key.startswith("gsk_taCle"):
            print("⚠️  Mode démo Context Genius")
            self.demo_mode = True
        else:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
                self.demo_mode = False
                print(f"✅ Context Genius: Groq connecté ({self.model})")
            except:
                self.demo_mode = True
    
    def analyze_client_context(self, client_data: Dict) -> Dict:
        """
        Analyse approfondie du contexte client avec IA Groq
        
        client_data doit contenir:
        - description (texte libre)
        - ville (string)
        - budget (string avec €)
        - metier (string)
        - urgence (optionnel)
        - emotion (optionnel: stressé, enthousiaste, perdu...)
        """
        print(f"🎯 Context Genius analyse: {client_data.get('description', '')[:50]}...")
        
        if self.demo_mode:
            return self._demo_context_analysis(client_data)
        
        try:
            # Construction du prompt expert
            prompt = self._build_context_prompt(client_data)
            
            # Appel Groq
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": """Tu es Context Genius, expert en analyse de besoins vestimentaires.
                        Tu comprends le contexte professionnel, émotionnel et situationnel des clients.
                        Sois précis, concret et retourne TOUJOURS du JSON valide."""
                    },
                    {"role": "user", "content": prompt}
                ],
                model=self.model,
                temperature=0.3,
                max_tokens=500
            )
            
            ai_response = response.choices[0].message.content
            
            # Parse la réponse
            analysis = self._parse_context_response(ai_response)
            
            # Applique les règles métier Pershop
            analysis = self._apply_context_rules(analysis, client_data)
            
            return {
                "success": True,
                "analysis": analysis,
                "provider": "groq",
                "model": self.model
            }
            
        except Exception as e:
            print(f"❌ Erreur Context Genius: {e}")
            return self._demo_context_analysis(client_data)
    
    def _build_context_prompt(self, client_data: Dict) -> str:
        """Construit le prompt pour l'analyse contextuelle"""
        return f"""
        ANALYSE CONTEXTUELLE PERSHOP
        
        CLIENT:
        Description: "{client_data.get('description', '')}"
        Métier: {client_data.get('metier', 'Non spécifié')}
        Budget: {client_data.get('budget', 'Non spécifié')}
        Ville: {client_data.get('ville', 'Non spécifié')}
        Émotion: {client_data.get('emotion', 'Non spécifié')}
        Urgence: {client_data.get('urgence', 'Non spécifié')}
        
        TON ANALYSE:
        1. Score d'urgence émotionnelle (0-100): Combien ce client a besoin d'aide MAINTENANT?
        2. Catégorie principale: nouveau_job / mariage / reconversion / confiance / evenement / tri_dressing
        3. Contexte professionnel: corporate / startup / freelance / artistique / technique / autre
        4. Style nécessaire: business_casual / corporate / créatif / décontracté / soirée / chic / streetwear
        5. Niveau hiérarchique: junior / confirmé / senior / directeur / cadre
        6. Blocages détectés: liste des freins psychologiques
        7. Budget adéquation: serré / adapté / large / luxe
        
        RETOURNE UNIQUEMENT CE JSON:
        {{
            "urgence_emotionnelle": 0-100,
            "categorie": "choix ci-dessus",
            "contexte_pro": "choix ci-dessus",
            "style_necessaire": ["liste", "styles"],
            "niveau_hierarchique": "choix ci-dessus",
            "blocages": ["blocage1", "blocage2"],
            "budget_adequation": "choix ci-dessus",
            "recommandations_contextuelles": "2-3 phrases pratiques"
        }}
        """
    
    def _parse_context_response(self, response_text: str) -> Dict:
        """Parse la réponse JSON de Groq"""
        try:
            # Nettoie et extrait le JSON
            text = response_text.strip()
            text = text.replace('```json', '').replace('```', '')
            
            start = text.find('{')
            end = text.rfind('}') + 1
            
            if start != -1:
                return json.loads(text[start:end])
        except:
            pass
        
        # Fallback
        return {
            "urgence_emotionnelle": 50,
            "categorie": "general",
            "contexte_pro": "corporate",
            "style_necessaire": ["business_casual"],
            "niveau_hierarchique": "confirmé",
            "blocages": ["analyse limitée"],
            "budget_adequation": "adapté",
            "recommandations_contextuelles": "Analyser plus en détail avec le client"
        }
    
    def _apply_context_rules(self, analysis: Dict, client_data: Dict) -> Dict:
        """Applique les règles métier Pershop"""
        
        # Règle 1: Boost urgence si émotion stressée
        emotion = client_data.get('emotion', '').lower()
        if any(word in emotion for word in ['stress', 'panique', 'urgent', 'pressé']):
            analysis['urgence_emotionnelle'] = min(100, analysis.get('urgence_emotionnelle', 50) + 30)
        
        # Règle 2: Ajuste le niveau hiérarchique selon le métier
        metier = client_data.get('metier', '').lower()
        if any(word in metier for word in ['directeur', 'ceo', 'responsable', 'chef']):
            analysis['niveau_hierarchique'] = 'directeur'
        elif any(word in metier for word in ['junior', 'débutant', 'stagiaire']):
            analysis['niveau_hierarchique'] = 'junior'
        
        # Règle 3: Budget influence les styles
        budget_str = client_data.get('budget', '')
        if budget_str and '€' in budget_str:
            try:
                budget = int(''.join(filter(str.isdigit, budget_str)))
                if budget < 500:
                    analysis['budget_adequation'] = 'séré'
                    analysis['style_necessaire'].append('économique')
                elif budget > 2000:
                    analysis['budget_adequation'] = 'large'
                    analysis['style_necessaire'].append('qualité')
            except:
                pass
        
        return analysis
    
    def _demo_context_analysis(self, client_data: Dict) -> Dict:
        """Version démo sans IA"""
        desc = client_data.get('description', '').lower()
        
        if 'job' in desc or 'travail' in desc:
            categorie = "nouveau_job"
            urgence = 75
        elif 'mariage' in desc:
            categorie = "mariage"
            urgence = 90
        elif 'confiance' in desc:
            categorie = "confiance"
            urgence = 60
        else:
            categorie = "general"
            urgence = 50
        
        return {
            "success": True,
            "analysis": {
                "urgence_emotionnelle": urgence,
                "categorie": categorie,
                "contexte_pro": "corporate",
                "style_necessaire": ["business_casual"],
                "niveau_hierarchique": "confirmé",
                "blocages": ["mode démo"],
                "budget_adequation": "adapté",
                "recommandations_contextuelles": "Configure GROQ_API_KEY pour analyse IA"
            },
            "provider": "demo",
            "model": "demo"
        }
    
    def get_context_score(self, client_context: Dict, shopper_specialties: List[str]) -> float:
        """
        Calcule un score d'alignement contextuel (0-100)
        Entre le contexte client et les spécialités du shopper
        """
        context_keywords = []
        
        # Extrait les mots-clés du contexte
        if client_context.get('categorie'):
            context_keywords.append(client_context['categorie'])
        
        if client_context.get('contexte_pro'):
            context_keywords.append(client_context['contexte_pro'])
        
        context_keywords.extend(client_context.get('style_necessaire', []))
        
        # Vérifie les correspondances
        matches = 0
        shopper_spec_lower = [s.lower() for s in shopper_specialties]
        
        for keyword in context_keywords:
            keyword_lower = keyword.lower()
            # Vérifie si le mot-clé est dans les spécialités
            for spec in shopper_spec_lower:
                if keyword_lower in spec or spec in keyword_lower:
                    matches += 1
                    break
        
        # Calcule le score
        if not context_keywords:
            return 50  # Score neutre
        
        score = (matches / len(context_keywords)) * 100
        return min(100, score)

# ==================== AGENT 5: GEO-SYNC ====================
class GeoSync:
    """Agent 5 avec geopy - Version corrigée pour problèmes SSL"""
    
    def __init__(self, use_geopy: bool = True):
        print("📍 Initialisation Geo-Sync...")
        
        self.use_geopy = use_geopy
        self.coord_cache = {}
        self.distance_cache = {}
        
        # Base de données des villes (fallback robuste)
        self.city_database = self._build_city_database()
        
        if use_geopy:
            self._init_geopy_safe()
        else:
            print("   Mode: Simulation (pas de geopy)")
    
    def _init_geopy_safe(self):
        """Initialise geopy avec gestion SSL"""
        try:
            from geopy.geocoders import Nominatim
            from geopy.distance import geodesic
            
            # SOLUTION SSL: Créer un contexte SSL personnalisé
            ctx = ssl.create_default_context(cafile=certifi.where())
            
            self.geolocator = Nominatim(
                user_agent="pershop_hackathon_fixed",
                timeout=15,
                ssl_context=ctx  # <-- IMPORTANT: contexte SSL
            )
            self.geodesic = geodesic
            print("   ✅ Geopy initialisé (avec fix SSL)")
            
        except ImportError:
            print("   ⚠️  Geopy non installé. Fallback sur simulation.")
            self.use_geopy = False
        except Exception as e:
            print(f"   ⚠️  Erreur geopy: {e}")
            print("   Fallback sur simulation.")
            self.use_geopy = False
    
    def _build_city_database(self) -> Dict:
        """Base de données complète des villes françaises"""
        return {
            "paris": {"coords": (48.8566, 2.3522), "region": "iledefrance"},
            "lyon": {"coords": (45.7640, 4.8357), "region": "auvergnerhonealpes"},
            "marseille": {"coords": (43.2965, 5.3698), "region": "paca"},
            "toulouse": {"coords": (43.6047, 1.4442), "region": "occitanie"},
            "bordeaux": {"coords": (44.8378, -0.5792), "region": "nouvelleaquitaine"},
            "lille": {"coords": (50.6292, 3.0573), "region": "hautsdefrance"},
            "nice": {"coords": (43.7102, 7.2620), "region": "paca"},
            "nantes": {"coords": (47.2184, -1.5536), "region": "paysdelaloire"},
            "strasbourg": {"coords": (48.5734, 7.7521), "region": "grandest"},
            "montpellier": {"coords": (43.6119, 3.8772), "region": "occitanie"},
            "rennes": {"coords": (48.1173, -1.6778), "region": "bretagne"},
            "rouen": {"coords": (49.4431, 1.0993), "region": "normandie"},
            "grenoble": {"coords": (45.1885, 5.7245), "region": "auvergnerhonealpes"},
            "dijon": {"coords": (47.3220, 5.0415), "region": "bourgognefranchecomte"},
            "angers": {"coords": (47.4784, -0.5632), "region": "paysdelaloire"},
            "nîmes": {"coords": (43.8367, 4.3601), "region": "occitanie"},
            "villeurbanne": {"coords": (45.7662, 4.8795), "region": "auvergnerhonealpes"},
            "clermont-ferrand": {"coords": (45.7772, 3.0870), "region": "auvergnerhonealpes"},
            "le havre": {"coords": (49.4938, 0.1077), "region": "normandie"},
            "saint-étienne": {"coords": (45.4397, 4.3872), "region": "auvergnerhonealpes"},
            "toulon": {"coords": (43.1242, 5.9280), "region": "paca"},
            "amiens": {"coords": (49.8941, 2.2958), "region": "hautsdefrance"},
            "limoges": {"coords": (45.8333, 1.2611), "region": "nouvelleaquitaine"},
            "tour": {"coords": (47.3941, 0.6848), "region": "centrevaldeloire"},
            "nancy": {"coords": (48.6921, 6.1844), "region": "grandest"},
            "orléans": {"coords": (47.9029, 1.9093), "region": "centrevaldeloire"},
            "mulhouse": {"coords": (47.7508, 7.3359), "region": "grandest"},
            "caen": {"coords": (49.1829, -0.3707), "region": "normandie"},
            "boulogne-billancourt": {"coords": (48.8352, 2.2410), "region": "iledefrance"},
            "argenteuil": {"coords": (48.9500, 2.2500), "region": "iledefrance"}
        }
    
    def _get_city_from_location(self, location: str) -> str:
        """Extrait le nom de ville d'une localisation"""
        if not location:
            return "paris"
        
        loc_lower = location.lower()
        
        # Cherche dans la base de données
        for city in self.city_database:
            if city in loc_lower:
                return city
        
        # Fallback: premier mot
        words = loc_lower.split()
        return words[0] if words else "paris"
    
    def _get_coordinates_safe(self, location: str) -> Optional[Tuple[float, float]]:
        """Obtient les coordonnées avec fallback robuste"""
        
        # Vérifie le cache
        if location in self.coord_cache:
            return self.coord_cache[location]
        
        # Essaie geopy si activé
        if self.use_geopy and hasattr(self, 'geolocator'):
            try:
                # Rate limiting
                current_time = time.time()
                if hasattr(self, 'last_call_time'):
                    time_since_last = current_time - self.last_call_time
                    if time_since_last < 1.0:
                        time.sleep(1.0 - time_since_last)
                
                print(f"   🗺️  Tentative geopy: {location}")
                result = self.geolocator.geocode(f"{location}, France", timeout=10)
                
                if hasattr(self, 'last_call_time'):
                    self.last_call_time = time.time()
                
                if result:
                    coords = (result.latitude, result.longitude)
                    self.coord_cache[location] = coords
                    print(f"   ✅ Geopy réussi: {coords}")
                    return coords
                    
            except Exception as e:
                print(f"   ⚠️  Geopy échoué: {type(e).__name__}")
                # Ne pas réessayer tout de suite
        
        # FALLBACK: Utilise la base de données
        city = self._get_city_from_location(location)
        if city in self.city_database:
            coords = self.city_database[city]["coords"]
            self.coord_cache[location] = coords
            print(f"   📍 Fallback DB: {location} → {city.title()} {coords}")
            return coords
        
        # Dernier fallback: Paris
        default_coords = (48.8566, 2.3522)
        self.coord_cache[location] = default_coords
        print(f"   🏛️  Fallback ultime: {location} → Paris")
        return default_coords
    
    def calculate_distance(self, location1: str, location2: str) -> float:
        """Calcule la distance entre deux lieux (version robuste)"""
        
        # Cache
        cache_key = f"{location1}|{location2}"
        if cache_key in self.distance_cache:
            return self.distance_cache[cache_key]
        
        # Même lieu?
        if location1.lower() == location2.lower():
            self.distance_cache[cache_key] = 0.0
            return 0.0
        
        # Obtient les coordonnées
        coords1 = self._get_coordinates_safe(location1)
        coords2 = self._get_coordinates_safe(location2)
        
        # Si geopy est disponible, calcule la vraie distance
        if self.use_geopy and hasattr(self, 'geodesic') and coords1 and coords2:
            try:
                distance_km = self.geodesic(coords1, coords2).km
                self.distance_cache[cache_key] = distance_km
                print(f"   📏 Distance géopy: {distance_km:.1f}km")
                return distance_km
            except Exception:
                pass  # Fallback sur le calcul manuel
        
        # CALCUL MANUEL (formule haversine) - Pas besoin de geopy!
        if coords1 and coords2:
            distance_km = self._haversine_distance(coords1, coords2)
            self.distance_cache[cache_key] = distance_km
            print(f"   📐 Distance calculée: {distance_km:.1f}km")
            return distance_km
        
        # Fallback: distance entre villes
        city1 = self._get_city_from_location(location1)
        city2 = self._get_city_from_location(location2)
        
        if city1 == city2:
            distance = 0.0
        else:
            # Distances pré-calculées
            distance_matrix = {
                ("paris", "lyon"): 465.0,
                ("paris", "marseille"): 660.0,
                ("paris", "toulouse"): 590.0,
                ("paris", "bordeaux"): 500.0,
                ("paris", "lille"): 200.0,
                ("paris", "nice"): 690.0,
                ("lyon", "marseille"): 280.0,
                ("lyon", "toulouse"): 380.0,
                ("lyon", "bordeaux"): 450.0,
                ("marseille", "nice"): 150.0,
                ("bordeaux", "toulouse"): 210.0,
                ("nantes", "paris"): 340.0,
                ("strasbourg", "paris"): 400.0,
                ("montpellier", "marseille"): 120.0
            }
            
            key = tuple(sorted([city1, city2]))
            distance = distance_matrix.get(key, 300.0)  # 300km par défaut
        
        self.distance_cache[cache_key] = distance
        return distance
    
    def _haversine_distance(self, coords1: Tuple[float, float], 
                           coords2: Tuple[float, float]) -> float:
        """Calcule la distance avec la formule haversine (sans geopy)"""
        from math import radians, sin, cos, sqrt, atan2
        
        # Rayon de la Terre en km
        R = 6371.0
        
        lat1, lon1 = radians(coords1[0]), radians(coords1[1])
        lat2, lon2 = radians(coords2[0]), radians(coords2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def find_nearest_shoppers(self, client_location: str, shoppers: List[Dict]) -> List[Dict]:
        """Trouve les shoppers les plus proches - VERSION CORRIGÉE"""
        print(f"\n📍 Recherche shoppers près de: {client_location}")
        
        results = []
        
        for shopper in shoppers:
            shopper_location = shopper.get("location", "")
            
            # CALCUL DISTANCE CORRIGÉ
            try:
                distance_km = self.calculate_distance(client_location, shopper_location)
            except Exception as e:
                print(f"   ⚠️  Erreur distance pour {shopper.get('name')}: {e}")
                distance_km = 100.0  # Valeur par défaut
            
            # Détermine le format (CORRECTION: distance_km est un float, pas un dict)
            if isinstance(distance_km, (int, float)):
                if distance_km < 10:
                    format_rec = "PRÉSENTIEL 🚶"
                    explanation = f"À {distance_km:.1f}km (très proche)"
                    score = 95
                elif distance_km < 30:
                    format_rec = "PRÉSENTIEL 🚗"
                    explanation = f"À {distance_km:.1f}km (trajet raisonnable)"
                    score = 80
                elif distance_km < 50:
                    format_rec = "VISIO OU PRÉSENTIEL 📍"
                    explanation = f"À {distance_km:.1f}km (visio recommandée)"
                    score = 65
                else:
                    format_rec = "VISIO 📹"
                    explanation = f"À {distance_km:.1f}km (trop loin pour présentiel)"
                    score = 40
            else:
                # Fallback si distance_km n'est pas un nombre
                format_rec = "VISIO 📹"
                explanation = "Distance non calculable"
                score = 30
                distance_km = 999.0
            
            results.append({
                "shopper": shopper,
                "distance_km": round(float(distance_km), 1) if isinstance(distance_km, (int, float)) else 999.0,
                "format": format_rec,
                "explanation": explanation,
                "geo_score": float(score)  # Assure que c'est un float
            })
        
        # Trie par distance
        results.sort(key=lambda x: x["distance_km"])
        
        return results
    
    def get_convenience_score(self, client_data: Dict, shopper: Dict) -> Dict[str, float]:
        """Calcule le score de praticité - VERSION SIMPLIFIÉE"""
        client_location = client_data.get("ville", "Paris")
        shopper_location = shopper.get("location", "")
        
        try:
            # 1. Distance
            distance_km = self.calculate_distance(client_location, shopper_location)
            
            # S'assurer que distance_km est un nombre
            if not isinstance(distance_km, (int, float)):
                distance_km = 100.0  # Valeur par défaut
            
            # 2. Score distance
            if distance_km == 0:
                distance_score = 100.0
            elif distance_km < 5:
                distance_score = 95.0
            elif distance_km < 15:
                distance_score = 85.0
            elif distance_km < 30:
                distance_score = 70.0
            elif distance_km < 50:
                distance_score = 55.0
            elif distance_km < 100:
                distance_score = 40.0
            else:
                distance_score = 25.0
            
            # 3. Score format et déterminer le format recommandé
            if distance_km < 20:
                format_score = 100.0
                recommended_format = "express" if distance_km < 10 else "standard"
            elif distance_km < 50:
                format_score = 75.0
                recommended_format = "standard"
            else:
                format_score = 50.0
                recommended_format = "long_distance"
            
            # 4. Score disponibilité
            rating = float(shopper.get("rating", 3.0))
            availability_score = min(100.0, rating * 20.0)
            
            # 5. Score final
            convenience_score = (
                distance_score * 0.6 +
                format_score * 0.3 +
                availability_score * 0.1
            )
            
            return {
                "convenience_score": float(round(convenience_score, 1)),
                "availability_score": float(round(availability_score, 1)),
                "distance_km": float(round(distance_km, 1)),
                "recommended_format": recommended_format,
                "client_city": client_location,
                "shopper_city": shopper_location
            }
            
        except Exception as e:
            print(f"   ⚠️  Erreur convenience_score: {e}")
            return {
                "convenience_score": 50.0,
                "availability_score": 60.0,
                "distance_km": 100.0,
                "recommended_format": "standard",
                "client_city": client_location,
                "shopper_city": shopper_location
            }
    
    def get_distance_info(self, location1: str, location2: str) -> Dict:
        """Retourne les infos de distance de manière sécurisée"""
        try:
            distance = self.calculate_distance(location1, location2)
            
            if isinstance(distance, (int, float)):
                if distance < 10:
                    format_rec = "PRÉSENTIEL"
                elif distance < 50:
                    format_rec = "PRÉSENTIEL OU VISIO"
                else:
                    format_rec = "VISIO"
            else:
                distance = 100.0
                format_rec = "VISIO"
            
            return {
                "distance_km": round(float(distance), 1),
                "recommended_format": format_rec,
                "success": True
            }
            
        except Exception as e:
            print(f"   ⚠️  Erreur get_distance_info: {e}")
            return {
                "distance_km": 100.0,
                "recommended_format": "VISIO",
                "success": False,
                "error": str(e)
            }

# ==================== AGENT 6: HARMONY ENGINE ====================
class HarmonyEngine:
    """
    Agent 6: Orchestrateur final - Calcule les scores et fait les recommandations
    Implémente la formule de scoring officielle Pershop
    """
    
    def __init__(self, context_agent: ContextGenius, geo_agent: GeoSync):
        self.context_agent = context_agent
        self.geo_agent = geo_agent
        
        # Pondérations officielles Pershop
        self.weights = {
            "emotional_fit": 0.25,        # Mirror (simulé)
            "color_match": 0.15,          # Chromatic (simulé)
            "morpho_expertise": 0.20,     # Morpho (simulé)
            "context_alignment": 0.25,    # Context Genius (REEL)
            "convenience": 0.10,          # Geo-Sync (REEL)
            "social_proof": 0.05          # Rating shoppers
        }
    
    def calculate_final_score(self, client_data: Dict, shopper_data: Dict, 
                             context_analysis: Dict) -> Dict:
        """
        Calcule le score final selon la formule Pershop:
        
        Score_Final = (
          Mirror_EmotionalFit × 0.25 +
          Chromatic_ColorMatch × 0.15 +  
          Morpho_BodyExpertise × 0.20 +
          Context_SituationAlignment × 0.25 +
          GeoSync_Convenience × 0.10 +
          SocialProof_Rating × 0.05
        ) × Availability_Factor
        """
        
        # 1. Mirror_EmotionalFit (simulé pour hackathon)
        emotional_score = self._simulate_emotional_fit(client_data, shopper_data)
        
        # 2. Chromatic_ColorMatch (simulé)
        color_score = self._simulate_color_match(client_data, shopper_data)
        
        # 3. Morpho_BodyExpertise (simulé)
        morpho_score = self._simulate_morpho_expertise(shopper_data)
        
        # 4. Context_SituationAlignment (REEL - Context Genius)
        context_score = self.context_agent.get_context_score(
            context_analysis, 
            shopper_data.get("specialties", [])
        )
        
        # 5. GeoSync_Convenience (REEL - Geo-Sync)
        geo_result = self.geo_agent.get_convenience_score(client_data, shopper_data)
        convenience_score = geo_result["convenience_score"]
        
        # 6. SocialProof_Rating (Note du shopper)
        rating = shopper_data.get("rating", 3.0)
        social_score = (rating / 5.0) * 100
        
        # 7. Availability Factor (facteur multiplicatif)
        availability_factor = geo_result["availability_score"] / 100
        
        # CALCUL FINAL
        weighted_score = (
            emotional_score * self.weights["emotional_fit"] +
            color_score * self.weights["color_match"] +
            morpho_score * self.weights["morpho_expertise"] +
            context_score * self.weights["context_alignment"] +
            convenience_score * self.weights["convenience"] +
            social_score * self.weights["social_proof"]
        )
        
        # Applique le facteur disponibilité
        final_score = weighted_score * availability_factor
        
        # Détails des scores
        score_details = {
            "emotional_fit": round(emotional_score, 1),
            "color_match": round(color_score, 1),
            "morpho_expertise": round(morpho_score, 1),
            "context_alignment": round(context_score, 1),
            "convenience": round(convenience_score, 1),
            "social_proof": round(social_score, 1),
            "availability_factor": round(availability_factor, 2),
            "weighted_score": round(weighted_score, 1),
            "final_score": round(final_score, 1)
        }
        
        return {
            "shopper_id": shopper_data["id"],
            "shopper_name": shopper_data["name"],
            "final_score": round(final_score, 1),
            "score_details": score_details,
            "geo_info": {
                "distance_km": geo_result["distance_km"],
                "recommended_format": geo_result["recommended_format"],
                "client_city": geo_result["client_city"],
                "shopper_city": geo_result["shopper_city"]
            },
            "match_explanation": self._generate_match_explanation(score_details, shopper_data)
        }
    
    def _simulate_emotional_fit(self, client_data: Dict, shopper_data: Dict) -> float:
        """Simule le score émotionnel Mirror"""
        # Pour hackathon: basé sur l'expérience et les avis
        experience = shopper_data.get("experience_years", 1)
        rating = shopper_data.get("rating", 3.0)
        
        # Plus d'expérience = mieux comprendre les émotions
        base_score = min(100, experience * 10 + 40)
        
        # Ajustement selon la note
        if rating > 4.5:
            base_score += 15
        elif rating > 4.0:
            base_score += 5
        
        # Client stressé besoin d'un shopper expérimenté
        emotion = client_data.get("emotion", "").lower()
        if any(word in emotion for word in ["stress", "anxiété", "panique"]):
            if experience >= 5:
                base_score += 20
            else:
                base_score -= 10
        
        return min(100, max(20, base_score))
    
    def _simulate_color_match(self, client_data: Dict, shopper_data: Dict) -> float:
        """Simule le score colorimétrique Chromatic"""
        # Pour hackathon: basé sur les spécialités
        specialties = ' '.join(shopper_data.get("specialties", [])).lower()
        
        if any(word in specialties for word in ["couleur", "colorimétrie", "teint", "palette"]):
            return 85  # Expert en couleurs
        
        if any(word in specialties for word in ["luxe", "chic", "élégant"]):
            return 75  # Bon sens des couleurs
        
        return 60  # Standard
    
    def _simulate_morpho_expertise(self, shopper_data: Dict) -> float:
        """Simule le score morphologie Morpho-Match"""
        specialties = ' '.join(shopper_data.get("specialties", [])).lower()
        experience = shopper_data.get("experience_years", 1)
        
        if any(word in specialties for word in ["morphologie", "silhouette", "taille", "proportion"]):
            base_score = 90
        elif any(word in specialties for word in ["grandes tailles", "courbes", "sur-mesure"]):
            base_score = 80
        else:
            base_score = 60
        
        # Expérience améliore l'expertise morpho
        base_score += min(20, experience * 2)
        
        return min(100, base_score)
    
    def _generate_match_explanation(self, scores: Dict, shopper_data: Dict) -> str:
        """Génère une explication narrative du match"""
        strengths = []
        
        if scores["emotional_fit"] > 80:
            strengths.append("excellent pour le soutien émotionnel")
        
        if scores["context_alignment"] > 75:
            strengths.append("parfaitement aligné avec votre contexte")
        
        if scores["convenience"] > 70:
            strengths.append("très pratique géographiquement")
        
        if scores["morpho_expertise"] > 80:
            strengths.append("expert en morphologie")
        
        if not strengths:
            strengths = ["bon match global"]
        
        specialties = shopper_data.get("specialties", [])[:2]
        
        return f"{shopper_data['name']} est {', '.join(strengths)}. Spécialisé en {', '.join(specialties)}."
    
    def rank_shoppers(self, client_data: Dict, shoppers: List[Dict], 
                     context_analysis: Dict, top_n: int = 3) -> List[Dict]:
        """
        Classe les shoppers et retourne le top N
        """
        ranked = []
        
        for shopper in shoppers:
            score_result = self.calculate_final_score(client_data, shopper, context_analysis)
            ranked.append(score_result)
        
        # Trie par score final décroissant
        ranked.sort(key=lambda x: x["final_score"], reverse=True)
        
        # Génère le pre-brief pour le top 1
        if ranked:
            top_shopper = next(s for s in shoppers if s["id"] == ranked[0]["shopper_id"])
            ranked[0]["pre_brief"] = self._generate_pre_brief(client_data, top_shopper, context_analysis)
        
        return ranked[:top_n]
    
    def _generate_pre_brief(self, client_data: Dict, shopper_data: Dict, 
                           context_analysis: Dict) -> Dict:
        """Génère le pre-brief augmenté pour le shopper"""
        return {
            "client_summary": {
                "besoin_principal": context_analysis.get("categorie", "général"),
                "urgence": context_analysis.get("urgence_emotionnelle", 50),
                "contexte_pro": context_analysis.get("contexte_pro", "standard"),
                "style_souhaité": context_analysis.get("style_necessaire", ["business_casual"]),
                "blocages": context_analysis.get("blocages", [])
            },
            "recommendations": [
                "Préparer 3 looks clés adaptés au contexte",
                "Anticiper les questions sur le budget",
                "Aborder délicatement les points sensibles"
            ],
            "conversation_guide": [
                "Commencez par valider le niveau de confiance actuel",
                "Discutez des contraintes budgétaires ouvertement",
                "Terminez en co-créant des objectifs clairs"
            ],
            "success_metrics": [
                "Client se sent compris et écouté",
                "Proposition adaptée au budget et contexte",
                "Objectifs de style clairement définis"
            ]
        }

# ==================== PERSHOP SYSTEM (TES 3 AGENTS) ====================
class PershopSystem:
    """Système complet avec tes 3 agents"""
    
    def __init__(self):
        print("🚀 Initialisation Pershop System...")
        self.context_genius = ContextGenius()
        self.geo_sync = GeoSync()
        self.harmony_engine = HarmonyEngine(self.context_genius, self.geo_sync)
        print("✅ System prêt avec agents 4, 5, 6!\n")
    
    def process(self, client_data: Dict, all_shoppers: List[Dict]) -> Dict:
        """
        Traitement complet d'une requête client
        """
        print("=" * 60)
        print(f"🎯 TRAITEMENT PERSHOP: {client_data.get('ville', 'Inconnu')}")
        print("=" * 60)
        
        # 1. Analyse contextuelle (Agent 4)
        print("\n1. 🎯 CONTEXT GENIUS (Agent 4)...")
        context_result = self.context_genius.analyze_client_context(client_data)
        
        print(f"   ✅ Urgence: {context_result['analysis']['urgence_emotionnelle']}/100")
        print(f"   🎯 Catégorie: {context_result['analysis']['categorie']}")
        print(f"   💼 Contexte: {context_result['analysis']['contexte_pro']}")
        
        # 2. Matching final (Agent 6 avec Agent 5 intégré)
        print("\n2. 🎼 HARMONY ENGINE (Agent 6 + 5)...")
        recommendations = self.harmony_engine.rank_shoppers(
            client_data, 
            all_shoppers, 
            context_result["analysis"],
            top_n=3
        )
        
        print(f"   📊 {len(recommendations)} recommandations générées")
        
        # 3. Résultats finaux
        return {
            "client": {
                "ville": client_data.get("ville"),
                "description": client_data.get("description", "")[:100],
                "metier": client_data.get("metier", ""),
                "urgence": client_data.get("urgence", "")
            },
            "context_analysis": context_result,
            "recommendations": recommendations,
            "top_recommendation": recommendations[0] if recommendations else None,
            "timestamp": "2024-11-15"  # En vrai: datetime.now()
        }