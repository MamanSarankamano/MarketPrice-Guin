from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app import db

class User(UserMixin, db.Model):
    """Modèle utilisateur avec authentification"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # user, contributor, admin, ong
    reputation = db.Column(db.Integer, default=0)  # Score de réputation pour validation communautaire
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relations
    price_entries = db.relationship('PriceEntry', backref='contributor', lazy=True)
    
    def set_password(self, password):
        """Hacher et définir le mot de passe"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Vérifier le mot de passe"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Marche(db.Model):
    """Modèle pour les marchés guinéens"""
    __tablename__ = 'marches'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    ville = db.Column(db.String(100), nullable=False)
    region = db.Column(db.String(100), nullable=False)
    type_marche = db.Column(db.String(50))  # urbain, rural, hebdomadaire
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    price_entries = db.relationship('PriceEntry', backref='marche', lazy=True)
    
    def __repr__(self):
        return f'<Marche {self.nom} - {self.ville}>'


class Produit(db.Model):
    """Modèle pour les produits alimentaires"""
    __tablename__ = 'produits'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    categorie = db.Column(db.String(50), nullable=False)  # riz, huile, légumes, etc.
    unite = db.Column(db.String(20), nullable=False)  # kg, litre, sac, etc.
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    price_entries = db.relationship('PriceEntry', backref='produit', lazy=True)
    
    def __repr__(self):
        return f'<Produit {self.nom}>'


class PriceEntry(db.Model):
    """Modèle pour les entrées de prix"""
    __tablename__ = 'price_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    produit_id = db.Column(db.Integer, db.ForeignKey('produits.id'), nullable=False)
    marche_id = db.Column(db.Integer, db.ForeignKey('marches.id'), nullable=False)
    prix = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    source = db.Column(db.String(50), default='manual')  # manual, scraper, api
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    is_validated = db.Column(db.Boolean, default=False)
    validation_count = db.Column(db.Integer, default=0)  # Nombre de validations communautaires
    notes = db.Column(db.Text)  # Notes additionnelles
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_price_entries_prod_marche_date', 'produit_id', 'marche_id', 'date'),
        db.Index('idx_price_entries_validated', 'is_validated'),
    )
    
    def __repr__(self):
        return f'<PriceEntry {self.produit.nom} - {self.marche.nom} - {self.prix}>'


class PriceAlert(db.Model):
    """Modèle pour les alertes de variation de prix"""
    __tablename__ = 'price_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    produit_id = db.Column(db.Integer, db.ForeignKey('produits.id'), nullable=False)
    marche_id = db.Column(db.Integer, db.ForeignKey('marches.id'), nullable=True)  # None = tous les marchés
    seuil_variation = db.Column(db.Float, nullable=False)  # Pourcentage de variation
    type_alerte = db.Column(db.String(20), nullable=False)  # hausse, baisse, les_deux
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    user = db.relationship('User', backref='alerts')
    produit = db.relationship('Produit', backref='alerts')
    marche = db.relationship('Marche', backref='alerts')
    
    def __repr__(self):
        return f'<PriceAlert {self.user.username} - {self.produit.nom}>'

