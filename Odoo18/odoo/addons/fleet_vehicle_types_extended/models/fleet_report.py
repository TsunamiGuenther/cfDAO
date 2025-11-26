# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Fleet Report Extensions for Vehicle Types
Extends the fleet.report model to support truck and trailer vehicle types.
"""

# pylint: disable=import-error,no-name-in-module
from odoo import fields, models


class FleetVehicleCostReport(models.Model):
    """Extends fleet vehicle cost report to support truck and trailer vehicle types."""
    _inherit = 'fleet.vehicle.cost.report'

    # Extend vehicle_type selection with truck and trailer
    vehicle_type = fields.Selection(
        selection_add=[('truck', 'Truck'), ('trailer', 'Trailer')],
        ondelete={'truck': 'cascade', 'trailer': 'cascade'},
        readonly=True
    )
