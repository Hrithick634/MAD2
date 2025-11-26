from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Reservation(Base):
    __tablename__ = 'reservations'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    spot_id = Column(Integer, ForeignKey('parking_spots.id'), nullable=False)
    parking_timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    leaving_timestamp = Column(DateTime, nullable=True)
    parking_cost = Column(Float, nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'spot_id': self.spot_id,
            'parking_timestamp': self.parking_timestamp.isoformat() if self.parking_timestamp is not None else None,
            'leaving_timestamp': self.leaving_timestamp.isoformat() if self.leaving_timestamp is not None else None,
            'parking_cost': self.parking_cost
        }
