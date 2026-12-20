from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import settings
from app.deps import get_current_user, get_db, get_owned_business
from app.models import Business, User
from app.schemas import BusinessCreate, BusinessOut, BusinessRename

router = APIRouter(prefix='/businesses', tags=['businesses'])
SLUG_TAKEN = 'Этот адрес уже занят'

@router.get('', response_model=list[BusinessOut])
def list_my_businesses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    businesses = db.query(Business).filter(Business.owner_id == user.id).order_by(Business.id.desc()).all()
    return businesses

@router.post('', response_model=BusinessOut, status_code=status.HTTP_201_CREATED)
def create_business(data: BusinessCreate,user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = db.query(func.count(Business.id)).filter(Business.owner_id == user.id).scalar()
    if count >= settings.MAX_BUSINESSES_PER_USER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f'Достигнут лимит: не больше {settings.MAX_BUSINESSES_PER_USER} бизнесов',
        )
    if db.query(Business.id).filter(Business.slug == data.slug).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=SLUG_TAKEN)
    business = Business(owner_id=user.id, name=data.name, slug=data.slug)
    db.add(business)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=SLUG_TAKEN)
    db.refresh(business)
    return business

@router.get('/{business_id}', response_model=BusinessOut)
def get_business(business: Business = Depends(get_owned_business)):
    return business

@router.patch('/{business_id}', response_model=BusinessOut)
def rename_business(data: BusinessRename,business: Business = Depends(get_owned_business),db: Session = Depends(get_db)):
    business.name = data.name
    db.commit()
    db.refresh(business)
    return business

@router.delete('/{business_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_business(business: Business = Depends(get_owned_business), db: Session = Depends(get_db)):
    db.delete(business)
    db.commit()
