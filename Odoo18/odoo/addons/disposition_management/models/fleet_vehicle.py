# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Fleet Vehicle Extensions for Disposition Management
Extends fleet vehicles to support mobile warehouse functionality.
"""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetVehicle(models.Model):
    """Extend fleet vehicle to support mobile warehouse operations."""
    _inherit = 'fleet.vehicle'

    # Mobile warehouse fields
    is_mobile_warehouse = fields.Boolean(
        string='Mobile Warehouse',
        compute='_compute_is_mobile_warehouse',
        store=True,
        help="Automatically set for trucks and trailers to enable warehouse functionality"
    )
    
    stock_location_id = fields.Many2one(
        'stock.location',
        string='Stock Location',
        help="Associated stock location for this vehicle",
        readonly=True
    )
    
    # Capacity management
    max_weight_capacity = fields.Float(
        string='Max Weight Capacity (kg)',
        help="Maximum weight capacity in kilograms"
    )
    
    max_volume_capacity = fields.Float(
        string='Max Volume Capacity (m³)',
        help="Maximum volume capacity in cubic meters"
    )
    
    current_weight_load = fields.Float(
        string='Current Weight Load (kg)',
        compute='_compute_current_load',
        store=True,
        help="Current weight load based on stock in this vehicle"
    )
    
    current_volume_load = fields.Float(
        string='Current Volume Load (m³)',
        compute='_compute_current_load',
        store=True,
        help="Current volume load based on stock in this vehicle"
    )
    
    weight_utilization = fields.Float(
        string='Weight Utilization (%)',
        compute='_compute_utilization',
        store=True
    )
    
    volume_utilization = fields.Float(
        string='Volume Utilization (%)',
        compute='_compute_utilization',
        store=True
    )
    
    # Status fields
    disposition_status = fields.Selection([
        ('available', 'Available'),
        ('loading', 'Loading'),
        ('in_transit', 'In Transit'),
        ('unloading', 'Unloading'),
        ('maintenance', 'Maintenance'),
    ], string='Disposition Status', default='available')
    
    current_route_id = fields.Many2one(
        'disposition.route',
        string='Current Route',
        help="Current active route for this vehicle"
    )
    
    # Truck-Trailer Combination fields
    attached_trailer_id = fields.Many2one(
        'fleet.vehicle',
        string='Attached Trailer',
        domain="[('model_id.vehicle_type', '=', 'trailer'), ('attached_truck_id', '=', False)]",
        help="Trailer currently attached to this truck"
    )
    
    attached_truck_id = fields.Many2one(
        'fleet.vehicle',
        string='Attached Truck',
        domain="[('model_id.vehicle_type', '=', 'truck')]",
        help="Truck currently pulling this trailer"
    )
    
    is_combined_unit = fields.Boolean(
        string='Combined Unit',
        compute='_compute_combination_status',
        store=True,
        help="This vehicle is part of a truck-trailer combination"
    )
    
    combination_partner_id = fields.Many2one(
        'fleet.vehicle',
        compute='_compute_combination_status',
        store=True,
        help="The other vehicle in this combination"
    )
    
    # Combined capacity (only for trucks with trailers)
    combined_max_weight_capacity = fields.Float(
        string='Combined Weight Capacity (kg)',
        compute='_compute_combined_capacity',
        store=True,
        help="Total capacity when truck and trailer are combined"
    )
    
    combined_max_volume_capacity = fields.Float(
        string='Combined Volume Capacity (m³)',
        compute='_compute_combined_capacity',
        store=True,
        help="Total volume when truck and trailer are combined"
    )
    
    # Effective capacity (used for calculations)
    effective_max_weight_capacity = fields.Float(
        string='Effective Weight Capacity (kg)',
        compute='_compute_effective_capacity',
        store=True,
        help="Current effective capacity (individual or combined)"
    )
    
    effective_max_volume_capacity = fields.Float(
        string='Effective Volume Capacity (m³)',
        compute='_compute_effective_capacity',
        store=True,
        help="Current effective volume (individual or combined)"
    )

    @api.depends('model_id.vehicle_type')
    def _compute_is_mobile_warehouse(self):
        """Automatically enable mobile warehouse for trucks and trailers."""
        for vehicle in self:
            vehicle.is_mobile_warehouse = vehicle.model_id.vehicle_type in ('truck', 'trailer')

    @api.depends('attached_trailer_id', 'attached_truck_id')
    def _compute_combination_status(self):
        """Compute combination status and partner."""
        for vehicle in self:
            if vehicle.attached_trailer_id:
                vehicle.is_combined_unit = True
                vehicle.combination_partner_id = vehicle.attached_trailer_id
            elif vehicle.attached_truck_id:
                vehicle.is_combined_unit = True
                vehicle.combination_partner_id = vehicle.attached_truck_id
            else:
                vehicle.is_combined_unit = False
                vehicle.combination_partner_id = False

    @api.depends('attached_trailer_id', 'attached_trailer_id.max_weight_capacity', 
                 'attached_trailer_id.max_volume_capacity', 'max_weight_capacity', 'max_volume_capacity')
    def _compute_combined_capacity(self):
        """Compute combined capacity for truck-trailer combinations."""
        for vehicle in self:
            if vehicle.model_id.vehicle_type == 'truck' and vehicle.attached_trailer_id:
                # Truck + Trailer capacity
                vehicle.combined_max_weight_capacity = (
                    vehicle.max_weight_capacity + vehicle.attached_trailer_id.max_weight_capacity
                )
                vehicle.combined_max_volume_capacity = (
                    vehicle.max_volume_capacity + vehicle.attached_trailer_id.max_volume_capacity
                )
            else:
                vehicle.combined_max_weight_capacity = 0.0
                vehicle.combined_max_volume_capacity = 0.0

    @api.depends('combined_max_weight_capacity', 'combined_max_volume_capacity',
                 'max_weight_capacity', 'max_volume_capacity', 'is_combined_unit')
    def _compute_effective_capacity(self):
        """Compute effective capacity (combined if available, otherwise individual)."""
        for vehicle in self:
            if vehicle.model_id.vehicle_type == 'truck' and vehicle.attached_trailer_id:
                # Use combined capacity for trucks with trailers
                vehicle.effective_max_weight_capacity = vehicle.combined_max_weight_capacity
                vehicle.effective_max_volume_capacity = vehicle.combined_max_volume_capacity
            elif vehicle.model_id.vehicle_type == 'trailer' and vehicle.attached_truck_id:
                # Trailers attached to trucks don't have individual effective capacity
                vehicle.effective_max_weight_capacity = 0.0
                vehicle.effective_max_volume_capacity = 0.0
            else:
                # Use individual capacity
                vehicle.effective_max_weight_capacity = vehicle.max_weight_capacity
                vehicle.effective_max_volume_capacity = vehicle.max_volume_capacity

    @api.depends('stock_location_id', 'stock_location_id.quant_ids')
    def _compute_current_load(self):
        """Compute current weight and volume load based on stock."""
        for vehicle in self:
            if not vehicle.stock_location_id:
                vehicle.current_weight_load = 0.0
                vehicle.current_volume_load = 0.0
                continue
                
            quants = vehicle.stock_location_id.quant_ids.filtered(
                lambda q: q.quantity > 0 and q.product_id.type == 'product'
            )
            
            total_weight = sum(
                quant.quantity * quant.product_id.weight
                for quant in quants
            )
            total_volume = sum(
                quant.quantity * quant.product_id.volume
                for quant in quants
            )
            
            vehicle.current_weight_load = total_weight
            vehicle.current_volume_load = total_volume

    @api.depends('current_weight_load', 'current_volume_load', 
                 'effective_max_weight_capacity', 'effective_max_volume_capacity')
    def _compute_utilization(self):
        """Compute utilization percentages based on effective capacity."""
        for vehicle in self:
            if vehicle.effective_max_weight_capacity > 0:
                vehicle.weight_utilization = (
                    vehicle.current_weight_load / vehicle.effective_max_weight_capacity * 100
                )
            else:
                vehicle.weight_utilization = 0.0
                
            if vehicle.effective_max_volume_capacity > 0:
                vehicle.volume_utilization = (
                    vehicle.current_volume_load / vehicle.effective_max_volume_capacity * 100
                )
            else:
                vehicle.volume_utilization = 0.0

    @api.model_create_multi
    def create(self, vals_list):
        """Create vehicle and associated stock location if mobile warehouse."""
        vehicles = super().create(vals_list)
        for vehicle in vehicles:
            if vehicle.is_mobile_warehouse:
                vehicle._create_stock_location()
        return vehicles

    def _create_stock_location(self):
        """Create associated stock location for mobile warehouse vehicles."""
        self.ensure_one()
        if self.stock_location_id:
            return
            
        # Find or create parent location for vehicles
        parent_location = self.env['stock.location'].search([
            ('name', '=', 'Vehicles'),
            ('usage', '=', 'view')
        ], limit=1)
        
        if not parent_location:
            # Create parent location
            warehouse = self.env['stock.warehouse'].search([
                ('company_id', '=', self.company_id.id or self.env.company.id)
            ], limit=1)
            if not warehouse:
                warehouse = self.env['stock.warehouse'].search([], limit=1)
                
            parent_location = self.env['stock.location'].create({
                'name': 'Vehicles',
                'usage': 'view',
                'location_id': warehouse.lot_stock_id.id if warehouse else False,
                'company_id': self.company_id.id or self.env.company.id,
            })

        # Create vehicle-specific location
        location_name = f"{self.model_id.display_name} - {self.license_plate or self.name}"
        location = self.env['stock.location'].create({
            'name': location_name,
            'usage': 'internal',
            'location_id': parent_location.id,
            'company_id': self.company_id.id or self.env.company.id,
            'vehicle_id': self.id,
            'removal_strategy_id': self._get_default_removal_strategy().id,
        })
        
        self.stock_location_id = location.id

    def _get_default_removal_strategy(self):
        """Get default removal strategy (FIFO) for vehicle locations."""
        strategy = self.env['product.removal'].search([
            ('method', '=', 'fifo')
        ], limit=1)
        if not strategy:
            # Create FIFO strategy if it doesn't exist
            strategy = self.env['product.removal'].create({
                'name': 'FIFO (First In, First Out)',
                'method': 'fifo',
            })
        return strategy

    @api.constrains('max_weight_capacity', 'max_volume_capacity')
    def _check_capacity(self):
        """Validate capacity values."""
        for vehicle in self:
            if vehicle.max_weight_capacity < 0:
                raise ValidationError(_("Weight capacity cannot be negative."))
            if vehicle.max_volume_capacity < 0:
                raise ValidationError(_("Volume capacity cannot be negative."))

    @api.constrains('attached_trailer_id', 'attached_truck_id')
    def _check_combination_logic(self):
        """Validate truck-trailer combination logic."""
        for vehicle in self:
            # Trucks can only attach trailers
            if vehicle.model_id.vehicle_type == 'truck' and vehicle.attached_truck_id:
                raise ValidationError(_("Trucks cannot be attached to other trucks."))
            
            # Trailers can only be attached to trucks
            if vehicle.model_id.vehicle_type == 'trailer' and vehicle.attached_trailer_id:
                raise ValidationError(_("Trailers cannot attach other trailers."))
            
            # Prevent circular references
            if vehicle.attached_trailer_id and vehicle.attached_trailer_id.attached_truck_id != vehicle:
                # Auto-update the reverse relationship
                vehicle.attached_trailer_id.attached_truck_id = vehicle
            
            if vehicle.attached_truck_id and vehicle.attached_truck_id.attached_trailer_id != vehicle:
                # Auto-update the reverse relationship
                vehicle.attached_truck_id.attached_trailer_id = vehicle

    def action_attach_trailer(self):
        """Open wizard to attach a trailer to this truck."""
        self.ensure_one()
        if self.model_id.vehicle_type != 'truck':
            raise ValidationError(_("Only trucks can attach trailers."))
            
        return {
            'type': 'ir.actions.act_window',
            'name': _('Attach Trailer'),
            'res_model': 'fleet.vehicle',
            'view_mode': 'tree,form',
            'domain': [
                ('model_id.vehicle_type', '=', 'trailer'),
                ('attached_truck_id', '=', False),
                ('disposition_status', '=', 'available')
            ],
            'target': 'new',
            'context': {
                'search_default_available': 1,
                'attach_to_truck_id': self.id,
            }
        }

    def action_detach_trailer(self):
        """Detach the current trailer from this truck."""
        self.ensure_one()
        if self.attached_trailer_id:
            trailer = self.attached_trailer_id
            self.attached_trailer_id = False
            trailer.attached_truck_id = False
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _('Trailer %s has been detached.') % trailer.name,
                    'type': 'success',
                }
            }

    def action_attach_to_truck(self):
        """Open wizard to attach this trailer to a truck."""
        self.ensure_one()
        if self.model_id.vehicle_type != 'trailer':
            raise ValidationError(_("Only trailers can be attached to trucks."))
            
        return {
            'type': 'ir.actions.act_window',
            'name': _('Attach to Truck'),
            'res_model': 'fleet.vehicle',
            'view_mode': 'tree,form',
            'domain': [
                ('model_id.vehicle_type', '=', 'truck'),
                ('attached_trailer_id', '=', False),
                ('disposition_status', '=', 'available')
            ],
            'target': 'new',
            'context': {
                'search_default_available': 1,
                'attach_trailer_id': self.id,
            }
        }

    def action_detach_from_truck(self):
        """Detach this trailer from its current truck."""
        self.ensure_one()
        if self.attached_truck_id:
            truck = self.attached_truck_id
            self.attached_truck_id = False
            truck.attached_trailer_id = False
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _('Detached from truck %s.') % truck.name,
                    'type': 'success',
                }
            }

    def action_view_stock(self):
        """Open stock view for this vehicle location."""
        self.ensure_one()
        if not self.stock_location_id:
            return
            
        return {
            'type': 'ir.actions.act_window',
            'name': _('Vehicle Stock'),
            'res_model': 'stock.quant',
            'view_mode': 'tree,form',
            'domain': [('location_id', '=', self.stock_location_id.id)],
            'context': {
                'search_default_internal_loc': 1,
                'search_default_productgroup': 1,
            }
        }

    def action_load_goods(self):
        """Start loading process for this vehicle."""
        self.ensure_one()
        self.disposition_status = 'loading'
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Load Goods'),
            'res_model': 'stock.picking',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_picking_type_id': self._get_loading_picking_type().id,
                'default_location_dest_id': self.stock_location_id.id,
                'default_vehicle_id': self.id,
            }
        }

    def action_unload_goods(self):
        """Start unloading process for this vehicle."""
        self.ensure_one()
        self.disposition_status = 'unloading'
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Unload Goods'),
            'res_model': 'stock.picking',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_picking_type_id': self._get_unloading_picking_type().id,
                'default_location_id': self.stock_location_id.id,
                'default_vehicle_id': self.id,
            }
        }

    def _get_loading_picking_type(self):
        """Get picking type for loading operations."""
        picking_type = self.env['stock.picking.type'].search([
            ('code', '=', 'internal'),
            ('name', 'ilike', 'load')
        ], limit=1)
        if not picking_type:
            picking_type = self.env['stock.picking.type'].search([
                ('code', '=', 'internal')
            ], limit=1)
        return picking_type

    def _get_unloading_picking_type(self):
        """Get picking type for unloading operations."""
        picking_type = self.env['stock.picking.type'].search([
            ('code', '=', 'internal'),
            ('name', 'ilike', 'unload')
        ], limit=1)
        if not picking_type:
            picking_type = self.env['stock.picking.type'].search([
                ('code', '=', 'internal')
            ], limit=1)
        return picking_type
