# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Stock Location Extensions for Mobile Warehouses
Extends stock locations to support vehicle-based inventory management.
"""

from odoo import api, fields, models, _


class StockLocation(models.Model):
    """Extend stock location to support vehicle associations."""
    _inherit = 'stock.location'

    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        string='Associated Vehicle',
        help="Vehicle associated with this mobile warehouse location"
    )
    
    is_vehicle_location = fields.Boolean(
        string='Vehicle Location',
        compute='_compute_is_vehicle_location',
        store=True,
        help="This location is associated with a vehicle"
    )
    
    vehicle_disposition_status = fields.Selection(
        related='vehicle_id.disposition_status',
        string='Vehicle Status',
        readonly=True
    )
    
    vehicle_weight_utilization = fields.Float(
        related='vehicle_id.weight_utilization',
        string='Weight Utilization (%)',
        readonly=True
    )
    
    vehicle_volume_utilization = fields.Float(
        related='vehicle_id.volume_utilization',
        string='Volume Utilization (%)',
        readonly=True
    )

    @api.depends('vehicle_id')
    def _compute_is_vehicle_location(self):
        """Compute if this is a vehicle location."""
        for location in self:
            location.is_vehicle_location = bool(location.vehicle_id)

    def action_view_vehicle(self):
        """Open associated vehicle form."""
        self.ensure_one()
        if not self.vehicle_id:
            return
            
        return {
            'type': 'ir.actions.act_window',
            'name': _('Associated Vehicle'),
            'res_model': 'fleet.vehicle',
            'res_id': self.vehicle_id.id,
            'view_mode': 'form',
            'target': 'current',
        }
