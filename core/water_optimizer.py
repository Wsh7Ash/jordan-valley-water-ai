"""
Water Optimizer Module

This module provides water usage optimization and analytics
for efficient irrigation management in water-scarce regions.
"""

import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class WaterOptimizer:
    """
    Optimizer for water usage and irrigation efficiency.
    
    This class analyzes water consumption patterns and provides
    optimization recommendations for water-scarce environments.
    """
    
    def __init__(self):
        """Initialize the water optimizer."""
        self.water_savings_targets = {
            'short_term': 0.10,  # 10% savings in short term
            'medium_term': 0.15,  # 15% savings in medium term
            'long_term': 0.25  # 25% savings in long term
        }
    
    def analyze_water_usage(self, irrigation_records: List[Dict], 
                          period: str = 'monthly') -> Dict:
        """
        Analyze water usage patterns.
        
        Args:
            irrigation_records: List of irrigation records
            period: Analysis period ('daily', 'weekly', 'monthly')
        
        Returns:
        Dictionary with water usage analytics
        """
        if not irrigation_records:
            return {'error': 'No irrigation records provided'}
        
        # Calculate total water usage
        total_usage = sum(r.get('amount', 0) for r in irrigation_records)
        
        # Calculate usage by field
        usage_by_field = {}
        for record in irrigation_records:
            field_id = record.get('field_id')
            if field_id not in usage_by_field:
                usage_by_field[field_id] = 0
            usage_by_field[field_id] += record.get('amount', 0)
        
        # Calculate usage by crop type
        usage_by_crop = {}
        for record in irrigation_records:
            crop_type = record.get('crop_type', 'unknown')
            if crop_type not in usage_by_crop:
                usage_by_crop[crop_type] = 0
            usage_by_crop[crop_type] += record.get('amount', 0)
        
        # Calculate efficiency
        efficiency_records = [r.get('efficiency', 1.0) for r in irrigation_records if 'efficiency' in r]
        avg_efficiency = np.mean(efficiency_records) if efficiency_records else 0.85
        
        return {
            'period': period,
            'total_usage_liters': total_usage,
            'total_usage_cubic_meters': round(total_usage / 1000, 2),
            'usage_by_field': usage_by_field,
            'usage_by_crop': usage_by_crop,
            'average_efficiency': round(avg_efficiency, 2),
            'irrigation_count': len(irrigation_records),
            'analyzed_at': datetime.utcnow().isoformat()
        }
    
    def calculate_potential_savings(self, current_usage: float, 
                                    target_efficiency: float = 0.90) -> Dict:
        """
        Calculate potential water savings.
        
        Args:
            current_usage: Current water usage in liters
            target_efficiency: Target efficiency (0-1)
        
        Returns:
        Dictionary with savings calculations
        """
        # Current efficiency (assume 85% if not specified)
        current_efficiency = 0.85
        
        # Potential savings with improved efficiency
        improved_usage = current_usage * (current_efficiency / target_efficiency)
        savings = current_usage - improved_usage
        savings_percentage = (savings / current_usage) * 100
        
        return {
            'current_usage_liters': current_usage,
            'current_efficiency': current_efficiency,
            'target_efficiency': target_efficiency,
            'potential_usage_liters': round(improved_usage, 0),
            'potential_savings_liters': round(savings, 0),
            'potential_savings_percentage': round(savings_percentage, 1),
            'potential_savings_cubic_meters': round(savings / 1000, 2)
        }
    
    def optimize_irrigation_schedule(self, field_data: Dict, 
                                    water_budget: float) -> Dict:
        """
        Optimize irrigation schedule within water budget constraints.
        
        Args:
            field_data: Field information and requirements
            water_budget: Available water budget in liters
        
        Returns:
        Optimized irrigation schedule
        """
        field_id = field_data.get('field_id')
        crop_type = field_data.get('crop_type')
        area_hectares = field_data.get('area_hectares', 1.0)
        
        # Calculate water requirement per hectare
        base_requirement = self._get_crop_water_requirement(crop_type)
        
        # Total requirement for the field
        total_requirement = base_requirement * area_hectares
        
        # Check if within budget
        if total_requirement <= water_budget:
            optimization_status = 'within_budget'
            recommended_amount = total_requirement
        else:
            optimization_status = 'budget_constrained'
            recommended_amount = water_budget
            # Reduce frequency to stay within budget
            reduction_factor = water_budget / total_requirement
        
        return {
            'field_id': field_id,
            'crop_type': crop_type,
            'area_hectares': area_hectares,
            'base_requirement_per_hectare': base_requirement,
            'total_requirement': total_requirement,
            'water_budget': water_budget,
            'optimization_status': optimization_status,
            'recommended_amount': recommended_amount,
            'savings_percentage': round((total_requirement - recommended_amount) / total_requirement * 100, 1) if optimization_status == 'budget_constrained' else 0,
            'recommendations': self._generate_optimization_recommendations(optimization_status, reduction_factor if optimization_status == 'budget_constrained' else 1.0)
        }
    
    def _get_crop_water_requirement(self, crop_type: str) -> float:
        """Get water requirement per hectare for a crop type."""
        requirements = {
            'tomatoes': 150,
            'cucumbers': 120,
            'peppers': 130,
            'citrus': 80,
            'dates': 60,
            'grains': 100,
            'vegetables': 140
        }
        return requirements.get(crop_type, 120)
    
    def _generate_optimization_recommendations(self, status: str, factor: float) -> List[str]:
        """Generate optimization recommendations."""
        if status == 'within_budget':
            return [
                'Maintain current irrigation schedule',
                'Monitor NDVI for early stress detection',
                'Consider precision irrigation for further optimization'
            ]
        else:
            recommendations = [
                f'Reduce irrigation frequency by factor of {round(1/factor, 2)}',
                'Prioritize high-value crops',
                'Consider deficit irrigation strategies',
                'Implement soil moisture monitoring',
                'Explore alternative water sources'
            ]
            
            if factor < 0.7:
                recommendations.insert(0, 'CRITICAL: Water budget severely constrained')
            
            return recommendations
    
    def calculate_water_stress_index(self, ndvi: float, 
                                     precipitation: float = 0,
                                     temperature: float = 25) -> Dict:
        """
        Calculate water stress index for a field.
        
        Args:
            ndvi: NDVI value
            precipitation: Precipitation in mm
            temperature: Temperature in Celsius
        
        Returns:
        Water stress index and classification
        """
        # Base stress from NDVI (lower NDVI = higher stress)
        ndvi_stress = max(0, (0.7 - ndvi) / 0.7)
        
        # Precipitation factor (more rain = less stress)
        precip_factor = max(0, (50 - precipitation) / 50)
        
        # Temperature factor (higher temp = more stress)
        temp_factor = max(0, (temperature - 20) / 15)
        
        # Combined stress index
        stress_index = (0.5 * ndvi_stress + 0.3 * precip_factor + 0.2 * temp_factor)
        stress_index = min(1.0, stress_index)
        
        # Classification
        if stress_index < 0.2:
            classification = 'no_stress'
        elif stress_index < 0.4:
            classification = 'low_stress'
        elif stress_index < 0.6:
            classification = 'moderate_stress'
        elif stress_index < 0.8:
            classification = 'high_stress'
        else:
            classification = 'severe_stress'
        
        return {
            'stress_index': round(stress_index, 2),
            'classification': classification,
            'ndvi_component': round(ndvi_stress, 2),
            'precipitation_component': round(precip_factor, 2),
            'temperature_component': round(temp_factor, 2),
            'recommendations': self._get_stress_recommendations(classification)
        }
    
    def _get_stress_recommendations(self, classification: str) -> List[str]:
        """Get recommendations based on stress classification."""
        recommendations = {
            'no_stress': ['Maintain current irrigation schedule'],
            'low_stress': ['Monitor conditions closely', 'Consider slight irrigation increase'],
            'moderate_stress': ['Increase irrigation frequency', 'Monitor for pest activity'],
            'high_stress': ['Increase irrigation amount', 'Implement stress mitigation measures'],
            'severe_stress': ['Emergency irrigation required', 'Consider crop damage assessment']
        }
        return recommendations.get(classification, ['Monitor conditions'])
    
    def generate_water_efficiency_report(self, field_data: Dict, 
                                        irrigation_history: List[Dict]) -> Dict:
        """
        Generate comprehensive water efficiency report.
        
        Args:
            field_data: Field information
            irrigation_history: Irrigation records
        
        Returns:
        Water efficiency report
        """
        if not irrigation_history:
            return {'error': 'No irrigation history available'}
        
        # Calculate metrics
        total_water = sum(r.get('amount', 0) for r in irrigation_history)
        avg_efficiency = np.mean([r.get('efficiency', 0.85) for r in irrigation_history])
        
        # Calculate yield per unit water (simplified)
        yield_per_water = field_data.get('estimated_yield', 0) / (total_water / 1000) if total_water > 0 else 0
        
        # Compare with benchmarks
        benchmark_efficiency = 0.85
        efficiency_score = (avg_efficiency / benchmark_efficiency) * 100
        
        return {
            'field_id': field_data.get('field_id'),
            'crop_type': field_data.get('crop_type'),
            'report_period': f"{len(irrigation_history)} irrigations",
            'total_water_used_liters': total_water,
            'total_water_used_cubic_meters': round(total_water / 1000, 2),
            'average_irrigation_efficiency': round(avg_efficiency, 2),
            'efficiency_score': round(efficiency_score, 1),
            'yield_per_cubic_meter': round(yield_per_water, 2),
            'benchmark_efficiency': benchmark_efficiency,
            'performance_rating': self._get_performance_rating(efficiency_score),
            'improvement_recommendations': self._get_improvement_recommendations(avg_efficiency),
            'generated_at': datetime.utcnow().isoformat()
        }
    
    def _get_performance_rating(self, score: float) -> str:
        """Get performance rating from efficiency score."""
        if score >= 110:
            return 'excellent'
        elif score >= 95:
            return 'very_good'
        elif score >= 85:
            return 'good'
        elif score >= 70:
            return 'fair'
        else:
            return 'needs_improvement'
    
    def _get_improvement_recommendations(self, efficiency: float) -> List[str]:
        """Get improvement recommendations based on efficiency."""
        if efficiency >= 0.90:
            return ['Maintain current practices', 'Share best practices with others']
        elif efficiency >= 0.80:
            return ['Fine-tune irrigation timing', 'Consider precision irrigation']
        elif efficiency >= 0.70:
            return ['Upgrade irrigation equipment', 'Implement soil moisture sensors']
        else:
            return ['Complete irrigation system audit', 'Invest in modern irrigation technology', 'Consider crop rotation']
