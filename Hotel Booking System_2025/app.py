from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ================== DATABASE CONFIG ==================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hotel_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ================== MODELS ==================
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    mobile = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    location = db.Column(db.String(50), nullable=True)
    bookings = db.relationship('Booking', backref='user', lazy=True)
    cart_items = db.relationship('Cart', backref='user', lazy=True)


class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    photo = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(50), nullable=False)
    room_type = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Float, nullable=False)
    discount = db.Column(db.Float, default=0)
    stars = db.Column(db.Integer, default=0)
    bookings = db.relationship('Booking', backref='room', lazy=True)
    cart_items = db.relationship('Cart', backref='room', lazy=True)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Pending')


class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)


# ================== INITIALIZE DB ==================
with app.app_context():
    db.create_all()
    if not Admin.query.filter_by(username="admin").first():
        admin = Admin(username="admin", password="123")
        db.session.add(admin)
        db.session.commit()


# ================== ROUTES ==================
@app.route('/')
def index():
    rooms = Room.query.all()
    return render_template('index.html', rooms=rooms)


# -------- SEARCH ROOMS (By Location & Type only) --------
@app.route('/search_rooms', methods=['POST'])
def search_rooms():
    location = request.form.get('location')
    room_type = request.form.get('room_type')

    query = Room.query
    if location:
        query = query.filter_by(location=location)
    if room_type:
        query = query.filter_by(room_type=room_type)

    available_rooms = query.all()

    if not available_rooms:
        flash("No rooms available for the selected criteria!", "warning")

    return render_template(
        'search_results.html',
        rooms=available_rooms,
        location=location,
        room_type=room_type
    )


# -------- Admin Login --------
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        admin = Admin.query.filter_by(username=username, password=password).first()
        if admin:
            session['admin'] = admin.username
            return redirect(url_for('admin_dashboard'))
        flash("Invalid Admin Credentials", "danger")
    return render_template('admin_login.html')


@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    rooms = Room.query.all()
    return render_template('admin_dashboard.html', rooms=rooms)


@app.route('/admin/add-room', methods=['GET', 'POST'])
def add_room():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        room = Room(
            photo=request.form['photo'],
            location=request.form['location'],
            room_type=request.form['room_type'],
            price=float(request.form['price']),
            discount=float(request.form['discount']),
            stars=int(request.form['stars'])
        )
        db.session.add(room)
        db.session.commit()
        flash("Room Added Successfully!", "success")
        return redirect(url_for('admin_dashboard'))
    return render_template('add_room.html')


@app.route('/admin/edit-room/<int:room_id>', methods=['GET', 'POST'])
def edit_room(room_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    room = Room.query.get_or_404(room_id)
    if request.method == 'POST':
        room.photo = request.form['photo']
        room.location = request.form['location']
        room.room_type = request.form['room_type']
        room.price = float(request.form['price'])
        room.discount = float(request.form['discount'])
        room.stars = int(request.form['stars'])
        db.session.commit()
        flash("Room Updated Successfully!", "info")
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_room.html', room=room)


@app.route('/admin/delete-room/<int:room_id>')
def delete_room(room_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash("Room Deleted!", "warning")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/bookings')
def view_bookings():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    bookings = Booking.query.all()
    return render_template('view_bookings.html', bookings=bookings)


@app.route('/admin/manage-users')
def manage_users():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    users = User.query.all()
    return render_template('manage_users.html', users=users)


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    flash("Admin Logged Out", "info")
    return redirect(url_for('admin_login'))


# -------- User Registration --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        mobile = request.form['mobile']
        email = request.form['email']
        password = request.form['password']
        location = request.form['location']

        if User.query.filter_by(email=email).first():
            flash("Email already exists!", "danger")
            return redirect(url_for('register'))

        user = User(username=username, mobile=mobile, email=email, password=password, location=location)
        db.session.add(user)
        db.session.commit()
        flash("Registration Successful! Please Login.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')


# -------- User Login --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user'] = user.username
            session['user_id'] = user.id
            flash("Login Successful!", "success")
            return redirect(url_for('user_dashboard', section='home'))
        flash("Invalid Login Credentials!", "danger")
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('user_id', None)
    flash("Logged Out Successfully!", "info")
    return redirect(url_for('index'))


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        user = User.query.filter_by(email=email).first()
        if user:
            return f"Your password is: {user.password}"
        flash("Email not found!", "danger")
    return render_template('forgot_password.html')


# -------- USER DASHBOARD --------
@app.route('/user/dashboard', defaults={'section': 'home'})
@app.route('/user/dashboard/<section>')
def user_dashboard(section):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = User.query.get(session['user_id'])
    rooms = Room.query.all()
    cart_items = Cart.query.filter_by(user_id=user.id).all()
    bookings = Booking.query.filter_by(user_id=user.id).all()

    return render_template(
        'user_dashboard.html',
        user=user,
        section=section,
        rooms=rooms,
        cart_items=cart_items,
        bookings=bookings
    )

# -------- Add to Cart --------
@app.route('/add-to-cart/<int:room_id>', methods=['POST'])
def add_to_cart(room_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    existing = Cart.query.filter_by(user_id=session['user_id'], room_id=room_id).first()
    if existing:
        existing.quantity += 1
    else:
        cart_item = Cart(user_id=session['user_id'], room_id=room_id, quantity=1)
        db.session.add(cart_item)
    db.session.commit()
    flash("Room added to cart!", "success")
    return redirect(url_for('user_dashboard', section='cart'))

# -------- Book Room --------
@app.route('/book-room/<int:room_id>', methods=['POST'])
def book_room(room_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    booking = Booking(
        user_id=session['user_id'],
        room_id=room_id,
        start_date=datetime.now().date(),
        end_date=datetime.now().date(),
        status='Confirmed'
    )
    db.session.add(booking)
    db.session.commit()
    flash("Room Booked Successfully!", "success")
    return redirect(url_for('user_dashboard', section='bookings'))


# ================== RUN APP ==================
if __name__ == '__main__':
    app.run(debug=True)
