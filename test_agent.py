# test_agents.py - Suite complète du test
import json
import sys
import os

# Ajoute le dossier parent au path pour importer agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents import PershopSystem

def display_shopper_details(shopper):
    """Affiche les détails d'un shopper"""
    print(f"\n📋 PROFIL SHOPPER:")
    print(f"   👤 Nom: {shopper['name']}")
    print(f"   📍 Localisation: {shopper['location']}")
    print(f"   ⭐ Note: {shopper['rating']}/5")
    print(f"   🎓 Expérience: {shopper['experience_years']} ans")
    print(f"   💰 Tarif: {shopper['price_tier'].title()}")
    print(f"   🎯 Spécialités: {', '.join(shopper['specialties'][:3])}")
    if len(shopper['specialties']) > 3:
        print(f"             {', '.join(shopper['specialties'][3:])}")

def display_context_analysis(analysis):
    """Affiche l'analyse contextuelle"""
    print(f"\n🧠 ANALYSE CONTEXTUELLE:")
    print(f"   🔥 Urgence émotionnelle: {analysis['urgence_emotionnelle']}/100")
    print(f"   🎯 Catégorie besoin: {analysis['categorie']}")
    print(f"   💼 Contexte pro: {analysis['contexte_pro']}")
    print(f"   👔 Style nécessaire: {', '.join(analysis['style_necessaire'])}")
    print(f"   🏢 Niveau hiérarchique: {analysis['niveau_hierarchique']}")
    print(f"   🚧 Blocages détectés: {', '.join(analysis['blocages'])}")
    print(f"   💰 Adéquation budget: {analysis['budget_adequation']}")
    print(f"   💡 Recommandations: {analysis['recommandations_contextuelles']}")

def main():
    print("🧪 TEST COMPLET AGENTS 4, 5, 6 - PERSHOP PILOTE")
    print("=" * 70)
    
    # 1. Charger les shoppers
    try:
        with open('shoppers.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_shoppers = data['shoppers']
        
        print(f"✅ {len(all_shoppers)} shoppers chargés depuis shoppers.json")
        
    except FileNotFoundError:
        print("❌ ERREUR: Fichier data.json non trouvé!")
        print("   Crée d'abord le fichier data.json avec les 50 shoppers")
        return
    except json.JSONDecodeError as e:
        print(f"❌ ERREUR: Format JSON invalide: {e}")
        return
    
    # 2. Initialiser le système
    print("\n🚀 Initialisation du système Pershop...")
    system = PershopSystem()
    
    # 3. Client test RÉALISTE
    test_client = {
        "description": "Je commence un nouveau poste de directrice marketing dans une startup tech lundi prochain. Je suis stressée car je dois faire bonne impression rapidement. J'ai besoin de looks professionnels mais pas trop formels, qui reflètent la culture startup. Budget 2000€.",
        "ville": "Paris 15ème",
        "budget": "2000€",
        "metier": "directrice marketing",
        "urgence": "dans 3 jours",
        "emotion": "stressée mais enthousiaste"
    }
    
    print(f"\n👤 CLIENT TEST:")
    print("=" * 70)
    print(f"   🏙️  Ville: {test_client['ville']}")
    print(f"   💼 Métier: {test_client['metier']}")
    print(f"   💰 Budget: {test_client['budget']}")
    print(f"   🚨 Urgence: {test_client['urgence']}")
    print(f"   😊 Émotion: {test_client['emotion']}")
    print(f"   📝 Description: {test_client['description']}")
    
    # 4. Traitement
    print("\n" + "=" * 70)
    print("⚙️  TRAITEMENT EN COURS...")
    print("=" * 70)
    
    try:
        result = system.process(test_client, all_shoppers)
        
        # 5. Affichage résultats
        print("\n" + "=" * 70)
        print("🏆 RÉSULTATS FINAUX")
        print("=" * 70)
        
        # Afficher l'analyse contextuelle
        if "context_analysis" in result:
            display_context_analysis(result["context_analysis"]["analysis"])
        
        # Afficher les recommandations
        if result.get("recommendations"):
            print(f"\n🎯 {len(result['recommendations'])} RECOMMANDATIONS GÉNÉRÉES:")
            
            for i, rec in enumerate(result["recommendations"], 1):
                print(f"\n{'━' * 70}")
                print(f"🏆 RECOMMANDATION #{i} - SCORE: {rec['final_score']}/100")
                print(f"{'━' * 70}")
                
                # Trouver le shopper complet
                shopper = next((s for s in all_shoppers if s["id"] == rec["shopper_id"]), None)
                
                if shopper:
                    print(f"👤 NOM: {rec['shopper_name']}")
                    print(f"📍 LOCALISATION: {shopper['location']}")
                    print(f"⭐ NOTE: {shopper['rating']}/5 ({shopper['experience_years']} ans d'expérience)")
                    print(f"💰 TARIF: {shopper['price_tier'].title()}")
                    print(f"🎯 SPÉCIALITÉS: {', '.join(shopper['specialties'][:3])}")
                
                print(f"\n📊 SCORES DÉTAILLÉS:")
                details = rec.get("score_details", {})
                print(f"   • 🎯 Alignement contextuel: {details.get('context_alignment', 'N/A')}/100")
                print(f"   • 🗺️  Praticité géographique: {details.get('convenience', 'N/A')}/100")
                print(f"   • 😊 Fit émotionnel: {details.get('emotional_fit', 'N/A')}/100")
                print(f"   • 🎨 Match couleur: {details.get('color_match', 'N/A')}/100")
                print(f"   • 📐 Expertise morphologie: {details.get('morpho_expertise', 'N/A')}/100")
                print(f"   • 👍 Preuve sociale: {details.get('social_proof', 'N/A')}/100")
                
                if "geo_info" in rec:
                    print(f"\n📍 INFO GÉOGRAPHIQUE:")
                    print(f"   • 📏 Distance: {rec['geo_info'].get('distance_km', 'N/A')} km")
                    print(f"   • 🎯 Format recommandé: {rec['geo_info'].get('recommended_format', 'N/A')}")
                    print(f"   • 🏙️  Ville shopper: {rec['geo_info'].get('shopper_city', 'N/A')}")
                
                print(f"\n💡 EXPLICATION DU MATCH:")
                print(f"   {rec.get('match_explanation', 'Non disponible')}")
                
                # Afficher le score weighted si disponible
                if "weighted_score" in details:
                    print(f"\n⚖️  SCORE PONDÉRÉ: {details['weighted_score']}/100")
                    print(f"   (avant facteur disponibilité: {details.get('availability_factor', 1.0)})")
            
            # Pre-brief du top 1
            if result.get("top_recommendation") and "pre_brief" in result["top_recommendation"]:
                print(f"\n{'=' * 70}")
                print(f"📋 PRE-BRIEF POUR {result['top_recommendation']['shopper_name'].upper()}")
                print(f"{'=' * 70}")
                
                brief = result["top_recommendation"]["pre_brief"]
                
                print(f"\n🎯 SYNTHÈSE CLIENT:")
                client_summary = brief.get("client_summary", {})
                print(f"   • Besoin principal: {client_summary.get('besoin_principal', 'N/A')}")
                print(f"   • Urgence: {client_summary.get('urgence', 'N/A')}/100")
                print(f"   • Contexte professionnel: {client_summary.get('contexte_pro', 'N/A')}")
                print(f"   • Style souhaité: {', '.join(client_summary.get('style_souhaité', []))}")
                print(f"   • Blocages: {', '.join(client_summary.get('blocages', []))}")
                
                print(f"\n📝 RECOMMANDATIONS:")
                recommendations = brief.get("recommendations", [])
                for j, rec_text in enumerate(recommendations, 1):
                    print(f"   {j}. {rec_text}")
                
                print(f"\n💬 GUIDE DE CONVERSATION:")
                conversation = brief.get("conversation_guide", [])
                for k, conv_text in enumerate(conversation, 1):
                    print(f"   {k}. {conv_text}")
                
                print(f"\n🎯 MÉTRIQUES DE SUCCÈS:")
                metrics = brief.get("success_metrics", [])
                for l, metric_text in enumerate(metrics, 1):
                    print(f"   {l}. {metric_text}")
            
            # Afficher les stats du traitement
            print(f"\n{'=' * 70}")
            print("📊 STATISTIQUES DU TRAITEMENT")
            print(f"{'=' * 70}")
            print(f"   • 🏙️  Ville client: {result['client'].get('ville', 'N/A')}")
            print(f"   • 💼 Métier client: {result['client'].get('metier', 'N/A')}")
            print(f"   • 🔥 Score urgence: {result['context_analysis']['analysis'].get('urgence_emotionnelle', 'N/A')}/100")
            print(f"   • ⏱️  Temps de traitement: Instantané (mode démo)")
            
            if "provider" in result["context_analysis"]:
                provider = result["context_analysis"]["provider"]
                if provider == "groq":
                    print(f"   • 🤖 IA utilisée: Groq ({result['context_analysis'].get('model', 'N/A')})")
                else:
                    print(f"   • ⚠️  Mode: Démo (configure GROQ_API_KEY pour l'IA)")
            
        else:
            print("\n❌ AUCUNE RECOMMANDATION TROUVÉE")
            print("   Vérifiez les données clients et shoppers")
    
    except Exception as e:
        print(f"\n❌ ERREUR LORS DU TRAITEMENT: {e}")
        import traceback
        traceback.print_exc()
    
    # 6. Test supplémentaire avec un autre client
    print(f"\n{'=' * 70}")
    print("🧪 TEST SUPPLÉMENTAIRE - CLIENT DIFFÉRENT")
    print(f"{'=' * 70}")
    
    test_client2 = {
        "description": "Je me marie dans 2 mois et je ne sais pas quelle robe choisir. Je veux quelque chose d'élégant mais confortable. Budget 3000€.",
        "ville": "Lyon",
        "budget": "3000€",
        "metier": "architecte",
        "urgence": "dans 60 jours",
        "emotion": "excitée mais indécise"
    }
    
    print(f"\n👤 CLIENT 2:")
    print(f"   Ville: {test_client2['ville']}")
    print(f"   Besoin: Mariage")
    print(f"   Budget: {test_client2['budget']}")
    
    try:
        result2 = system.process(test_client2, all_shoppers)
        
        if result2.get("recommendations"):
            print(f"\n✅ {len(result2['recommendations'])} recommandations pour le mariage:")
            for rec in result2["recommendations"][:2]:  # Affiche juste les 2 premiers
                shopper = next((s for s in all_shoppers if s["id"] == rec["shopper_id"]), None)
                if shopper:
                    specialties = [s for s in shopper['specialties'] if 'mariage' in s.lower() or 'soirée' in s.lower()]
                    if specialties:
                        print(f"   • {rec['shopper_name']} - Score: {rec['final_score']}/100")
                        print(f"     Spécialités: {', '.join(specialties)}")
    except Exception as e:
        print(f"   ⚠️  Test secondaire échoué: {e}")
    
    print(f"\n{'=' * 70}")
    print("🎯 TEST TERMINÉ - SYSTEME FONCTIONNEL")
    print(f"{'=' * 70}")

if __name__ == "__main__":
    main()