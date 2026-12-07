
from app import db, login_manager
from flask_login import UserMixin
import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint, Numeric
from datetime import datetime, timezone
from decimal import Decimal
import uuid


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)



@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reservations = db.relationship('Reservation', back_populates='user', lazy=True)


class Room(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(20), unique=True, nullable=False)
    room_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(Numeric(10, 2), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    bed_type = db.Column(db.String(50))
    facilities = db.Column(db.Text)
    image = db.Column(db.String(255))
    status = db.Column(db.String(20), default='Available', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reservations = db.relationship('Reservation', back_populates='room', lazy=True)

    __table_args__ = (
        CheckConstraint('price >= 0', name='valid_room_price'),
        CheckConstraint('capacity > 0', name='valid_room_capacity')
    )


class Reservation(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    booking_reference = db.Column(db.String(30), unique=True, nullable=False, default=lambda: f"HTL-{uuid.uuid4().hex[:10].upper()}")
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    number_of_guests = db.Column(db.Integer, nullable=False, default=1)
    total_amount = db.Column(Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='Pending', nullable=False)
    special_request = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='reservations')
    room = db.relationship('Room', back_populates='reservations')

    __table_args__ = (
        CheckConstraint('check_out > check_in', name='valid_reservation_dates'),
        CheckConstraint('number_of_guests > 0', name='valid_number_of_guests'),
        CheckConstraint('total_amount >= 0', name='valid_reservation_amount')
    )


class LogReservation(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservation.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False) # e.g., 'Created', 'Modified', 'Cancelled'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    reservation = db.relationship('Reservation', backref=db.backref('logs', lazy=True))




def add_new_room(
    room_number,
    room_type,
    price,
    capacity,
    description=None,
    bed_type=None,
    facilities=None,
    image=None,
    status="Available",
):
    existing_room = Room.query.filter_by(room_number=str(room_number)).first()
    if existing_room:
        return existing_room, f"Room {room_number} already exists."

    new_room = Room(
        room_number=str(room_number),
        room_type=room_type,
        description=description,
        price=Decimal(str(price)),
        capacity=int(capacity),
        bed_type=bed_type,
        facilities=facilities,
        image=image,
        status=status,
        created_at=utc_now(),
    )

    try:
        db.session.add(new_room)
        db.session.commit()
        return new_room, "Room added successfully!"
    except Exception as e:
        db.session.rollback()
        return None, f"Error adding room: {str(e)}"



def seed_initial_rooms():
    rooms_data = [
        ("101", "Standard", 25000, 2, "Comfortable standard room with a double bed, air conditioning, television, private bathroom and complimentary Wi-Fi.", "Double", "Air Conditioning, Television, Free Wi-Fi, Private Bathroom", "Standard.jpg", "Available"),
        ("102", "Standard", 25000, 2, "Well-furnished standard room with a queen-size bed, television, air conditioning and hot water facilities.", "Queen", "Air Conditioning, Television, Free Wi-Fi, Hot Water, Wardrobe", "Standard.jpg", "Available"),
        ("103", "Superior", 40000, 2, "Elegant superior room featuring a queen-size bed, refrigerator, television and modern bathroom facilities.", "Queen", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Private Bathroom", "Superior.jpg", "Maintenance"),
        ("201", "Deluxe", 45000, 2, "Spacious deluxe room with a king-size bed, complimentary breakfast, air conditioning and premium entertainment facilities.", "King", "Air Conditioning, Television, Free Wi-Fi, Breakfast Included, Private Bathroom", "Deluxe.jpg", "Available"),
        ("202", "Deluxe", 50000, 2, "Premium deluxe room with a king-size bed, private balcony, refrigerator and contemporary interior design.", "King", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Balcony, Wardrobe", "Deluxe.jpg", "Available"),
        ("301", "Executive", 75000, 3, "Executive room designed for business and leisure travellers with a king-size bed, work desk and room service.", "King", "Air Conditioning, Television, Free Wi-Fi, Work Desk, Room Service, Private Bathroom", "Executive.jpg", "Available"),
        ("302", "Executive", 80000, 3, "Luxury executive accommodation with a king-size bed, refrigerator, dedicated workspace and premium room services.", "King", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Work Desk, Room Service", "Executive.jpg", "Available"),
        ("401", "Suite", 120000, 4, "Luxury suite featuring a king-size bed, spacious living area, private balcony, refrigerator and complimentary breakfast.", "King", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Balcony, Breakfast Included, Room Service", "Suite.jpg", "Available"),
        ("501", "Family", 90000, 5, "Spacious family room with twin beds, refrigerator, private bathroom and entertainment facilities for family accommodation.", "Twin", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Room Service, Private Bathroom", "Family.jpg", "Available"),
        ("601", "Presidential", 200000, 6, "Exclusive presidential accommodation with luxurious furnishings, king-size bed, private balcony, refrigerator and premium room services.", "King", "Air Conditioning, Television, Free Wi-Fi, Refrigerator, Balcony, Breakfast Included, Room Service, Work Desk", "Presidential.jpg", "Available"),
    ]

    for number, r_type, price, cap, desc, bed, fac, img, status in rooms_data:
        add_new_room(
            room_number=number,
            room_type=r_type,
            price=price,
            capacity=cap,
            description=desc,
            bed_type=bed,
            facilities=fac,
            image=img,
            status=status,
        )


