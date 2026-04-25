"""
Crop Analyzer Module

This module provides crop type detection and health assessment
using satellite imagery and machine learning.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class CropHealth:
    """Crop health assessment result."""
    excellent: float  # Percentage
    good: float
    moderate: float
    poor: float
    very_poor: float


@dataclass
class FieldAnalysis:
    """Analysis result for a specific field."""
    field_id: int
    crop_type: str
    ndvi: float
    health_status: str
    area_hectares: float
    water_stress: str


class CropAnalyzer:
    """
    Analyzer for crop type and health assessment.
    
    This class analyzes satellite imagery to determine crop types
    and assess plant health using NDVI and spectral features.
    """
    
    def __init__(self):
        """Initialize the crop analyzer."""
        # Crop type spectral signatures (simplified)
        self.crop_signatures = {
            'tomatoes': {
                'ndvi_range': (0.6, 0.8),
                'red_edge_peak': 0.72,
                'swir_range': (0.15, 0.25)
            },
            'cucumbers': {
                'ndvi_range': (0.55, 0.75),
                'red_edge_peak': 0.68,
                'swir_range': (0.12, 0.22)
            },
            'citrus': {
                'ndvi_range': (0.5, 0.7),
                'red_edge_peak': 0.65,
                'swir_range': (0.18, 0.28)
            },
            'dates': {
                'ndvi_range': (0.4, 0.6),
                'red_edge_peak': 0.58,
                'swir_range': (0.20, 0.30)
            },
            'grains': {
                'ndvi_range': (0.3, 0.5),
                'red_edge_peak': 0.52,
                'swir_range': (0.22, 0.32)
            },
            'vegetables': {
                'ndvi_range': (0.5, 0.7),
                'red_edge_peak': 0.62,
                'swir_range': (0.14, 0.24)
            }
        }
    
    def classify_crop_type(self, ndvi: float, spectral_features: Dict, 
                          location: str = None) -> Dict:
        """
        Classify crop type based on NDVI and spectral features.
        
        Args:
            ndvi: NDVI value
            spectral_features: Dictionary with spectral band values
            location: Optional location for context
        
        Returns:
            Dictionary with crop type and confidence
        """
        best_match = None
        best_score = 0.0
        
        for crop_type, signature in self.crop_signatures.items():
            score = self._calculate_crop_score(ndvi, spectral_features, signature)
            
            if score > best_score:
                best_score = score
                best_match = crop_type
        
        return {
            'crop_type': best_match or 'unknown',
            'confidence': round(best_score, 2),
            'all_scores': self._get_all_scores(ndvi, spectral_features)
        }
    
    def _calculate_crop_score(self, ndvi: float, spectral_features: Dict, 
                             signature: Dict) -> float:
        """Calculate match score for a crop type."""
        score = 0.0
        
        # NDVI range match
        ndvi_min, ndvi_max = signature['ndvi_range']
        if ndvi_min <= ndvi <= ndvi_max:
            score += 0.4
        elif ndvi_min - 0.1 <= ndvi <= ndvi_max + 0.1:
            score += 0.2
        
        # Red edge match
        if 'red_edge' in spectral_features:
            red_edge_diff = abs(spectral_features['red_edge'] - signature['red_edge_peak'])
            score += max(0, 0.3 - red_edge_diff)
        
        # SWIR match
        if 'swir' in spectral_features:
            swir_min, swir_max = signature['swir_range']
            if swir_min <= spectral_features['swir'] <= swir_max:
                score += 0.3
        
        return min(score, 1.0)
    
    def _get_all_scores(self, ndvi: float, spectral_features: Dict) -> Dict:
        """Get scores for all crop types."""
        scores = {}
        for crop_type, signature in self.crop_signatures.items():
            scores[crop_type] = self._calculate_crop_score(ndvi, spectral_features, signature)
        return scores
    
    def assess_crop_health(self, ndvi_data: np.ndarray) -> CropHealth:
        """
        Assess overall crop health from NDVI data.
        
        Args:
            ndvi_data: Array of NDVI values
        
        Returns:
        CropHealth object with health distribution
        """
        # Classify NDVI values
        excellent = np.sum(ndvi_data > 0.7) / ndvi_data.size * 100
        good = np.sum((ndvi_data > 0.5) & (ndvi_data <= 0.7)) / ndvi_data.size * 100
        moderate = np.sum((ndvi_data > 0.3) & (ndvi_data <= 0.5)) / ndvi_data.size * 100
        poor = np.sum((ndvi_data > 0.1) & (ndvi_data <= 0.3)) / ndvi_data.size * 100
        very_poor = np.sum(ndvi_data <= 0.1) / ndvi_data.size * 100
        
        return CropHealth(
            excellent=round(excellent, 1),
            good=round(good, 1),
            moderate=round(moderate, 1),
            poor=round(poor, 1),
            very_poor=round(very_poor, 1)
        )
    
    def analyze_field(self, field_id: int, ndvi_data: np.ndarray, 
                     spectral_features: Dict, area_hectares: float) -> FieldAnalysis:
        """
        Analyze a specific field.
        
        Args:
            field_id: Field identifier
            ndvi_data: NDVI data for the field
            spectral_features: Spectral features
            area_hectares: Field area in hectares
        
        Returns:
        FieldAnalysis object
        """
        # Calculate average NDVI
        avg_ndvi = np.mean(ndvi_data)
        
        # Classify crop type
        crop_classification = self.classify_crop_type(avg_ndvi, spectral_features)
        
        # Determine health status
        if avg_ndvi > 0.7:
            health_status = 'excellent'
        elif avg_ndvi > 0.5:
            health_status = 'good'
        elif avg_ndvi > 0.3:
            health_status = 'moderate'
        elif avg_ndvi > 0.1:
            health_status = 'poor'
        else:
            health_status = 'very_poor'
        
        # Assess water stress
        water_stress = self._assess_water_stress(avg_ndvi, spectral_features)
        
        return FieldAnalysis(
            field_id=field_id,
            crop_type=crop_classification['crop_type'],
            ndvi=round(avg_ndvi, 3),
            health_status=health_status,
            area_hectares=area_hectares,
            water_stress=water_stress
        )
    
    def _assess_water_stress(self, ndvi: float, spectral_features: Dict) -> str:
        """Assess water stress level."""
        # Use SWIR band for water stress assessment
        if 'swir' in spectral_features:
            swir = spectral_features['swir']
            
            if swir > 0.35:
                return 'high'
            elif swir > 0.28:
                return 'moderate'
            elif ndvi < 0.4:
                return 'high'
            elif ndvi < 0.5:
                return 'moderate'
            else:
                return 'low'
        
        return 'low'
    
    def detect_anomalies(self, ndvi_data: np.ndarray, 
                        threshold: float = 2.0) -> np.ndarray:
        """
        Detect anomalies in NDVI data.
        
        Args:
            ndvi_data: NDVI data array
            threshold: Standard deviation threshold for anomaly detection
        
        Returns:
        Boolean mask of anomalies
        """
        mean = np.mean(ndvi_data)
        std = np.std(ndvi_data)
        
        # Anomalies are values outside threshold standard deviations
        anomalies = np.abs(ndvi_data - mean) > threshold * std
        
        return anomalies
    
    def calculate_vegetation_fraction(self, ndvi_data: np.ndarray) -> float:
        """
        Calculate vegetation fraction from NDVI data.
        
        Args:
            ndvi_data: NDVI data array
        
        Returns:
        Vegetation fraction (0-1)
        """
        # Vegetation fraction based on NDVI threshold
        vegetation_pixels = np.sum(ndvi_data > 0.3)
        total_pixels = ndvi_data.size
        
        return vegetation_pixels / total_pixels
