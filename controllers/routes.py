from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from datetime import datetime, timedelta
from flask_login import login_user, logout_user, login_required, current_user
from . import db
from .models import User, ParkingLot, ParkingSpot, Reservation, SpotStatus
from .forms import LoginForm, RegisterForm, AddLotForm, BookSpotForm
from werkzeug.security import generate_password_hash, check_password_hash


#------Ye admin direct login ke liye email and password he -----------
ADMIN_EMAIL = "admin420@gmail.com"
ADMIN_PASSWORD = "raju5944"


main = Blueprint('main', __name__)

@main.route('/')
def home():
    return render_template('home.html')

# -----------isme ragister login and logout he or admin ka direct login bhi he  --------------


@main.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash("Email already registered.", "danger")
            return render_template('register.html', form=form)
        hashed_pw = generate_password_hash(form.password.data)
        new_user = User(
            email=form.email.data,
            password=hashed_pw,
            address=form.address.data,
            pincode=form.pincode.data,
            role='user'
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', form=form)

@main.route('/login', methods=['GET', 'POST'])
def login():
    admin_user = User.query.filter_by(email=ADMIN_EMAIL).first()
    if not admin_user:
        hashed_pw = generate_password_hash(ADMIN_PASSWORD)
        admin_user = User(
            email=ADMIN_EMAIL,
            password=hashed_pw,
            address="Admin Address",
            pincode="000000",
            role="admin"
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created.")

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash(f"Welcome, {user.email}!", "success")

            next_page = request.args.get('next')
            if user.role == "admin":
                return redirect(next_page or url_for('main.admin_dashboard'))
            else:
                return redirect(next_page or url_for('main.user_dashboard'))
        else:
            flash("Invalid email or password.", "danger")

    elif request.method == 'POST':
        flash("Please fill in all required fields correctly.", "danger")

    return render_template('login.html', form=form)


@main.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.home'))


# -------------------------- user page ka isme he sab  --------------------------
@main.route('/user_dashboard')
@login_required
def user_dashboard():
    lots = ParkingLot.query.all()

    lot_data = []
    for lot in lots:
        available_count = sum(1 for spot in lot.spots if spot.status == SpotStatus.AVAILABLE)
        occupied_count = sum(1 for spot in lot.spots if spot.status == SpotStatus.OCCUPIED)

        lot_data.append({
            'lot': lot,
            'available': available_count,
            'occupied': occupied_count
        })
    return render_template('user_dashboard.html', lots=lot_data, current_user=current_user)

# ------------ye spot booking ke liye he ----------------

@main.route('/book_spot/<int:lot_id>', methods=['POST'])
@login_required
def book_spot(lot_id):
    if current_user.role == 'admin':
        flash("Admins cannot book spots.")
        return redirect(url_for('main.user_dashboard'))

    parking_lot = ParkingLot.query.get_or_404(lot_id)
    
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")
    vehicle_number = request.form.get("vehicle_number")

    if not start_time or not end_time:
        flash("Start and end time are required.", "danger")
        return redirect(url_for('main.user_dashboard'))

    start_time = datetime.fromisoformat(start_time)
    end_time = datetime.fromisoformat(end_time)
    duration_hours = (end_time - start_time).total_seconds() / 3600

    if duration_hours <= 0:
        flash("End time must be after start time.", "danger")
        return redirect(url_for('main.user_dashboard'))

    parking_cost = parking_lot.price * duration_hours
    available_spot = next((s for s in parking_lot.spots if s.status == SpotStatus.AVAILABLE), None)
    if not available_spot:
        flash("No available spots.", "danger")
        return redirect(url_for('main.my_bookings'))

    reservation = Reservation(
        user_id=current_user.id,
        spot_id=available_spot.id,
        vehicle_number=vehicle_number,
        parking_timestamp=start_time,
        leaving_timestamp=end_time,
        parking_cost=parking_cost
    )
    available_spot.status = SpotStatus.OCCUPIED
    available_spot.is_occupied = True

    db.session.add(reservation)
    db.session.commit()

    flash("Spot booked successfully!", "success")
    return redirect(url_for('main.user_dashboard'))
    

# ---------------ye booking dekhne ke liye he isme user apni booking dekh sakta he or release karne ke liye bhi he  --------------
@main.route('/my-bookings')
@login_required
def my_bookings():
    if current_user.role == 'admin':
        flash("Not available for admin.", "warning")
        return redirect(url_for('main.home')) 

    bookings = Reservation.query.filter_by(user_id=current_user.id).all()

    return render_template(
        'my_bookings.html',
        bookings=bookings,
        now=datetime.utcnow()
    )



@main.route('/release-booking/<int:booking_id>', methods=['POST'])
@login_required
def release_booking(booking_id):
    booking = Reservation.query.get_or_404(booking_id)

    if booking.user_id != current_user.id:
        flash("Unauthorized access.")
        return redirect(url_for('main.my_bookings'))

    spot = ParkingSpot.query.get(booking.spot_id)
    if spot:
        spot.status = SpotStatus.AVAILABLE
        spot.is_occupied = False

    booking.status = "released"

    db.session.commit()
    flash("Parking spot released successfully!", "success")
    return redirect(url_for('main.my_bookings'))



# ---------------ye admin dashboard he isme admin page ka sab he --------------------------

@main.route('/admin-dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    form = AddLotForm()
    lots = ParkingLot.query.all()
    lot_data = []

    for lot in lots:
        available = sum(1 for spot in lot.spots if not spot.is_occupied)
        occupied = sum(1 for spot in lot.spots if spot.is_occupied)
        lot_data.append({
            'lot': lot,
            'available': available,
            'occupied': occupied
        })
    return render_template('admin/admin_dashboard.html', lots=lot_data, form=form)




# ------------------ye admin dashboard ke ander add new parking lot ke liye he -----------------------


@main.route('/add-lot', methods=['POST'])
@login_required
def add_lot():
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    form = AddLotForm()

    if form.validate_on_submit():
        new_lot = ParkingLot(
            location_name=form.location_name.data,
            address=form.address.data,
            pin_code=form.pin_code.data,
            price=form.price.data,
            max_spots=form.max_spots.data
        )
        db.session.add(new_lot)
        db.session.commit()

        for i in range(new_lot.max_spots):
            spot = ParkingSpot(
                lot_id=new_lot.id,
                is_occupied=False
            )
            db.session.add(spot)

        db.session.commit()
        flash('Lot and spots added successfully!')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Error in {field}: {error}", "danger")

    return redirect(url_for('main.admin_dashboard'))

#------------------ye edit ke liye he -------------

@main.route('/lot/<int:lot_id>/edit', methods=['POST'])
@login_required
def edit_lot(lot_id):
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    lot = ParkingLot.query.get_or_404(lot_id)

    lot.location_name = request.form.get('location_name')
    lot.address = request.form.get('address')
    lot.pin_code = request.form.get('pin_code')
    lot.price = float(request.form.get('price'))

    new_max_spots = int(request.form.get('max_spots'))
    current_spots = lot.spots
    current_count = len(current_spots)

    if new_max_spots > current_count:
        for _ in range(new_max_spots - current_count):
            new_spot = ParkingSpot(
                lot_id=lot.id,
                status=SpotStatus.AVAILABLE,
                is_occupied=False
            )
            db.session.add(new_spot)

    elif new_max_spots < current_count:
        available_spots = [s for s in current_spots if s.status == SpotStatus.AVAILABLE]
        to_remove = current_count - new_max_spots

        if len(available_spots) >= to_remove:
            for spot in available_spots[:to_remove]:
                db.session.delete(spot)
        else:
            flash(f"Cannot reduce to {new_max_spots} spots. Only {len(available_spots)} available to delete.")
            return redirect(url_for('main.admin_dashboard'))

    lot.max_spots = new_max_spots

    db.session.commit()
    flash('Lot and its spots updated successfully!')
    return redirect(url_for('main.admin_dashboard'))

#------------------ye delete ke liye he -------------
    
@main.route('/lot/<int:lot_id>/delete', methods=['POST'])
@login_required
def delete_lot(lot_id):
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    lot = ParkingLot.query.get_or_404(lot_id)

    for spot in lot.spots:
        if spot.status == SpotStatus.OCCUPIED:
            flash("Cannot delete: At least one spot is occupied.")
            return redirect(url_for('main.admin_dashboard')) 

    for spot in lot.spots:
        for reservation in spot.reservations:
            db.session.delete(reservation)
        db.session.delete(spot)

    db.session.delete(lot)
    db.session.commit()

    flash("Lot and its spots deleted successfully.")
    return redirect(url_for('main.admin_dashboard'))  



# ---------------isme click karne pe jitne user ne raister kiya he wo dekh sakte he ------------------------

@main.route('/view_users')
@login_required
def view_users():
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    users = User.query.all()
    return render_template('admin/view_users.html', users=users)

# ---------------isme admin search karne ke liye he -------------

@main.route('/admin_search', methods=['GET'])
@login_required
def admin_search():
    if current_user.role != 'admin':
        flash('Access denied.')
        return redirect(url_for('main.home'))

    location = request.args.get('location', '')
    max_price = request.args.get('max_price', type=float)
    status = request.args.get('status', '')
    pincode = request.args.get('pincode', '')
    user_query = request.args.get('user', '')

    query = ParkingLot.query

    if location:
        query = query.filter(ParkingLot.address.ilike(f"%{location}%"))
    if pincode:
        query = query.filter(ParkingLot.pin_code.ilike(f"%{pincode}%")) 
    if max_price is not None:
        query = query.filter(ParkingLot.price <= max_price)

    results = query.all()

    for lot in results:
        lot.is_available = any(
            spot.status == SpotStatus.AVAILABLE for spot in lot.spots
        )

    if status == 'available':
        results = [lot for lot in results if lot.is_available]
    elif status == 'full':
        results = [lot for lot in results if not lot.is_available]

    if user_query:
        matched_users = User.query.filter(
            (User.username.ilike(f"%{user_query}%")) | (User.id == user_query)
        ).all()
        matched_user_ids = [u.id for u in matched_users]

        results = [
            lot for lot in results if any(
                any(res.user_id in matched_user_ids for res in spot.reservations)
                for spot in lot.spots
            )
        ]

    return render_template('admin/admin_search.html', results=results)

#----------ye admin summary ke liye he isme charts dekh sakte he admin revenue or bhi bohot se stat ke liye -------------

@main.route('/admin_summary')
@login_required
def admin_summary():
    if current_user.role != 'admin':
        flash("Access denied.")
        return redirect(url_for('main.home'))

    lots = ParkingLot.query.all()
    lot_data = []
    total_revenue = 0
    total_available = 0
    total_occupied = 0

    for lot in lots:
        available = sum(1 for spot in lot.spots if spot.status.name == "AVAILABLE")
        occupied = sum(1 for spot in lot.spots if spot.status.name == "OCCUPIED")
        revenue = sum(
            reservation.parking_cost
            for spot in lot.spots
            for reservation in spot.reservations
        )

        total_revenue += revenue
        total_available += available
        total_occupied += occupied

        lot_data.append({
            'lot_name': lot.location_name,
            'available': available,
            'occupied': occupied,
            'revenue': revenue
        })

    return render_template(
        'admin/admin_summary.html',
        lot_data=lot_data,
        total_revenue=total_revenue,
        total_available=total_available,
        total_occupied=total_occupied
    )

#------------------ye user summary ke liye he isme user dekh sakta he unka reservation active an expired -------------

@main.route('/user_summary')
@login_required
def user_summary():
    if current_user.role == 'admin':
        flash("Admins don't have a user summary.")
        return redirect(url_for('main.home'))

    all_reservations = Reservation.query.filter_by(user_id=current_user.id).all()
    total = len(all_reservations)

    now = datetime.utcnow()
    active = sum(
        1 for r in all_reservations
        if r.status == 'active' and r.leaving_timestamp > now
    )
    completed = total - active

    return render_template(
        'user_summary.html',
        total=total,
        active=active,
        completed=completed
    )


# that it this all my routes page 