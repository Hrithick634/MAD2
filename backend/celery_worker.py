from celery import Celery
from config import Config
import os

celery_app = Celery(
    'parking_app',
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

@celery_app.task(name='export_user_reservations')
def export_user_reservations(user_id):
    from models import get_db, close_db, Reservation, ParkingSpot, ParkingLot, User
    import csv
    from datetime import datetime
    
    db = get_db()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {'error': 'User not found'}
        
        reservations = db.query(Reservation).filter(
            Reservation.user_id == user_id
        ).order_by(Reservation.parking_timestamp.desc()).all()
        
        os.makedirs(Config.EXPORT_DIR, exist_ok=True)
        
        filename = f"user_{user_id}_reservations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(Config.EXPORT_DIR, filename)
        
        with open(filepath, 'w', newline='') as csvfile:
            fieldnames = ['Reservation ID', 'Lot Name', 'Address', 'Spot ID', 
                         'Parking Time', 'Leaving Time', 'Cost']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for reservation in reservations:
                spot = db.query(ParkingSpot).filter(ParkingSpot.id == reservation.spot_id).first()
                lot = db.query(ParkingLot).filter(ParkingLot.id == spot.lot_id).first()
                
                writer.writerow({
                    'Reservation ID': reservation.id,
                    'Lot Name': lot.prime_location_name,
                    'Address': lot.address,
                    'Spot ID': spot.id,
                    'Parking Time': reservation.parking_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.parking_timestamp else '',
                    'Leaving Time': reservation.leaving_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.leaving_timestamp else 'Active',
                    'Cost': f"${reservation.parking_cost:.2f}" if reservation.parking_cost else 'N/A'
                })
        
        print(f"CSV export completed: {filepath}")
        return {
            'message': 'Export completed successfully',
            'filename': filename,
            'filepath': filepath,
            'total_records': len(reservations)
        }
    except Exception as e:
        print(f"Error exporting reservations: {str(e)}")
        return {'error': str(e)}
    finally:
        close_db(db)

@celery_app.task(name='send_daily_reminder')
def send_daily_reminder():
    from models import get_db, close_db, Reservation, User
    
    db = get_db()
    try:
        active_reservations = db.query(Reservation).filter(
            Reservation.leaving_timestamp.is_(None)
        ).all()
        
        for reservation in active_reservations:
            user = db.query(User).filter(User.id == reservation.user_id).first()
            print(f"[REMINDER] User {user.username} ({user.email}): You have an active parking reservation (ID: {reservation.id})")
        
        return {'message': f'Sent reminders to {len(active_reservations)} users'}
    except Exception as e:
        print(f"Error sending reminders: {str(e)}")
        return {'error': str(e)}
    finally:
        close_db(db)

@celery_app.task(name='generate_monthly_report')
def generate_monthly_report():
    from models import get_db, close_db, Reservation, User
    from datetime import datetime, timedelta
    
    db = get_db()
    try:
        now = datetime.utcnow()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        reservations = db.query(Reservation).filter(
            Reservation.parking_timestamp >= month_start
        ).all()
        
        total_revenue = sum([r.parking_cost for r in reservations if r.parking_cost])
        
        html_report = f"""
        <html>
        <head><title>Monthly Parking Report</title></head>
        <body>
            <h1>Monthly Parking Report</h1>
            <p>Period: {month_start.strftime('%Y-%m')}</p>
            <p>Total Reservations: {len(reservations)}</p>
            <p>Total Revenue: ${total_revenue:.2f}</p>
        </body>
        </html>
        """
        
        print(f"[MONTHLY REPORT] Generated for {month_start.strftime('%Y-%m')}")
        print(html_report)
        
        return {
            'message': 'Monthly report generated',
            'period': month_start.strftime('%Y-%m'),
            'total_reservations': len(reservations),
            'total_revenue': total_revenue
        }
    except Exception as e:
        print(f"Error generating report: {str(e)}")
        return {'error': str(e)}
    finally:
        close_db(db)
