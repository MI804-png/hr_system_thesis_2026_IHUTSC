from sqlalchemy.orm import Session


def get_by_id(db: Session, model, item_id: int):
    return db.query(model).filter(model.id == item_id).first()


def list_all(db: Session, model, skip: int = 0, limit: int = 100):
    return db.query(model).offset(skip).limit(limit).all()


def create_item(db: Session, model, data: dict):
    obj = model(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_item(db: Session, obj, data: dict):
    for key, value in data.items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_item(db: Session, obj):
    db.delete(obj)
    db.commit()
