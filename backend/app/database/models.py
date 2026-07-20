from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Enum, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import uuid

Base = declarative_base()


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    niche = Column(String(255), nullable=False)
    product = Column(String(255), nullable=False)
    target_country = Column(String(100), default="Brasil")
    created_at = Column(DateTime, default=datetime.utcnow)

    analyses = relationship("Analysis", back_populates="project")


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    status = Column(String(50), default="processing")  # processing, completed, failed
    total_keywords = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("Project", back_populates="analyses")
    keywords = relationship("Keyword", back_populates="analysis")


class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id = Column(String, ForeignKey("analyses.id"), nullable=False)
    keyword = Column(String(255), nullable=False, index=True)
    source = Column(String(50), nullable=False)  # google, youtube, reddit, etc

    # Analysis results
    intent = Column(String(50))  # informational, commercial, transactional
    pain_score = Column(Integer)  # 0-100
    money_score = Column(Integer)  # 0-100
    traffic_score = Column(Integer)  # 0-100

    # Recommendation
    recommended_title = Column(String(255))
    recommended_type = Column(String(50))  # pillar, cluster, cornerstone
    recommended_cta = Column(String(255))

    # Metadata
    search_volume = Column(Integer)
    competition = Column(String(50))  # low, medium, high
    created_at = Column(DateTime, default=datetime.utcnow)

    analysis = relationship("Analysis", back_populates="keywords")
