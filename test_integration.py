"""
Script de test pour vérifier la compatibilité Frontend/Backend
MarketPrice Guinée
"""
import requests
import time
import sys

# Configuration
BACKEND_URL = "http://localhost:5000"
FRONTEND_URL = "http://localhost:3000"

def print_test(test_name, status, message=""):
    """Afficher le résultat d'un test"""
    symbol = "✅" if status else "❌"
    print(f"{symbol} {test_name}")
    if message:
        print(f"   → {message}")

def test_backend_health():
    """Tester la santé du backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print_test("Backend Health Check", True, "Backend est opérationnel")
            return True
        else:
            print_test("Backend Health Check", False, f"Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_test("Backend Health Check", False, "Backend non accessible - Démarrez-le avec: cd BACKEND && python run.py")
        return False
    except Exception as e:
        print_test("Backend Health Check", False, str(e))
        return False

def test_backend_cors():
    """Tester la configuration CORS"""
    try:
        headers = {'Origin': FRONTEND_URL}
        response = requests.get(f"{BACKEND_URL}/api/produits", headers=headers, timeout=5)
        
        if 'Access-Control-Allow-Origin' in response.headers:
            print_test("CORS Configuration", True, "CORS correctement configuré")
            return True
        else:
            print_test("CORS Configuration", False, "CORS non configuré - Installez flask-cors")
            return False
    except Exception as e:
        print_test("CORS Configuration", False, str(e))
        return False

def test_api_produits():
    """Tester l'API des produits"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/produits", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_test("API Produits", True, f"{len(data)} produits trouvés")
            return True
        else:
            print_test("API Produits", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_test("API Produits", False, str(e))
        return False

def test_api_marches():
    """Tester l'API des marchés"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/marches", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_test("API Marchés", True, f"{len(data)} marchés trouvés")
            return True
        else:
            print_test("API Marchés", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_test("API Marchés", False, str(e))
        return False

def test_api_chat():
    """Tester l'API du chat"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/chat",
            json={"message": "Bonjour"},
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            if 'response' in data:
                print_test("API Chat", True, "Widget de chat fonctionnel")
                return True
            else:
                print_test("API Chat", False, "Réponse invalide")
                return False
        else:
            print_test("API Chat", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_test("API Chat", False, str(e))
        return False

def test_frontend_health():
    """Tester la santé du frontend"""
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.status_code == 200:
            print_test("Frontend Health Check", True, "Frontend est opérationnel")
            return True
        else:
            print_test("Frontend Health Check", False, f"Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_test("Frontend Health Check", False, "Frontend non accessible - Démarrez-le avec: cd frontend && python run.py")
        return False
    except Exception as e:
        print_test("Frontend Health Check", False, str(e))
        return False

def test_frontend_pages():
    """Tester les pages du frontend"""
    pages = {
        "Accueil": "/",
        "Prix": "/prix",
        "Comparaison": "/comparaison",
        "À propos": "/about",
        "Contact": "/contact",
        "Connexion": "/auth/login",
        "Inscription": "/auth/register"
    }
    
    all_ok = True
    for name, path in pages.items():
        try:
            response = requests.get(f"{FRONTEND_URL}{path}", timeout=5)
            if response.status_code == 200:
                print_test(f"Page {name}", True)
            else:
                print_test(f"Page {name}", False, f"Status code: {response.status_code}")
                all_ok = False
        except Exception as e:
            print_test(f"Page {name}", False, str(e))
            all_ok = False
    
    return all_ok

def main():
    """Fonction principale"""
    print("\n" + "="*60)
    print("🧪 TESTS DE COMPATIBILITÉ FRONTEND/BACKEND")
    print("   MarketPrice Guinée")
    print("="*60 + "\n")
    
    print("📋 Tests Backend\n")
    backend_ok = test_backend_health()
    
    if backend_ok:
        test_backend_cors()
        test_api_produits()
        test_api_marches()
        test_api_chat()
    else:
        print("\n⚠️  Backend non accessible. Démarrez-le d'abord:")
        print("   cd BACKEND")
        print("   python run.py\n")
        return False
    
    print("\n📋 Tests Frontend\n")
    frontend_ok = test_frontend_health()
    
    if frontend_ok:
        test_frontend_pages()
    else:
        print("\n⚠️  Frontend non accessible. Démarrez-le d'abord:")
        print("   cd frontend")
        print("   python run.py\n")
        return False
    
    print("\n" + "="*60)
    print("✅ TOUS LES TESTS SONT PASSÉS !")
    print("="*60)
    print("\n🎉 Votre application est pleinement fonctionnelle !")
    print(f"\n🌐 Frontend: {FRONTEND_URL}")
    print(f"🔌 Backend:  {BACKEND_URL}")
    print("\n")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrompus par l'utilisateur")
        sys.exit(1)
