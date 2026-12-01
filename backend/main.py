

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import models
from .ai_model import detect_objects
from .auth import router as auth_router

from datetime import datetime, timezone
import shutil
import os
import uuid


# =================================
# APPLICATION CONFIGURATION
# =================================

app = FastAPI(title="Smart Return System")

Base.metadata.create_all(bind=engine)

# Authentication Router
app.include_router(auth_router)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]


# =================================
# HOME API
# =================================

@app.get("/")
def home():
    return {
        "message": "Smart Return System Running"
    }


# =================================
# 1. REGISTER PURCHASE WITH IMAGE
# =================================

@app.post("/purchases")
def create_purchase(
    order_id: str = Form(...),
    product_name: str = Form(...),
    price: float = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    existing = db.query(models.Purchase).filter(
        models.Purchase.order_id == order_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Order ID already exists"
        )

    if price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Price must be greater than zero"
        )

    extension = os.path.splitext(image.filename or "")[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG images are allowed"
        )

    filename = f"{uuid.uuid4()}{extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        purchase = models.Purchase(
            order_id=order_id,
            product_name=product_name,
            price=price,
            product_image=file_path
        )

        db.add(purchase)
        db.commit()
        db.refresh(purchase)

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Unable to register purchase"
        )

    finally:
        image.file.close()

    return {
        "message": "Purchase registered successfully",
        "id": purchase.id,
        "order_id": purchase.order_id,
        "product_name": purchase.product_name,
        "price": purchase.price,
        "product_image": purchase.product_image,
        "purchase_time": purchase.purchase_time
    }


# =================================
# 2. GET ALL PURCHASES
# =================================

@app.get("/purchases")
def get_purchases(
    db: Session = Depends(get_db)
):

    purchases = db.query(models.Purchase).all()

    return [
        {
            "id": p.id,
            "order_id": p.order_id,
            "product_name": p.product_name,
            "price": p.price,
            "product_image": p.product_image,
            "purchase_time": p.purchase_time
        }
        for p in purchases
    ]


# =================================
# 3. SUBMIT RETURN / EXCHANGE
# =================================

@app.post("/returns")
def create_return(
    order_id: str = Form(...),
    reason: str = Form(...),
    description: str = Form(""),
    request_type: str = Form(...),
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    purchase = db.query(models.Purchase).filter(
        models.Purchase.order_id == order_id
    ).first()

    if not purchase:
        raise HTTPException(
            status_code=404,
            detail="Purchase record not found"
        )

    if request_type not in ["Return", "Exchange"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid request type"
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    elapsed_seconds = (
        now - purchase.purchase_time
    ).total_seconds()

    elapsed_hours = elapsed_seconds / 3600

    if request_type == "Exchange":

        if elapsed_hours <= 2:
            deduction_percent = 0
        else:
            deduction_percent = 25

    else:
        deduction_percent = 10

    deduction_amount = (
        purchase.price * deduction_percent / 100
    )

    final_amount = purchase.price - deduction_amount

    extension = os.path.splitext(image.filename or "")[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, JPEG and PNG images are allowed"
        )

    filename = f"{uuid.uuid4()}{extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

        new_request = models.ReturnRequest(
            product_name=purchase.product_name,
            order_id=order_id,
            reason=reason,
            description=description,
            image_path=file_path,
            request_type=request_type,
            deduction_percent=deduction_percent,
            deduction_amount=deduction_amount,
            refund_amount=final_amount
        )

        db.add(new_request)
        db.commit()
        db.refresh(new_request)

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Unable to submit return request"
        )

    finally:
        image.file.close()

    return {
        "message": "Request submitted successfully",
        "request_id": new_request.id,
        "request_type": request_type,
        "purchase_price": purchase.price,
        "elapsed_hours": round(elapsed_hours, 2),
        "deduction_percent": deduction_percent,
        "deduction_amount": deduction_amount,
        "final_amount": final_amount,
        "status": new_request.status
    }


# =================================
# 4. GET ALL RETURN REQUESTS
# =================================

@app.get("/returns")
def get_returns(
    db: Session = Depends(get_db)
):

    requests_list = db.query(
        models.ReturnRequest
    ).all()

    return [
        {
            "id": r.id,
            "product_name": r.product_name,
            "order_id": r.order_id,
            "reason": r.reason,
            "description": r.description,
            "image_path": r.image_path,
            "status": r.status,
            "request_type": r.request_type,
            "deduction_percent": r.deduction_percent,
            "deduction_amount": r.deduction_amount,
            "refund_amount": r.refund_amount,
            "request_time": r.request_time
        }
        for r in requests_list
    ]


# =================================
# 5. ADMIN DASHBOARD
# =================================

@app.get("/admin/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db)
):

    total_purchases = db.query(
        models.Purchase
    ).count()

    total_returns = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.request_type == "Return"
    ).count()

    total_exchanges = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.request_type == "Exchange"
    ).count()

    pending_requests = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.status == "Pending"
    ).count()

    return {
        "total_purchases": total_purchases,
        "total_returns": total_returns,
        "total_exchanges": total_exchanges,
        "pending_requests": pending_requests
    }


# =================================
# 6. ADMIN APPROVE / REJECT
# =================================

@app.put("/returns/{request_id}/status")
def update_return_status(
    request_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db)
):

    if status not in ["Approved", "Rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be Approved or Rejected"
        )

    return_request = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.id == request_id
    ).first()

    if not return_request:
        raise HTTPException(
            status_code=404,
            detail="Return request not found"
        )

    return_request.status = status

    db.commit()
    db.refresh(return_request)

    return {
        "message": "Request status updated successfully",
        "request_id": return_request.id,
        "status": return_request.status
    }


# =================================
# 7. CUSTOMER REQUEST TRACKING
# =================================

@app.get("/track/{order_id}")
def track_request(
    order_id: str,
    db: Session = Depends(get_db)
):

    requests_list = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.order_id == order_id
    ).all()

    if not requests_list:
        raise HTTPException(
            status_code=404,
            detail="No return or exchange request found for this Order ID"
        )

    return [
        {
            "request_id": r.id,
            "order_id": r.order_id,
            "product_name": r.product_name,
            "request_type": r.request_type,
            "reason": r.reason,
            "status": r.status,
            "refund_amount": r.refund_amount,
            "request_time": r.request_time
        }
        for r in requests_list
    ]


# =================================
# 8. AI PRODUCT OBJECT DETECTION
# =================================

@app.post("/ai-detect/{request_id}")
def ai_detect_product(
    request_id: int,
    db: Session = Depends(get_db)
):

    return_request = db.query(
        models.ReturnRequest
    ).filter(
        models.ReturnRequest.id == request_id
    ).first()

    if not return_request:
        raise HTTPException(
            status_code=404,
            detail="Return request not found"
        )

    image_path = return_request.image_path

    if not image_path:
        raise HTTPException(
            status_code=404,
            detail="Returned product image not found"
        )

    if not os.path.exists(image_path):
        raise HTTPException(
            status_code=404,
            detail="Image file does not exist on server"
        )

    result = detect_objects(image_path)

    if not result["success"]:
        raise HTTPException(
            status_code=500,
            detail=result["message"]
        )

    return {
        "request_id": request_id,
        "ai_status": "Completed",
        "detections": result["detections"],
        "message": result["message"]
    }
