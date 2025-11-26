from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class ParkingSpot(Base):
    __tablename__ = 'parking_spots'
    
    id = Column(Integer, primary_key=True, index=True)
    lot_id = Column(Integer, ForeignKey('parking_lots.id'), nullable=False)
    status = Column(String(1), nullable=False, default='A')
    
    def to_dict(self):
        return {
            'id': self.id,
            'lot_id': self.lot_id,
            'status': self.status
        }
