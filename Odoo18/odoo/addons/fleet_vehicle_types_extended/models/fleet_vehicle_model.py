# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Fleet Vehicle Model Extensions
Extends the fleet.vehicle.model to support truck and trailer vehicle types.
"""

# pylint: disable=import-error,no-name-in-module
from odoo import fields, models


class FleetVehicleModel(models.Model):
    """Extends fleet vehicle model to support truck and trailer types."""
    _inherit = 'fleet.vehicle.model'

    # Extend vehicle_type selection with truck and trailer
    vehicle_type = fields.Selection(
        selection_add=[('truck', 'Truck'), ('trailer', 'Trailer')],
        ondelete={'truck': 'cascade', 'trailer': 'cascade'}
    )
    
     # Add new field for container capacity
    container_capacity = fields.Selection(
        selection=[
            ('20ft', '20-Fuß-Container'),
            ('40ft', '40-Fuß-Container')
        ],
        string='Ladekapazität-Container',
        help='Die maximale Containergröße, die das Fahrzeug laden kann.'
    )

    # Add new field for volume
    volume = fields.Float(
        string='Volumen (m³): ',
        help='Das Ladevolumen des Fahrzeugs in Kubikmetern.'
    )
    
    # Add new field for temperature
    temperatur = fields.Float(
        string='Temperatur (°C): ',
        help='Ladetemperatur in Grad Celsius.'
    )
        
