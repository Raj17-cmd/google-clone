# app/models.py
from . import db
from passlib.hash import pbkdf2_sha256

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    pbkdf2_sha256_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.pbkdf2_sha256_hash = pbkdf2_sha256.hash(password)

    def check_password(self, password):
        return pbkdf2_sha256.verify(password, self.pbkdf2_sha256_hash)

    # These 4 methods must be added or the login will fail
    def is_active(self):
        return True

    def is_authenticated(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)        #  STRING RETURN IS NECESSARY