# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Disposition Order Management
Core model for managing vehicle disposition orders and routes.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class DispositionOrder(models.Model):
    """Main model for disposition orders."""
    _name = 'disposition.order'
    _description = 'Disposition Order'
    _order = 'scheduled_date desc, name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(
        string='Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)
    
    # Vehicle and route information
    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        string='Vehicle',
        required=True,
        domain="[('is_mobile_warehouse', '=', True)]"
    )
    
    driver_id = fields.Many2one(
        'res.partner',
        string='Driver',
        domain="[('is_company', '=', False)]"
    )
    
    route_id = fields.Many2one(
        'disposition.route',
        string='Route',
        help="Associated route for this disposition"
    )
    
    # Scheduling
    scheduled_date = fields.Datetime(
        string='Scheduled Date',
        required=True,
        default=fields.Datetime.now
    )
    
    actual_start_date = fields.Datetime(
        string='Actual Start Date',
        readonly=True
    )
    
    actual_end_date = fields.Datetime(
        string='Actual End Date',
        readonly=True
    )
    
    # Load information
    estimated_distance = fields.Float(
        string='Estimated Distance (km)',
        help="Total estimated distance for this disposition"
    )
    
    estimated_duration = fields.Float(
        string='Estimated Duration (hours)',
        help="Total estimated duration for this disposition"
    )
    
    # Lines
    order_line_ids = fields.One2many(
        'disposition.order.line',
        'order_id',
        string='Disposition Lines'
    )
    
    # Computed fields
    total_weight = fields.Float(
        string='Total Weight (kg)',
        compute='_compute_totals',
        store=True
    )
    
    total_volume = fields.Float(
        string='Total Volume (m³)',
        compute='_compute_totals',
        store=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create disposition order with sequence."""
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('disposition.order') or _('New')
        return super().create(vals_list)

    @api.depends('order_line_ids.weight', 'order_line_ids.volume')
    def _compute_totals(self):
        """Compute total weights and volumes."""
        for order in self:
            order.total_weight = sum(order.order_line_ids.mapped('weight'))
            order.total_volume = sum(order.order_line_ids.mapped('volume'))

    def action_confirm(self):
        """Confirm the disposition order."""
        self.ensure_one()
        if not self.order_line_ids:
            raise ValidationError(_("Cannot confirm disposition without lines."))
        self.state = 'confirmed'
        # Assign disposition to pickings
        for line in self.order_line_ids:
            if line.picking_id:
                line.picking_id.disposition_id = self.id

    def action_start(self):
        """Start the disposition."""
        self.ensure_one()
        self.state = 'in_progress'
        self.actual_start_date = fields.Datetime.now()
        self.vehicle_id.disposition_status = 'in_transit'

    def action_done(self):
        """Mark disposition as done."""
        self.ensure_one()
        self.state = 'done'
        self.actual_end_date = fields.Datetime.now()
        self.vehicle_id.disposition_status = 'available'
        # Mark pickings as done or delivered? 
        # Usually pickings are validated separately, but we could trigger something here.
        # For now, just keep the disposition status.

    def action_cancel(self):
        """Cancel the disposition."""
        self.ensure_one()
        self.state = 'cancelled'
        self.vehicle_id.disposition_status = 'available'
        # Unlink pickings
        for line in self.order_line_ids:
            if line.picking_id:
                line.picking_id.disposition_id = False


class DispositionOrderLine(models.Model):
    """Disposition order lines representing stops/pickings."""
    _name = 'disposition.order.line'
    _description = 'Disposition Order Line'
    _order = 'sequence, id'

    order_id = fields.Many2one(
        'disposition.order',
        string='Disposition Order',
        required=True,
        ondelete='cascade'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help="Order of operations in the route"
    )
    
    picking_id = fields.Many2one(
        'stock.picking',
        string='Delivery Order',
        required=True,
        domain="[('state', 'in', ('assigned', 'confirmed')), ('disposition_id', '=', False)]"
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        related='picking_id.partner_id',
        store=True,
        readonly=True
    )
    
    partner_address = fields.Text(
        string='Address',
        compute='_compute_partner_address',
        store=True
    )
    
    # Weight and volume
    weight = fields.Float(
        string='Weight (kg)',
        compute='_compute_weight_volume',
        store=True
    )
    
    volume = fields.Float(
        string='Volume (m³)',
        compute='_compute_weight_volume',
        store=True
    )
    
    # Scheduling
    scheduled_time = fields.Datetime(
        string='Scheduled Time',
        help="Planned time for this delivery"
    )
    
    actual_time = fields.Datetime(
        string='Actual Time',
        help="Actual time when delivery was completed"
    )
    
    # Status
    state = fields.Selection([
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='pending', related='picking_id.state', readonly=True)

    @api.depends('partner_id')
    def _compute_partner_address(self):
        """Compute partner address."""
        for line in self:
            if line.partner_id:
                line.partner_address = line.partner_id._display_address()
            else:
                line.partner_address = False

    @api.depends('picking_id', 'picking_id.shipping_weight', 'picking_id.shipping_volume')
    def _compute_weight_volume(self):
        """Compute weight and volume from picking."""
        for line in self:
            if line.picking_id:
                # Assuming stock.picking has shipping_weight/volume or we compute from moves
                # If stock.picking doesn't have these fields by default, we might need to compute them
                # from move_lines.product_id.weight * qty
                line.weight = line.picking_id.shipping_weight if hasattr(line.picking_id, 'shipping_weight') else sum(m.product_id.weight * m.product_uom_qty for m in line.picking_id.move_ids)
                line.volume = line.picking_id.shipping_volume if hasattr(line.picking_id, 'shipping_volume') else sum(m.product_id.volume * m.product_uom_qty for m in line.picking_id.move_ids)
            else:
                line.weight = 0.0
                line.volume = 0.0


class DispositionRoute(models.Model):
    """Route model for disposition planning."""
    _name = 'disposition.route'
    _description = 'Disposition Route'
    _order = 'name'

    name = fields.Char(
        string='Route Name',
        required=True
    )
    
    description = fields.Text(
        string='Description'
    )
    
    waypoint_ids = fields.One2many(
        'disposition.route.waypoint',
        'route_id',
        string='Waypoints'
    )
    
    total_distance = fields.Float(
        string='Total Distance (km)',
        compute='_compute_totals',
        store=True
    )
    
    estimated_duration = fields.Float(
        string='Estimated Duration (hours)',
        compute='_compute_totals',
        store=True
    )

    @api.depends('waypoint_ids.distance', 'waypoint_ids.duration')
    def _compute_totals(self):
        """Compute total distance and duration."""
        for route in self:
            route.total_distance = sum(route.waypoint_ids.mapped('distance'))
            route.estimated_duration = sum(route.waypoint_ids.mapped('duration'))


class DispositionRouteWaypoint(models.Model):
    """Waypoints for disposition routes."""
    _name = 'disposition.route.waypoint'
    _description = 'Disposition Route Waypoint'
    _order = 'route_id, sequence'

    route_id = fields.Many2one(
        'disposition.route',
        string='Route',
        required=True,
        ondelete='cascade'
    )
    
    sequence = fields.Integer(
        string='Sequence',
        default=10
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Location',
        required=True
    )
    
    distance = fields.Float(
        string='Distance to Next (km)',
        help="Distance from this waypoint to the next"
    )
    
    duration = fields.Float(
        string='Duration to Next (hours)',
        help="Estimated travel time to next waypoint"
    )
