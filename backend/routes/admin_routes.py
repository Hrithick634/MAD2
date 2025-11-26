from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import get_db, close_db, User, ParkingLot, ParkingSpot, Reservation
from utils import admin_required
from cache import set_cache, delete_cache, clear_cache_pattern

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/parking-lots', methods=['GET'])
@jwt_required()
@admin_required
def get_all_parking_lots():
    db = get_db()
    try:
        lots = db.query(ParkingLot).all()
        return jsonify([lot.to_dict() for lot in lots]), 200
    finally:
        close_db(db)

@admin_bp.route('/parking-lots', methods=['POST'])
@jwt_required()
@admin_required
def create_parking_lot():
    data = request.get_json()
    
    required_fields = ['prime_location_name', 'price', 'address', 'pin_code', 'number_of_spots']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    db = get_db()
    try:
        new_lot = ParkingLot(
            prime_location_name=data['prime_location_name'],
            price=float(data['price']),
            address=data['address'],
            pin_code=data['pin_code'],
            number_of_spots=int(data['number_of_spots'])
        )
        
        db.add(new_lot)
        db.commit()
        db.refresh(new_lot)
        
        for i in range(new_lot.number_of_spots):
            spot = ParkingSpot(lot_id=new_lot.id, status='A')
            db.add(spot)
        
        db.commit()
        
        clear_cache_pattern('parking_lots:*')
        clear_cache_pattern('spots:*')
        
        return jsonify({
            'message': 'Parking lot created successfully',
            'lot': new_lot.to_dict()
        }), 201
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        close_db(db)

@admin_bp.route('/parking-lots/<int:lot_id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_parking_lot(lot_id):
    data = request.get_json()
    
    db = get_db()
    try:
        lot = db.query(ParkingLot).filter(ParkingLot.id == lot_id).first()
        if not lot:
            return jsonify({'error': 'Parking lot not found'}), 404
        
        if 'prime_location_name' in data:
            lot.prime_location_name = data['prime_location_name']
        if 'price' in data:
            lot.price = float(data['price'])
        if 'address' in data:
            lot.address = data['address']
        if 'pin_code' in data:
            lot.pin_code = data['pin_code']
        if 'number_of_spots' in data:
            new_spots = int(data['number_of_spots'])
            current_spots = db.query(ParkingSpot).filter(ParkingSpot.lot_id == lot_id).count()
            
            if new_spots > current_spots:
                for i in range(new_spots - current_spots):
                    spot = ParkingSpot(lot_id=lot_id, status='A')
                    db.add(spot)
            elif new_spots < current_spots:
                spots_to_remove = db.query(ParkingSpot).filter(
                    ParkingSpot.lot_id == lot_id,
                    ParkingSpot.status == 'A'
                ).limit(current_spots - new_spots).all()
                
                for spot in spots_to_remove:
                    db.delete(spot)
            
            lot.number_of_spots = new_spots
        
        db.commit()
        
        clear_cache_pattern('parking_lots:*')
        clear_cache_pattern('spots:*')
        
        return jsonify({
            'message': 'Parking lot updated successfully',
            'lot': lot.to_dict()
        }), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        close_db(db)

@admin_bp.route('/parking-lots/<int:lot_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_parking_lot(lot_id):
    db = get_db()
    try:
        lot = db.query(ParkingLot).filter(ParkingLot.id == lot_id).first()
        if not lot:
            return jsonify({'error': 'Parking lot not found'}), 404
        
        occupied_spots = db.query(ParkingSpot).filter(
            ParkingSpot.lot_id == lot_id,
            ParkingSpot.status == 'O'
        ).count()
        
        if occupied_spots > 0:
            return jsonify({'error': 'Cannot delete parking lot with occupied spots'}), 400
        
        db.query(ParkingSpot).filter(ParkingSpot.lot_id == lot_id).delete()
        db.delete(lot)
        db.commit()
        
        clear_cache_pattern('parking_lots:*')
        clear_cache_pattern('spots:*')
        
        return jsonify({'message': 'Parking lot deleted successfully'}), 200
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        close_db(db)

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    db = get_db()
    try:
        users = db.query(User).all()
        return jsonify([user.to_dict() for user in users]), 200
    finally:
        close_db(db)

@admin_bp.route('/parking-spots', methods=['GET'])
@jwt_required()
@admin_required
def get_all_parking_spots():
    db = get_db()
    try:
        spots = db.query(ParkingSpot).all()
        return jsonify([spot.to_dict() for spot in spots]), 200
    finally:
        close_db(db)

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required
def get_stats():
    db = get_db()
    try:
        total_lots = db.query(ParkingLot).count()
        total_spots = db.query(ParkingSpot).count()
        occupied_spots = db.query(ParkingSpot).filter(ParkingSpot.status == 'O').count()
        available_spots = db.query(ParkingSpot).filter(ParkingSpot.status == 'A').count()
        total_users = db.query(User).filter(User.role == 'user').count()
        total_reservations = db.query(Reservation).count()
        
        return jsonify({
            'total_lots': total_lots,
            'total_spots': total_spots,
            'occupied_spots': occupied_spots,
            'available_spots': available_spots,
            'total_users': total_users,
            'total_reservations': total_reservations
        }), 200
    finally:
        close_db(db)
