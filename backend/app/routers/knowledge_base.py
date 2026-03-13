"""
Knowledge Base & Policy Intelligence
Articles, searchable KB, policy suggestions, FAQ bot interactions
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/knowledge-base", tags=["Knowledge Base"])


class KnowledgeArticle(models.Base):
    __tablename__ = "knowledge_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    tags = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class PolicySuggestion(models.Base):
    __tablename__ = "policy_suggestions"

    id = Column(Integer, primary_key=True, index=True)
    query_text = Column(String, nullable=False)
    suggestion = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


@router.post("/articles")
def create_article(payload: dict, db: Session = Depends(get_db)):
    article = KnowledgeArticle(**payload)
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


@router.get("/articles")
def list_articles(db: Session = Depends(get_db)):
    return db.query(KnowledgeArticle).all()


@router.get("/search")
def search_articles(q: str = Query(...), db: Session = Depends(get_db)):
    return db.query(KnowledgeArticle).filter(
        KnowledgeArticle.title.contains(q)
    ).all()


@router.post("/policy-suggestions")
def create_policy_suggestion(payload: dict, db: Session = Depends(get_db)):
    suggestion = PolicySuggestion(**payload)
    db.add(suggestion)
    db.commit()
    db.refresh(suggestion)
    return suggestion


@router.get("/policy-suggestions")
def list_policy_suggestions(db: Session = Depends(get_db)):
    return db.query(PolicySuggestion).all()
