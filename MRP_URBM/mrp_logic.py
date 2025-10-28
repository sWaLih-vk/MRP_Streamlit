from database import SessionLocal, engine
from model import Base, Belt, RawMaterial, BOM, Order, PurchaseOrder
from datetime import date, timedelta
import pandas as pd

# Ensure tables exist
Base.metadata.create_all(bind=engine)

def generate_weekly_mrp(start_date: date, end_date: date):
    session = SessionLocal()
    orders = session.query(Order).filter(Order.order_date >= start_date, Order.order_date <= end_date).all()
    if not orders:
        session.close()
        return pd.DataFrame(), pd.DataFrame()

    belt_totals = {}
    for o in orders:
        belt_totals[o.belt_id] = belt_totals.get(o.belt_id, 0) + o.order_qty

    mrp_rows=[]
    for belt_id,belt_qty in belt_totals.items():
        belt = session.query(Belt).get(belt_id)
        bom_items = session.query(BOM).filter_by(belt_id=belt_id).all()
        for bom in bom_items:
            material = session.query(RawMaterial).get(bom.material_id)
            required_qty = float(belt_qty)*float(bom.qty_per_belt) 

            incoming_po_qty = session.query(PurchaseOrder).filter(
                PurchaseOrder.material_id ==  material.material_id,
                PurchaseOrder.expected_delivery <= end_date,
                PurchaseOrder.status == "Pending"
            ).with_entities(PurchaseOrder.qty_ordered).all()
            incoming_qty = float(sum([p[0] for p in incoming_po_qty])) if incoming_po_qty else 0.0

            effective_stock = float(material.current_stock or 0.0) + incoming_qty
            shortage = max(required_qty-effective_stock,0.0)

            created_po_id = None
            if shortage>0:
                po = PurchaseOrder(
                    material_id = material.material_id,
                    po_date = date.today(),
                    qty_ordered = shortage,
                    expected_delivery = date.today() + timedelta(days=30),
                    status = 'Pending')
                session.add(po)
                session.flush()
                created_po_id = po.po_id

            mrp_rows.append({
                "week_start" : start_date,
                "week_end" : end_date,
                "belt_id" : belt.belt_id,
                "belt_name" : belt.belt_name,
                "material_id" : material.material_id,
                "material_name" : material.material_name,
                "required_qty" : required_qty,
                "current_stock" : float(material.current_stock or 0.0),
                "incoming_qty" : incoming_qty,
                "shortage" : shortage,
                "created_po_id" : created_po_id
            })    
    session.commit()
    session.close()

    detail_df = pd.DataFrame(mrp_rows)
    agg_df = detail_df.groupby(["material_id","material_name"]).agg({
        "required_qty" : "sum" , "current_stock" : "sum" , "incoming_qty":"sum" , "shortage" : "sum"
    }).reset_index()

    return detail_df,agg_df

def export_weekly_mrp_to_excel(detail_df,agg_df,filename = "weekly_mrp_report.xlsx"):
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        detail_df.to_excel (writer, index = False, sheet_name = "Detail")
        agg_df.to_excel (writer, index = False , sheet_name = "Aggregated")
    return filename

def get_purchase_orders():
    session = SessionLocal()
    pos = session.query(PurchaseOrder).all()
    session.close()
    if not pos:
        return None
    
    rows = []
    for p in pos:
        rows.append({
            "po_id" : p.po_id,
            "material_id" : p.material_id,
            "po_date" : p.po_date,
            "qty_ordered" : float(p.qty_ordered),
            "expected_delivery" : p.expected_delivery,
            "status" : p.status    
        })
        session.close()
        return pd.DataFrame(rows)                