"""
Database Models Module

This module provides SQLAlchemy models for the Jordan Valley Water AI system.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Field(Base):
    """Model for agricultural fields."""
    __tablename__ = 'fields'
    
    id = Column(Integer, primary_key=True)
    field_id = Column(Integer, unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    region = Column(String(50), nullable=False)
    crop_type = Column(String(50))
    area_hectares = Column(Float)
    soil_type = Column(String(50))
    water_source = Column(String(100))
    coordinates = Column(JSON)  # GeoJSON polygon
    farmer_id = Column(String(100))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    ndvi_records = relationship("NDVIRecord", back_populates="field")
    irrigation_records = relationship("IrrigationRecord", back_populates="field")
    
    def __repr__(self):
        return f"<Field(field_id={self.field_id}, name={self.name})>"


class NDVIRecord(Base):
    """Model for NDVI measurement records."""
    __tablename__ = 'ndvi_records'
    
    id = Column(Integer, primary_key=True)
    field_id = Column(Integer, ForeignKey('fields.id'))
    date = Column(DateTime, nullable=False)
    satellite = Column(String(50), default='sentinel-2')
    ndvi_average = Column(Float)
    ndvi_min = Column(Float)
    ndvi_max = Column(Float)
    ndvi_std = Column(Float)
    coverage_percentage = Column(Float)
    cloud_cover = Column(Float)
    health_assessment = Column(JSON)
    crop_health = Column(JSON)
    metadata = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    field = relationship("Field", back_populates="ndvi_records")
    
    def __repr__(self):
        return f"<NDVIRecord(field_id={self.field_id}, date={self.date})>"


class IrrigationRecord(Base):
    """Model for irrigation operation records."""
    __tablename__ = 'irrigation_records'
    
    id = Column(Integer, primary_key=True)
    field_id = Column(Integer, ForeignKey('fields.id'))
    irrigation_id = Column(String(100), unique=True)
    irrigation_date = Column(DateTime, nullable=False)
    amount_liters = Column(Float, nullable=False)
    amount_cubic_meters = Column(Float)
    method = Column(String(50))  # drip, sprinkler, flood, etc.
    duration_hours = Column(Float)
    efficiency = Column(Float)
    crop_type = Column(String(50))
    ndvi_at_irrigation = Column(Float)
    weather_conditions = Column(JSON)
    recommendations = Column(JSON)
    status = Column(String(20), default='completed')  # scheduled, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    field = relationship("Field", back_populates="irrigation_records")
    
    def __repr__(self):
        return f"<IrrigationRecord(irrigation_id={self.irrigation_id}, amount={self.amount_liters})>"


class SatelliteImage(Base):
    """Model for satellite image metadata."""
    __tablename__ = 'satellite_images'
    
    id = Column(Integer, primary_key=True)
    product_id = Column(String(100), unique=True, nullable=False)
    satellite = Column(String(50), default='sentinel-2')
    processing_level = Column(String(10))  # L1C, L2A
    acquisition_date = Column(DateTime, nullable=False)
    region = Column(String(50))
    bounds = Column(JSON)  # Bounding box coordinates
    cloud_cover = Column(Float)
    resolution = Column(String(20))
    bands = Column(JSON)  # Available bands
    file_path = Column(String(500))
    processed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<SatelliteImage(product_id={self.product_id}, date={self.acquisition_date})>"


class WaterUsageAnalytics(Base):
    """Model for water usage analytics."""
    __tablename__ = 'water_usage_analytics'
    
    id = Column(Integer, primary_key=True)
    period = Column(String(20))  # daily, weekly, monthly
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    region = Column(String(50))
    total_usage_liters = Column(Float)
    total_usage_cubic_meters = Column(Float)
    usage_by_field = Column(JSON)
    usage_by_crop = Column(JSON)
    average_efficiency = Column(Float)
    irrigation_count = Column(Integer)
    savings_achieved = Column(Float)
    benchmark_comparison = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<WaterUsageAnalytics(period={self.period}, region={self.region})>"


class IrrigationSchedule(Base):
    """Model for scheduled irrigation operations."""
    __tablename__ = 'irrigation_schedules'
    
    id = Column(Integer, primary_key=True)
    schedule_id = Column(String(100), unique=True)
    field_id = Column(Integer, ForeignKey('fields.id'))
    scheduled_date = Column(DateTime, nullable=False)
    recommended_amount = Column(Float)
    method = Column(String(50))
    duration = Column(String(20))
    crop_type = Column(String(50))
    weather_forecast = Column(JSON)
    priority = Column(String(20))  # low, medium, high, critical
    status = Column(String(20), default='scheduled')  # scheduled, completed, cancelled, skipped
    actual_amount = Column(Float)
    actual_date = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<IrrigationSchedule(schedule_id={self.schedule_id}, status={self.status})>"


class Farmer(Base):
    """Model for farmer information."""
    __tablename__ = 'farmers'
    
    id = Column(Integer, primary_key=True)
    farmer_id = Column(String(100), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    phone = Column(String(20))
    email = Column(String(100))
    region = Column(String(50))
    farm_count = Column(Integer, default=0)
    total_area_hectares = Column(Float)
    sms_alerts_enabled = Column(Boolean, default=True)
    language = Column(String(10), default='ar')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Farmer(farmer_id={self.farmer_id}, name={self.name})>"
