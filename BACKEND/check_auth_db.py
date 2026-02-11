
from app import create_app, db
from app.models import User
import sys

app = create_app()

print("🔍 Diagnostic de la Base de Données (Authentification)...")

with app.app_context():
    # 1. Vérifier si la table existe
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    if 'user' not in inspector.get_table_names():
        print("❌ ERREUR CRITIQUE: La table 'user' n'existe pas dans la base de données !")
        print("💡 SOLUTION: Lancez les migrations (flask db upgrade) pour créer les tables.")
        sys.exit(1)
    else:
        print("✅ La table 'user' existe.")

    # 2. Vérifier le contenu
    try:
        count = User.query.count()
        print(f"✅ Nombre d'utilisateurs actuels : {count}")
    except Exception as e:
        print(f"❌ ERREUR SQL lors du comptage: {e}")
        # Probablement un changement de colonne manquant

    # 3. Test d'insertion (Simuler inscription)
    print("\n🛠 Tentative d'inscription simulée...")
    test_u = "diag_user_" + str(count + 1)
    test_e = f"{test_u}@test.com"
    
    try:
        # Vérifier doublon
        existing = User.query.filter_by(username="admin").first()
        if existing:
            print(f"ℹ️ L'utilisateur 'admin' existe déjà (ID: {existing.id}, Rôle: {existing.role})")
        
        # Créer nouvel user
        new_user = User(username=test_u, email=test_e, role='user')
        new_user.set_password("password123")
        db.session.add(new_user)
        db.session.commit()
        print(f"✅ SUCCÈS: Utilisateur de test '{test_u}' créé avec ID {new_user.id} !")
        
        # Test de suppression pour nettoyer
        db.session.delete(new_user)
        db.session.commit()
        print("✅ Nettoyage effectué (utilisateur test supprimé).")
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ ÉCHEC de l'inscription simulée : {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

print("\n--- Fin du diagnostic ---")
