from sqlalchemy import Column, Integer, String, DECIMAL, Date, Enum, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Belt(Base):
    __tablename__ = "belts"
    belt_id = Column(Integer, primary_key=True)
    belt_name = Column(String(100))

class RawMaterial(Base):
    __tablename__ = "raw_materials"
    material_id = Column(Integer, primary_key=True)
    material_name = Column(String(100))
    current_stock = Column(DECIMAL(10,2))
    unit_price = Column(DECIMAL(10,2))

class BOM(Base):
    __tablename__ = "bom"
    bom_id = Column(Integer, primary_key=True)
    belt_id = Column(Integer, ForeignKey("belts.belt_id"))
    material_id = Column(Integer, ForeignKey("raw_materials.material_id"))
    qty_per_belt = Column(DECIMAL(10,2))

class Order(Base):
    __tablename__ = "orders"
    order_id = Column(Integer, primary_key=True)
    belt_id = Column(Integer, ForeignKey("belts.belt_id"))
    order_qty = Column(Integer)
    order_date = Column(Date)

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    po_id = Column(Integer, primary_key=True)
    material_id = Column(Integer, ForeignKey("raw_materials.material_id"))
    po_date = Column(Date)
    qty_ordered = Column(DECIMAL(10,2))
    expected_delivery = Column(Date)
    status = Column(Enum('Pending','Received'), default='Pending')
