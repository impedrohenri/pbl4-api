from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware  
from sqlalchemy.orm import Session

from app.database import Base, engine, SessionLocal
from app.models import Order
from app.schemas import OrderCreate, OrderResponse
from app.config import INSTANCE_NAME

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Fault Tolerant Ecommerce API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # URL do seu frontend Next.js
    allow_credentials=False,
    allow_methods=["*"],  # Permite todos os métodos (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Permite todos os headers
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {
        "message": "Ecommerce API",
        "instance": INSTANCE_NAME
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "instance": INSTANCE_NAME
    }


@app.post("/orders", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db)
):
    new_order = Order(
        customer_name=order.customer_name,
        product_name=order.product_name,
        quantity=order.quantity,
        total_price=order.total_price
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    print(
        f"[ORDER CREATED] "
        f"instance={INSTANCE_NAME} "
        f"id={new_order.id}"
    )

    return new_order


@app.get("/orders")
def list_orders(
    db: Session = Depends(get_db)
):
    return db.query(Order).all()


@app.get("/orders/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order