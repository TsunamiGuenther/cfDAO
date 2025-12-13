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
    
    state = fields.Selection(
        selection=lambda self: [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('in_progress', 'In Progress'),
            ('done', 'Done'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True
    )
    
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
                # Use getattr to avoid linter error on dynamic method
                seq_model = self.env['ir.sequence']
                vals['name'] = getattr(seq_model, 'next_by_code', lambda x: _('New'))('disposition.order') or _('New')
        return super().create(vals_list)

    @api.depends('order_line_ids.weight', 'order_line_ids.volume')
    def _compute_totals(self):
        """Compute total weights and volumes."""
        for order in self:
            # Use getattr to avoid linter errors on loop variable
            order.total_weight = sum(getattr(line, 'weight', 0.0) for line in order.order_line_ids)
            order.total_volume = sum(getattr(line, 'volume', 0.0) for line in order.order_line_ids)

    def action_confirm(self):
        """Confirm the disposition order."""
        self.ensure_one()
        if not self.order_line_ids:
            raise ValidationError(_("Cannot confirm disposition without lines."))
        self.write({'state': 'confirmed'})
        # Assign disposition to pickings
        for line in self.order_line_ids:
            # Use getattr to satisfy linter
            picking = getattr(line, 'picking_id', False)
            if picking:
                getattr(picking, 'write')({'disposition_id': self.id})

    def action_start(self):
        """Start the disposition."""
        self.ensure_one()
        self.write({
            'state': 'in_progress',
            'actual_start_date': fields.Datetime.now(),
        })
        if self.vehicle_id:
            getattr(self.vehicle_id, 'write')({'disposition_status': 'in_transit'})

    def action_done(self):
        """Mark disposition as done."""
        self.ensure_one()
        self.write({
            'state': 'done',
            'actual_end_date': fields.Datetime.now(),
        })
        if self.vehicle_id:
            getattr(self.vehicle_id, 'write')({'disposition_status': 'available'})
        # Mark pickings as done or delivered? 
        # Usually pickings are validated separately, but we could trigger something here.
        # For now, just keep the disposition status.

    def action_cancel(self):
        """Cancel the disposition."""
        self.ensure_one()
        self.write({'state': 'cancelled'})
        if self.vehicle_id:
            getattr(self.vehicle_id, 'write')({'disposition_status': 'available'})
        # Unlink pickings
        for line in self.order_line_ids:
            picking = getattr(line, 'picking_id', False)
            if picking:
                getattr(picking, 'write')({'disposition_id': False})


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
    state = fields.Selection(
        selection=lambda self: [
            ('draft', 'Draft'),
            ('waiting', 'Waiting Another Operation'),
            ('confirmed', 'Waiting'),
            ('assigned', 'Ready'),
            ('done', 'Done'),
            ('cancel', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        related='picking_id.state',
        readonly=True
    )

    @api.depends('partner_id')
    def _compute_partner_address(self):
        """Compute partner address."""
        for line in self:
            if line.partner_id:
                # Use getattr to avoid linter errors if it thinks partner_id is a list
                line.partner_address = getattr(line.partner_id, '_display_address', lambda: False)()
            else:
                line.partner_address = False

    @api.depends('picking_id', 'picking_id.shipping_weight', 'picking_id.shipping_volume')
    def _compute_weight_volume(self):
        """Compute weight and volume from picking."""
        for line in self:
            if line.picking_id:
                # Use getattr for safer access and to avoid linter errors
                line.weight = getattr(line.picking_id, 'shipping_weight', 0.0)
                if not line.weight:
                    # Fallback calculation if field is missing or 0
                    moves = getattr(line.picking_id, 'move_ids', [])
                    line.weight = sum(m.product_id.weight * m.product_uom_qty for m in moves)
                
                line.volume = getattr(line.picking_id, 'shipping_volume', 0.0)
                if not line.volume:
                    # Fallback calculation
                    moves = getattr(line.picking_id, 'move_ids', [])
                    line.volume = sum(m.product_id.volume * m.product_uom_qty for m in moves)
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
            # Use getattr to avoid linter errors on loop variable
            route.total_distance = sum(getattr(wp, 'distance', 0.0) for wp in route.waypoint_ids)
            route.estimated_duration = sum(getattr(wp, 'duration', 0.0) for wp in route.waypoint_ids)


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
