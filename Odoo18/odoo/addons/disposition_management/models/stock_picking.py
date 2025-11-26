# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Stock Picking Extensions for Vehicle Integration
Extends stock picking to support vehicle loading/unloading operations.
"""

from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class StockPicking(models.Model):
    """Extend stock picking for vehicle operations."""
    _inherit = 'stock.picking'

    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        string='Vehicle',
        help="Vehicle used for this operation"
    )
    
    is_vehicle_operation = fields.Boolean(
        string='Vehicle Operation',
        compute='_compute_is_vehicle_operation',
        store=True
    )

    disposition_id = fields.Many2one(
        'disposition.order',
        string='Disposition',
        readonly=True,
        copy=False
    )
    
    shipping_volume = fields.Float(
        string='Volume (m³)',
        compute='_compute_shipping_volume',
        store=True
    )

    @api.depends('move_ids.product_id', 'move_ids.product_uom_qty')
    def _compute_shipping_volume(self):
        for picking in self:
            picking.shipping_volume = sum(move.product_id.volume * move.product_uom_qty for move in picking.move_ids)

    def _compute_is_vehicle_operation(self):
        """Check if this is a vehicle-related operation."""
        for picking in self:
            picking.is_vehicle_operation = bool(
                picking.vehicle_id or 
                (picking.location_id and picking.location_id.vehicle_id) or
                (picking.location_dest_id and picking.location_dest_id.vehicle_id)
            )

    def action_create_disposition(self):
        """Create a disposition order from selected pickings."""
        # Check if pickings are already in a disposition
        if any(p.disposition_id for p in self):
            raise ValidationError(_("Some selected delivery orders are already assigned to a disposition."))
            
        # Create disposition order
        disposition = self.env['disposition.order'].create({
            # We don't set vehicle yet, user can set it in the form
        })
        
        # Create lines
        for picking in self:
            self.env['disposition.order.line'].create({
                'order_id': disposition.id,
                'picking_id': picking.id,
            })
            
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'disposition.order',
            'res_id': disposition.id,
            'view_mode': 'form',
            'target': 'current',
        }
