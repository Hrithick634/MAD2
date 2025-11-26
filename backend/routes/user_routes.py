from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import get_db, close_db, ParkingLot, ParkingSpot, Reservation
from datetime import datetime
from cache import get_cache, set_cache, clear_cache_pattern
from sqlalchemy.orm import joinedload

user_bp = Blueprint('user', __name__, url_prefix='/api/user')

@user_bp.route('/parking-lots', methods=['GET'])
@jwt_required()
def get_parking_lots():
    cache_key = 'parking_lots:all'
    cached_data = get_cache(cache_key)
    
    if cached_data:
        return jsonify(cached_data), 200
    
    db = get_db()
    try:
        lots = db.query(ParkingLot).all()
        lots_data = []
        
        for lot in lots:
            available_spots = db.query(ParkingSpot).filter(
                ParkingSpot.lot_id == lot.id,
                ParkingSpot.status == 'A'
            ).count()
            
            lot_dict = lot.to_dict()
            lot_dict['available_spots'] = available_spots
            lots_data.append(lot_dict)
        
        set_cache(cache_key, lots_data)
        return jsonify(lots_data), 200
    finally:
        close_db(db)

@user_bp.route('/book-spot', methods=['POST'])
@jwt_required()
def book_spot():
    data = request.get_json()
    current_user_id = get_jwt_identity()
    
    if not data or 'lot_id' not in data:
        return jsonify({'error': 'Lot ID required'}), 400
    
    db = get_db()
    try:
        active_reservation = db.query(Reservation).join(ParkingSpot).filter(
            Reservation.user_id == current_user_id,
            Reservation.leaving_timestamp.is_(None)
        ).first()
        
        if active_reservation:
            return jsonify({'error': 'You already have an active reservation'}), 400
        
        available_spot = db.query(ParkingSpot).filter(
            ParkingSpot.lot_id == data['lot_id'],
            ParkingSpot.status == 'A'
        ).first()
        
        if not available_spot:
            return jsonify({'error': 'No available spots in this lot'}), 404
        
        lot = db.query(ParkingLot).filter(ParkingLot.id == data['lot_id']).first()
        
        available_spot.status = 'O'
        
        new_reservation = Reservation(
            user_id=current_user_id,
            spot_id=available_spot.id,
            parking_timestamp=datetime.utcnow()
        )
        
        db.add(new_reservation)
        db.commit()
        db.refresh(new_reservation)
        
        clear_cache_pattern('parking_lots:*')
        clear_cache_pattern('spots:*')
        
        return jsonify({
            'message': 'Spot booked successfully',
            'reservation': new_reservation.to_dict(),
            'spot': available_spot.to_dict(),
            'lot_name': lot.prime_location_name
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        close_db(db)

@user_bp.route('/release-spot/<int:reservation_id>', methods=['PUT'])
@jwt_required()
def release_spot(reservation_id):
    current_user_id = get_jwt_identity()
    
    db = get_db()
    try:
        reservation = db.query(Reservation).filter(
            Reservation.id == reservation_id,
            Reservation.user_id == current_user_id
        ).first()
        
        if not reservation:
            return jsonify({'error': 'Reservation not found'}), 404
        
        if reservation.leaving_timestamp:
            return jsonify({'error': 'Spot already released'}), 400
        
        spot = db.query(ParkingSpot).filter(ParkingSpot.id == reservation.spot_id).first()
        lot = db.query(ParkingLot).filter(ParkingLot.id == spot.lot_id).first()
        
        reservation.leaving_timestamp = datetime.utcnow()
        
        duration_hours = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds() / 3600
        reservation.parking_cost = round(duration_hours * lot.price, 2)
        
        spot.status = 'A'
        
        db.commit()
        
        clear_cache_pattern('parking_lots:*')
        clear_cache_pattern('spots:*')
        
        return jsonify({
            'message': 'Spot released successfully',
            'reservation': reservation.to_dict(),
            'cost': reservation.parking_cost
        }), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        close_db(db)

@user_bp.route('/reservations', methods=['GET'])
@jwt_required()
def get_reservations():
    current_user_id = get_jwt_identity()
    
    db = get_db()
    try:
        reservations = db.query(Reservation).filter(
            Reservation.user_id == current_user_id
        ).order_by(Reservation.parking_timestamp.desc()).all()
        
        reservations_data = []
        for reservation in reservations:
            spot = db.query(ParkingSpot).filter(ParkingSpot.id == reservation.spot_id).first()
            lot = db.query(ParkingLot).filter(ParkingLot.id == spot.lot_id).first()
            
            res_dict = reservation.to_dict()
            res_dict['lot_name'] = lot.prime_location_name
            res_dict['lot_address'] = lot.address
            res_dict['spot_id'] = spot.id
            reservations_data.append(res_dict)
        
        return jsonify(reservations_data), 200
    finally:
        close_db(db)

@user_bp.route('/active-reservation', methods=['GET'])
@jwt_required()
def get_active_reservation():
    current_user_id = get_jwt_identity()
    
    db = get_db()
    try:
        reservation = db.query(Reservation).filter(
            Reservation.user_id == current_user_id,
            Reservation.leaving_timestamp.is_(None)
        ).first()
        
        if not reservation:
            return jsonify({'message': 'No active reservation'}), 404
        
        spot = db.query(ParkingSpot).filter(ParkingSpot.id == reservation.spot_id).first()
        lot = db.query(ParkingLot).filter(ParkingLot.id == spot.lot_id).first()
        
        res_dict = reservation.to_dict()
        res_dict['lot_name'] = lot.prime_location_name
        res_dict['lot_address'] = lot.address
        res_dict['spot_id'] = spot.id
        
        return jsonify(res_dict), 200
    finally:
        close_db(db)
