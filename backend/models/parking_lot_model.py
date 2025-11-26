from sqlalchemy import Column, Integer, String, Float
from .base import Base

class ParkingLot(Base):
    __tablename__ = 'parking_lots'
    
    id = Column(Integer, primary_key=True, index=True)
    prime_location_name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    address = Column(String(255), nullable=False)
    pin_code = Column(String(10), nullable=False)
    number_of_spots = Column(Integer, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'prime_location_name': self.prime_location_name,
            'price': self.price,
            'address': self.address,
            'pin_code': self.pin_code,
            'number_of_spots': self.number_of_spots
        }
