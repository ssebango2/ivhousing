"""
Net monthly cost modeling engine

Calculates true monthly cost including base rent, parking, and estimated utilities.
"""
from typing import Dict, Optional


class CostModel:
    """
    Calculates net monthly cost for housing listings.
    
    Net Cost = Base Rent + Parking Cost + Estimated Utilities (if not included)
    """
    
    # IV-specific utility estimates (monthly averages)
    DEFAULT_UTILITY_ESTIMATES = {
        'low': 80,      # Minimal usage
        'medium': 120,  # Average usage
        'high': 180     # High usage
    }
    
    def __init__(self, utility_estimate_level: str = 'medium'):
        """
        Initialize cost model.
        
        Args:
            utility_estimate_level: 'low', 'medium', or 'high'
        """
        self.utility_estimate = self.DEFAULT_UTILITY_ESTIMATES.get(
            utility_estimate_level, 
            self.DEFAULT_UTILITY_ESTIMATES['medium']
        )
    
    def calculate_net_cost(
        self, 
        base_rent: Optional[float],
        extracted_fields: Optional[Dict],
        custom_utility_estimate: Optional[float] = None
    ) -> Dict:
        """
        Calculate net monthly cost.
        
        Returns:
            Dictionary with:
            - net_cost: Total monthly cost
            - base_rent: Base rent amount
            - parking_cost: Parking cost
            - utilities_cost: Utilities cost (estimated or actual)
            - utilities_included: Whether utilities are included
            - breakdown: Detailed breakdown for transparency
        """
        if base_rent is None:
            base_rent = 0.0
        
        # Extract parking cost
        parking_cost = 0.0
        if extracted_fields and 'parking_cost' in extracted_fields:
            parking_data = extracted_fields['parking_cost']
            if isinstance(parking_data, dict) and 'value' in parking_data:
                try:
                    parking_cost = float(parking_data['value'])
                except (ValueError, TypeError):
                    parking_cost = 0.0
        
        # Determine utilities cost
        utilities_included = False
        utilities_cost = 0.0
        
        if extracted_fields and 'utilities' in extracted_fields:
            utilities_data = extracted_fields['utilities']
            if isinstance(utilities_data, dict) and 'value' in utilities_data:
                utilities_value = utilities_data['value']
                if utilities_value == 'included':
                    utilities_included = True
                    utilities_cost = 0.0
                elif utilities_value == 'not_included':
                    utilities_included = False
                    # Use custom estimate if provided, otherwise use default
                    utilities_cost = custom_utility_estimate or self.utility_estimate
                elif utilities_value == 'partial':
                    utilities_included = False
                    # Partial inclusion - estimate half
                    utilities_cost = (custom_utility_estimate or self.utility_estimate) * 0.5
        else:
            # Unknown utilities status - estimate conservatively
            utilities_included = False
            utilities_cost = custom_utility_estimate or self.utility_estimate
        
        net_cost = base_rent + parking_cost + utilities_cost
        
        return {
            'net_cost': round(net_cost, 2),
            'base_rent': round(base_rent, 2),
            'parking_cost': round(parking_cost, 2),
            'utilities_cost': round(utilities_cost, 2),
            'utilities_included': utilities_included,
            'utilities_estimated': not utilities_included,
            'breakdown': {
                'base_rent': base_rent,
                'parking': parking_cost,
                'utilities': utilities_cost
            }
        }
    
    def update_utility_estimate(self, level: str):
        """Update utility estimate level"""
        if level in self.DEFAULT_UTILITY_ESTIMATES:
            self.utility_estimate = self.DEFAULT_UTILITY_ESTIMATES[level]

