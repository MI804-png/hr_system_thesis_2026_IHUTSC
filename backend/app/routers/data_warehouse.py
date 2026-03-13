"""
Data Warehouse & Advanced BI Connector
Warehouse exports, ETL connectors, CFO-grade exports
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/data-warehouse", tags=["Data Warehouse"])


class WarehouseExportJob(models.Base):
    __tablename__ = "warehouse_export_jobs"

    id = Column(Integer, primary_key=True, index=True)
    destination = Column(String, nullable=False)
    status = Column(String, default="queued")
    created_at = Column(DateTime, default=datetime.utcnow)
    payload = Column(Text, nullable=True)


class ETLConnector(models.Base):
    __tablename__ = "etl_connectors"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String, nullable=False)
    connection_type = Column(String, default="batch")
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    config = Column(Text, nullable=True)


@router.post("/exports")
def create_export(payload: dict, db: Session = Depends(get_db)):
    export_job = WarehouseExportJob(**payload)
    db.add(export_job)
    db.commit()
    db.refresh(export_job)
    return export_job


@router.get("/exports")
def list_exports(db: Session = Depends(get_db)):
    return db.query(WarehouseExportJob).all()


@router.post("/connectors")
def create_connector(payload: dict, db: Session = Depends(get_db)):
    connector = ETLConnector(**payload)
    db.add(connector)
    db.commit()
    db.refresh(connector)
    return connector


@router.get("/connectors")
def list_connectors(db: Session = Depends(get_db)):
    return db.query(ETLConnector).all()
