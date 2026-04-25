"""
Irrigation AI Module

This module provides AI-powered irrigation recommendations based on
crop needs, weather conditions, and satellite imagery analysis.
"""

import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class IrrigationAI:
    """
    AI-powered irrigation recommendation system.
    
    This class uses crop data, weather information, and satellite
    analysis to provide optimal irrigation recommendations.
    """
    
    def __init__(self):
        """Initialize the irrigation AI system."""
        # Crop-specific water requirements (liters per hectare per day)
        self.crop_water_requirements = {
            'tomatoes': {'base': 150, 'peak': 250, 'optimal_ndvi': 0.7},
            'cucumbers': {'base': 120, 'peak': 200, 'optimal_ndvi': 0.65},
            'peppers': {'base': 130, 'peak': 220, 'optimal_ndvi': 0.68},
            'citrus': {'base': 80, 'peak': 150, 'optimal_ndvi': 0.6},
            'dates': {'base': 60, 'peak': 120, 'optimal_ndvi': 0.5},
            'grains': {'base': 100, 'peak': 180, 'optimal_ndvi': 0.55},
            'vegetables': {'base': 140, 'peak': 230, 'optimal_ndvi': 0.65}
        }
        
        # Irrigation method efficiency factors
        self.method_efficiency = {
            'drip': 0.95,
            'sprinkler': 0.75,
            'flood': 0.60,
            'center_pivot': 0.80
        }
    
    def get_recommendations(self, crop_type: str, ndvi: float, 
                          weather_data: Dict, soil_type: str = 'clay_loam') -> Dict:
        """
        Get irrigation recommendations for a field.
        
        Args:
            crop_type: Type of crop
            ndvi: Current NDVI value
            weather_data: Weather conditions (temperature, humidity, etc.)
            soil_type: Soil type
        
        Returns:
            Dictionary with irrigation recommendations
        """
        # Calculate base water requirement
        base_requirement = self._calculate_base_requirement(crop_type, ndvi)
        
        # Adjust for weather conditions
        weather_adjustment = self._calculate_weather_adjustment(weather_data)
        
        # Adjust for soil type
        soil_adjustment = self._get_soil_adjustment(soil_type)
        
        # Calculate total irrigation amount
        total_amount = base_requirement * weather_adjustment * soil_adjustment
        
        # Determine irrigation schedule
        schedule = self._determine_schedule(crop_type, ndvi, weather_data)
        
        # Assess water efficiency
        efficiency = self._calculate_efficiency(crop_type, ndvi)
        
        # Risk assessment
        risk = self._assess_risk(ndvi, weather_data)
        
        return {
            'crop_type': crop_type,
            'current_ndvi': ndvi,
            'recommendations': {
                'irrigation_amount': round(total_amount, 0),
                'frequency': schedule['frequency'],
                'duration': schedule['duration'],
                'method': schedule['method'],
                'next_irrigation': schedule['next_irrigation']
            },
            'water_efficiency': {
                'current_efficiency': round(efficiency['current'], 2),
                'target_efficiency': round(efficiency['target'], 2),
                'potential_savings': round(efficiency['savings'], 0)
            },
            'risk_assessment': risk,
            'weather_factors': weather_data
        }
    
    def _calculate_base_requirement(self, crop_type: str, ndvi: float) -> float:
        """Calculate base water requirement from crop and NDVI."""
        crop_data = self.crop_water_requirements.get(crop_type, self.crop_water_requirements['vegetables'])
        
        # Adjust based on NDVI deviation from optimal
        optimal_ndvi = crop_data['optimal_ndvi']
        ndvi_deviation = abs(ndvi - optimal_ndvi)
        
        # Increase water if NDVI is low (stressed), decrease if high
        if ndvi < optimal_ndvi:
            factor = 1.0 + ndvi_deviation * 2.0
        else:
            factor = 1.0 - ndvi_deviation * 0.5
        
        factor = max(0.5, min(factor, 1.5))
        
        # Interpolate between base and peak based on NDVI
        ndvi_factor = (ndvi - 0.3) / 0.4  # Normalize to 0-1 range
        ndvi_factor = max(0, min(ndvi_factor, 1))
        
        requirement = crop_data['base'] + (crop_data['peak'] - crop_data['base']) * ndvi_factor
        
        return requirement * factor
    
    def _calculate_weather_adjustment(self, weather_data: Dict) -> float:
        """Calculate weather-based adjustment factor."""
        temperature = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 50)
        evapotranspiration = weather_data.get('evapotranspiration', 5.0)
        
        # Temperature adjustment (higher temp = more water)
        temp_factor = 1.0 + (temperature - 25) * 0.03
        
        # Humidity adjustment (lower humidity = more water)
        humidity_factor = 1.0 + (50 - humidity) * 0.01
        
        # Evapotranspiration adjustment
        et_factor = evapotranspiration / 5.0
        
        # Combine factors
        adjustment = temp_factor * humidity_factor * et_factor
        adjustment = max(0.5, min(adjustment, 2.0))
        
        return adjustment
    
    def _get_soil_adjustment(self, soil_type: str) -> float:
        """Get soil type water retention adjustment."""
        soil_factors = {
            'sand': 1.3,  # Sand drains quickly, needs more frequent irrigation
            'sandy_loam': 1.2,
            'loam': 1.0,
            'clay_loam': 0.9,
            'clay': 0.8  # Clay retains water, needs less frequent irrigation
        }
        
        return soil_factors.get(soil_type, 1.0)
    
    def _determine_schedule(self, crop_type: str, ndvi: float, 
                          weather_data: Dict) -> Dict:
        """Determine irrigation schedule."""
        # Based on crop water needs and current conditions
        crop_data = self.crop_water_requirements.get(crop_type, self.crop_water_requirements['vegetables'])
        
        # Frequency based on NDVI
        if ndvi > 0.7:
            frequency = 'every_4_days'
            duration = '1.5_hours'
        elif ndvi > 0.5:
            frequency = 'every_3_days'
            duration = '2_hours'
        elif ndvi > 0.3:
            frequency = 'every_2_days'
            duration = '2.5_hours'
        else:
            frequency = 'daily'
            duration = '3_hours'
        
        # Method based on crop type (drip is most efficient)
        method = 'drip'
        
        # Next irrigation date
        days_map = {
            'daily': 1,
            'every_2_days': 2,
            'every_3_days': 3,
            'every_4_days': 4
        }
        
        next_date = datetime.utcnow() + timedelta(days=days_map.get(frequency, 3))
        
        return {
            'frequency': frequency,
            'duration': duration,
            'method': method,
            'next_irrigation': next_date.strftime('%Y-%m-%d')
        }
    
    def _calculate_efficiency(self, crop_type: str, ndvi: float) -> Dict:
        """Calculate water efficiency metrics."""
        # Current efficiency based on NDVI
        current_efficiency = min(0.95, 0.5 + ndvi * 0.5)
        
        # Target efficiency
        target_efficiency = 0.90
        
        # Potential savings
        if current_efficiency < target_efficiency:
            savings = (target_efficiency - current_efficiency) * 1000  # liters per hectare
        else:
            savings = 0
        
        return {
            'current': current_efficiency,
            'target': target_efficiency,
            'savings': savings
        }
    
    def _assess_risk(self, ndvi: float, weather_data: Dict) -> Dict:
        """Assess drought and water stress risks."""
        # Drought risk based on NDVI
        if ndvi < 0.2:
            drought_risk = 'high'
        elif ndvi < 0.4:
            drought_risk = 'moderate'
        else:
            drought_risk = 'low'
        
        # Water stress based on NDVI and temperature
        temperature = weather_data.get('temperature', 25)
        if ndvi < 0.3 and temperature > 30:
            water_stress = 'high'
        elif ndvi < 0.5:
            water_stress = 'moderate'
        else:
            water_stress = 'low'
        
        # Yield impact
        if ndvi < 0.2:
            yield_impact = 'severe'
        elif ndvi < 0.4:
            yield_impact = 'moderate'
        else:
            yield_impact = 'minimal'
        
        return {
            'drought_risk': drought_risk,
            'water_stress': water_stress,
            'yield_impact': yield_impact
    }


class IrrigationScheduler:
    """
    Scheduler for irrigation operations.
    
    This class manages irrigation scheduling and coordination.
    """
    
    def __init__(self):
        """Initialize the irrigation scheduler."""
        self.scheduled_irrigations = []
    
    def schedule_irrigation(self, field_id: int, recommendations: Dict) -> Dict:
        """
        Schedule an irrigation operation.
        
        Args:
            field_id: Field identifier
            recommendations: Irrigation recommendations
        
        Returns:
        Scheduled irrigation details
        """
        schedule = {
            'field_id': field_id,
            'irrigation_id': f"irr_{field_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'amount': recommendations['recommendations']['irrigation_amount'],
            'method': recommendations['recommendations']['method'],
            'duration': recommendations['recommendations']['duration'],
            'scheduled_date': recommendations['recommendations']['next_irrigation'],
            'status': 'scheduled',
            'created_at': datetime.utcnow().isoformat()
        }
        
        self.scheduled_irrigations.append(schedule)
        logger.info(f"Scheduled irrigation for field {field_id}")
        
        return schedule
    
    def get_upcoming_irrigations(self, days: int = 7) -> List[Dict]:
        """
        Get upcoming scheduled irrigations.
        
        Args:
            days: Number of days to look ahead
        
        Returns:
        List of upcoming irrigations
        """
        cutoff_date = datetime.utcnow() + timedelta(days=days)
        
        upcoming = []
        for irrigation in self.scheduled_irrigations:
            scheduled_date = datetime.strptime(irrigation['scheduled_date'], '%Y-%m-%d')
            if scheduled_date <= cutoff_date and irrigation['status'] == 'scheduled':
                upcoming.append(irrigation)
        
        return sorted(upcoming, key=lambda x: x['scheduled_date'])
    
    def complete_irrigation(self, irrigation_id: str, actual_amount: float) -> Dict:
        """
        Mark an irrigation as completed.
        
        Args:
            irrigation_id: Irrigation identifier
            actual_amount: Actual water amount used
        
        Returns:
        Updated irrigation record
        """
        for irrigation in self.scheduled_irrigations:
            if irrigation['irrigation_id'] == irrigation_id:
                irrigation['status'] = 'completed'
                irrigation['actual_amount'] = actual_amount
                irrigation['completed_at'] = datetime.utcnow().isoformat()
                irrigation['efficiency'] = actual_amount / irrigation['amount']
                
                logger.info(f"Completed irrigation {irrigation_id}")
                return irrigation
        
        return None
