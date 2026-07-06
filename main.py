from fastapi import FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from model import Base, InventoryModel
from schema import InventoryCreate, InventoryResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post(
    "/inventories",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_inventory(inventory: InventoryCreate):

    db: Session = SessionLocal()

    try:

        existing_inventory = (
            db.query(InventoryModel)
            .filter(InventoryModel.warehouse_code == inventory.warehouse_code)
            .first()
        )

        if existing_inventory:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng",
            )

        new_inventory = InventoryModel(
            warehouse_code=inventory.warehouse_code, location=inventory.location
        )

        db.add(new_inventory)

        db.commit()

        db.refresh(new_inventory)

        return new_inventory

    finally:
        db.close()