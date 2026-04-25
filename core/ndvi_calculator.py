"""
NDVI Calculator for Jordan Valley Water AI

This module provides comprehensive NDVI (Normalized Difference Vegetation Index)
calculations for crop health assessment and irrigation recommendations.
"""

import numpy as np
import rasterio
from rasterio.enums import Resampling
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class NDVIResult:
    """Result of NDVI calculation."""
    ndvi_array: np.ndarray
    average_ndvi: float
    min_ndvi: float
    max_ndvi: float
    std_ndvi: float
    valid_pixels: int
    total_pixels: int
    coverage_percentage: float
    calculation_date: datetime
    metadata: Dict


@dataclass
class CropHealthAssessment:
    """Crop health assessment based on NDVI."""
    health_distribution: Dict[str, float]  # Percentage by health category
    overall_health: str  # Overall health status
    stress_areas: List[Dict]  # Areas with water stress
    recommendations: List[str]  # Irrigation recommendations


class NDVICalculator:
    """
    Calculator for NDVI and crop health assessment.
    
    This class processes satellite imagery to calculate NDVI
    and provides crop health assessments for irrigation planning.
    """
    
    def __init__(self):
        """Initialize the NDVI calculator."""
        # NDVI thresholds for crop health classification
        self.health_thresholds = {
            'very_poor': {'min': -1.0, 'max': 0.1, 'color': '#8B0000'},
            'poor': {'min': 0.1, 'max': 0.3, 'color': '#FF4500'},
            'moderate': {'min': 0.3, 'max': 0.5, 'color': '#FFD700'},
            'good': {'min': 0.5, 'max': 0.7, 'color': '#90EE90'},
            'excellent': {'min': 0.7, 'max': 1.0, 'color': '#228B22'}
        }
        
        # Crop-specific NDVI ranges (typical values)
        self.crop_ndvi_ranges = {
            'tomatoes': {'optimal': (0.6, 0.8), 'stress': (0.3, 0.5)},
            'cucumbers': {'optimal': (0.65, 0.85), 'stress': (0.35, 0.55)},
            'peppers': {'optimal': (0.55, 0.75), 'stress': (0.25, 0.45)},
            'citrus': {'optimal': (0.6, 0.8), 'stress': (0.3, 0.5)},
            'dates': {'optimal': (0.4, 0.7), 'stress': (0.2, 0.4)},
            'vegetables': {'optimal': (0.6, 0.8), 'stress': (0.3, 0.5)},
            'grains': {'optimal': (0.5, 0.7), 'stress': (0.2, 0.4)}
        }
    
    def calculate_ndvi(self, red_band_path: str, nir_band_path: str, 
                      mask_path: Optional[str] = None) -> NDVIResult:
        """
        Calculate NDVI from Sentinel-2 red and NIR bands.
        
        Args:
            red_band_path: Path to red band (Band 4)
            nir_band_path: Path to NIR band (Band 8)
            mask_path: Optional path to cloud mask
        
        Returns:
            NDVIResult with calculated values
        """
        try:
            # Read red and NIR bands
            with rasterio.open(red_band_path) as red_src:
                red_data = red_src.read(1, resampling=Resampling.bilinear)
                profile = red_src.profile
            
            with rasterio.open(nir_band_path) as nir_src:
                nir_data = nir_src.read(1, resampling=Resampling.bilinear)
            
            # Apply cloud mask if provided
            if mask_path:
                with rasterio.open(mask_path) as mask_src:
                    cloud_mask = mask_src.read(1)
                    red_data = np.where(cloud_mask == 0, red_data, np.nan)
                    nir_data = np.where(cloud_mask == 0, nir_data, np.nan)
            
            # Calculate NDVI
            ndvi = self._calculate_ndvi_array(red_data, nir_data)
            
            # Calculate statistics
            valid_pixels = np.sum(~np.isnan(ndvi))
            total_pixels = ndvi.size
            coverage = (valid_pixels / total_pixels) * 100
            
            stats = {
                'average_ndvi': np.nanmean(ndvi),
                'min_ndvi': np.nanmin(ndvi),
                'max_ndvi': np.nanmax(ndvi),
                'std_ndvi': np.nanstd(ndvi),
                'valid_pixels': valid_pixels,
                'total_pixels': total_pixels,
                'coverage_percentage': coverage
            }
            
            return NDVIResult(
                ndvi_array=ndvi,
                calculation_date=datetime.now(),
                metadata={
                    'source_bands': {'red': red_band_path, 'nir': nir_band_path},
                    'cloud_mask': mask_path,
                    'profile': profile,
                    'statistics': stats
                },
                **stats
            )
            
        except Exception as e:
            logger.error(f"NDVI calculation failed: {e}")
            raise
    
    def _calculate_ndvi_array(self, red_band: np.ndarray, nir_band: np.ndarray) -> np.ndarray:
        """
        Calculate NDVI array from red and NIR bands.
        
        Args:
            red_band: Red band array
            nir_band: NIR band array
        
        Returns:
            NDVI array
        """
        # Avoid division by zero
        denominator = nir_band + red_band
        denominator = np.where(denominator == 0, np.nan, denominator)
        
        # Calculate NDVI: (NIR - Red) / (NIR + Red)
        ndvi = (nir_band - red_band) / denominator
        
        # Clip to valid range [-1, 1]
        ndvi = np.clip(ndvi, -1, 1)
        
        return ndvi
    
    def assess_crop_health(self, ndvi_result: NDVIResult, 
                          crop_type: Optional[str] = None) -> CropHealthAssessment:
        """
        Assess crop health based on NDVI results.
        
        Args:
            ndvi_result: NDVI calculation result
            crop_type: Optional crop type for specific assessment
        
        Returns:
            CropHealthAssessment with health analysis
        """
        ndvi_array = ndvi_result.ndvi_array
        valid_pixels = ndvi_array[~np.isnan(ndvi_array)]
        
        if len(valid_pixels) == 0:
            raise ValueError("No valid pixels for health assessment")
        
        # Calculate health distribution
        health_distribution = self._calculate_health_distribution(valid_pixels)
        
        # Determine overall health
        overall_health = self._determine_overall_health(health_distribution)
        
        # Identify stress areas
        stress_areas = self._identify_stress_areas(ndvi_array, crop_type)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            health_distribution, overall_health, crop_type
        )
        
        return CropHealthAssessment(
            health_distribution=health_distribution,
            overall_health=overall_health,
            stress_areas=stress_areas,
            recommendations=recommendations
        )
    
    def _calculate_health_distribution(self, ndvi_values: np.ndarray) -> Dict[str, float]:
        """Calculate percentage distribution of health categories."""
        total_pixels = len(ndvi_values)
        distribution = {}
        
        for category, threshold in self.health_thresholds.items():
            mask = (ndvi_values >= threshold['min']) & (ndvi_values < threshold['max'])
            percentage = (np.sum(mask) / total_pixels) * 100
            distribution[category] = round(percentage, 2)
        
        return distribution
    
    def _determine_overall_health(self, health_distribution: Dict[str, float]) -> str:
        """Determine overall health status from distribution."""
        # Weight the health categories
        weights = {
            'excellent': 5,
            'good': 4,
            'moderate': 3,
            'poor': 2,
            'very_poor': 1
        }
        
        weighted_sum = sum(
            health_distribution[category] * weights[category]
            for category in health_distribution
        )
        
        total_weight = sum(weights.values())
        health_score = weighted_sum / total_weight
        
        # Determine health based on score
        if health_score >= 4.0:
            return 'excellent'
        elif health_score >= 3.0:
            return 'good'
        elif health_score >= 2.0:
            return 'moderate'
        elif health_score >= 1.0:
            return 'poor'
        else:
            return 'very_poor'
    
    def _identify_stress_areas(self, ndvi_array: np.ndarray, 
                             crop_type: Optional[str] = None) -> List[Dict]:
        """Identify areas with water stress."""
        stress_areas = []
        
        # Get stress threshold based on crop type
        if crop_type and crop_type in self.crop_ndvi_ranges:
            stress_min, stress_max = self.crop_ndvi_ranges[crop_type]['stress']
        else:
            stress_min, stress_max = 0.2, 0.4  # Default stress range
        
        # Find stressed areas
        stress_mask = (ndvi_array >= stress_min) & (ndvi_array < stress_max)
        
        if np.any(stress_mask):
            # Find connected regions of stress
            from scipy import ndimage
            labeled_array, num_regions = ndimage.label(stress_mask)
            
            for region_id in range(1, num_regions + 1):
                region_mask = labeled_array == region_id
                region_pixels = ndvi_array[region_mask]
                
                stress_areas.append({
                    'region_id': region_id,
                    'pixel_count': np.sum(region_mask),
                    'average_ndvi': np.mean(region_pixels),
                    'min_ndvi': np.min(region_pixels),
                    'max_ndvi': np.max(region_pixels),
                    'stress_level': self._classify_stress_level(np.mean(region_pixels)),
                    'coordinates': self._get_region_coordinates(region_mask)
                })
        
        # Sort by pixel count (largest areas first)
        stress_areas.sort(key=lambda x: x['pixel_count'], reverse=True)
        
        return stress_areas[:10]  # Return top 10 stress areas
    
    def _classify_stress_level(self, ndvi_value: float) -> str:
        """Classify stress level based on NDVI value."""
        if ndvi_value < 0.1:
            return 'severe'
        elif ndvi_value < 0.2:
            return 'high'
        elif ndvi_value < 0.3:
            return 'moderate'
        else:
            return 'low'
    
    def _get_region_coordinates(self, region_mask: np.ndarray) -> Dict:
        """Get bounding coordinates for a region."""
        rows, cols = np.where(region_mask)
        
        if len(rows) == 0:
            return {}
        
        return {
            'min_row': int(np.min(rows)),
            'max_row': int(np.max(rows)),
            'min_col': int(np.min(cols)),
            'max_col': int(np.max(cols)),
            'center_row': int(np.mean(rows)),
            'center_col': int(np.mean(cols))
        }
    
    def _generate_recommendations(self, health_distribution: Dict[str, float],
                                overall_health: str, 
                                crop_type: Optional[str] = None) -> List[str]:
        """Generate irrigation recommendations based on health assessment."""
        recommendations = []
        
        # Overall health recommendations
        if overall_health in ['excellent', 'good']:
            recommendations.append("Maintain current irrigation schedule")
            recommendations.append("Monitor for over-irrigation in high-NDVI areas")
        elif overall_health == 'moderate':
            recommendations.append("Consider slight increase in irrigation frequency")
            recommendations.append("Monitor soil moisture levels closely")
        elif overall_health in ['poor', 'very_poor']:
            recommendations.append("Increase irrigation immediately")
            recommendations.append("Check for irrigation system issues")
            recommendations.append("Consider drought-resistant varieties")
        
        # Stress area recommendations
        if health_distribution.get('poor', 0) > 10:
            recommendations.append("Investigate poor areas for irrigation problems")
        
        if health_distribution.get('very_poor', 0) > 5:
            recommendations.append("Urgent: Check irrigation system in very poor areas")
        
        # Crop-specific recommendations
        if crop_type:
            crop_recommendations = self._get_crop_specific_recommendations(
                crop_type, health_distribution
            )
            recommendations.extend(crop_recommendations)
        
        return recommendations
    
    def _get_crop_specific_recommendations(self, crop_type: str, 
                                          health_distribution: Dict[str, float]) -> List[str]:
        """Get crop-specific irrigation recommendations."""
        recommendations = []
        
        if crop_type == 'tomatoes':
            if health_distribution.get('excellent', 0) > 40:
                recommendations.append("Tomatoes: Reduce irrigation to prevent cracking")
            elif health_distribution.get('poor', 0) > 20:
                recommendations.append("Tomatoes: Increase irrigation and check for blossom end rot")
        
        elif crop_type == 'citrus':
            if health_distribution.get('moderate', 0) > 30:
                recommendations.append("Citrus: Ensure consistent irrigation to prevent fruit drop")
        
        elif crop_type == 'dates':
            if health_distribution.get('good', 0) > 50:
                recommendations.append("Dates: Maintain current irrigation, dates are drought-tolerant")
        
        return recommendations
    
    def calculate_irrigation_recommendation(self, ndvi_result: NDVIResult,
                                           crop_type: str, 
                                           weather_data: Optional[Dict] = None) -> Dict:
        """
        Calculate specific irrigation recommendations based on NDVI and weather.
        
        Args:
            ndvi_result: NDVI calculation result
            crop_type: Type of crop
            weather_data: Optional weather data
        
        Returns:
            Irrigation recommendation dictionary
        """
        # Get crop health assessment
        health_assessment = self.assess_crop_health(ndvi_result, crop_type)
        
        # Base irrigation amount (liters per hectare)
        base_amounts = {
            'tomatoes': 1500,
            'cucumbers': 2000,
            'peppers': 1200,
            'citrus': 1800,
            'dates': 1000,
            'vegetables': 1600,
            'grains': 800
        }
        
        base_amount = base_amounts.get(crop_type, 1200)
        
        # Adjust based on health status
        health_multipliers = {
            'excellent': 0.8,
            'good': 0.9,
            'moderate': 1.0,
            'poor': 1.2,
            'very_poor': 1.4
        }
        
        health_multiplier = health_multipliers.get(health_assessment.overall_health, 1.0)
        
        # Adjust based on weather
        weather_multiplier = 1.0
        if weather_data:
            # Increase irrigation in hot, dry conditions
            if weather_data.get('temperature', 25) > 30:
                weather_multiplier *= 1.2
            
            if weather_data.get('humidity', 50) < 30:
                weather_multiplier *= 1.1
            
            # Decrease if rain expected
            if weather_data.get('rainfall_expected', False):
                weather_multiplier *= 0.7
        
        # Calculate final recommendation
        recommended_amount = base_amount * health_multiplier * weather_multiplier
        
        return {
            'crop_type': crop_type,
            'recommended_amount': round(recommended_amount),
            'frequency': self._get_irrigation_frequency(health_assessment.overall_health),
            'method': 'drip',  # Default recommendation
            'health_status': health_assessment.overall_health,
            'adjustments': {
                'health_factor': health_multiplier,
                'weather_factor': weather_multiplier,
                'base_amount': base_amount
            },
            'recommendations': health_assessment.recommendations
        }
    
    def _get_irrigation_frequency(self, health_status: str) -> str:
        """Get recommended irrigation frequency based on health status."""
        frequencies = {
            'excellent': 'every_4_days',
            'good': 'every_3_days',
            'moderate': 'every_2_days',
            'poor': 'daily',
            'very_poor': 'twice_daily'
        }
        return frequencies.get(health_status, 'every_3_days')
    
    def export_ndvi_geotiff(self, ndvi_result: NDVIResult, output_path: str):
        """Export NDVI result as GeoTIFF."""
        try:
            profile = ndvi_result.metadata['profile']
            profile.update({
                'dtype': 'float32',
                'count': 1,
                'compress': 'lzw'
            })
            
            with rasterio.open(output_path, 'w', **profile) as dst:
                dst.write(ndvi_result.ndvi_array.astype('float32'), 1)
            
            logger.info(f"NDVI GeoTIFF exported to {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to export NDVI GeoTIFF: {e}")
            raise
