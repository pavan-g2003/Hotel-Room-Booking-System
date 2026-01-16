from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# ================== ADMIN MODEL ==================
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)  # Store hashed passwords in production

# ================== USER MODEL ==================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    mobile = db.Column(db.String(20), nullable=True)  # Optional
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    location = db.Column(db.String(50), nullable=True)

    # Relationships
    bookings = db.relationship('Booking', backref='user', lazy=True)
    cart_items = db.relationship('Cart', backref='user', lazy=True)

# ================== ROOM MODEL ==================
class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    photo = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(50), nullable=False)
    room_type = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0)
    stars = db.Column(db.Integer, default=0)

    # Relationships
    bookings = db.relationship('Booking', backref='room', lazy=True)
    cart_items = db.relationship('Cart', backref='room', lazy=True)

# ================== BOOKING MODEL ==================
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    status = db.Column(db.String(20), default='Pending')

# ================== CART MODEL ==================
class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
