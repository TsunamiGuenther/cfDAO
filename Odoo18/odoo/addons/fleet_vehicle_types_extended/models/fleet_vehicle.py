# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Fleet Vehicle Extensions for Vehicle Types
Extends the fleet.vehicle model to support truck and trailer vehicle types
with complete business logic for driver changes and related functionality.
"""

# pylint: disable=import-error,no-name-in-module
from odoo import fields, models


class FleetVehicle(models.Model):
    """Extends fleet vehicle to support truck and trailer types with complete business logic."""
    _inherit = 'fleet.vehicle'

    # Add related fields for truck and trailer change plans
    plan_to_change_truck = fields.Boolean(
        related='driver_id.plan_to_change_truck',
        store=True,
        readonly=False,
        help="Indicates if the driver plans to change their truck."
    )
    plan_to_change_trailer = fields.Boolean(
        related='driver_id.plan_to_change_trailer',
        store=True,
        readonly=False,
        help="Indicates if the driver plans to change their trailer."
    )

    def create(self, vals_list):
        """Override create method to handle new vehicle types."""
        vehicles = super().create(vals_list)

        for vehicle, vals in zip(vehicles, vals_list):
            if 'future_driver_id' in vals and vals['future_driver_id']:
                state_waiting_list = self.env.ref('fleet.fleet_vehicle_state_waiting_list', raise_if_not_found=False)
                states = vehicle.mapped('state_id').ids
                if not state_waiting_list or state_waiting_list.id not in states:
                    future_driver = self.env['res.partner'].browse(vals['future_driver_id'])
                    self._update_driver_change_plan(vehicle.vehicle_type, future_driver, True)

        return vehicles

    def write(self, vals):
        """Override write method to handle new vehicle types."""
        result = super().write(vals)

        if 'future_driver_id' in vals and vals['future_driver_id']:
            state_waiting_list = self.env.ref('fleet.fleet_vehicle_state_waiting_list', raise_if_not_found=False)
            states = self.mapped('state_id').ids if 'state_id' not in vals else [vals['state_id']]
            if not state_waiting_list or state_waiting_list.id not in states:
                future_driver = self.env['res.partner'].browse(vals['future_driver_id'])
                for vehicle in self:
                    self._update_driver_change_plan(vehicle.vehicle_type, future_driver, True)

        return result

    def action_accept_driver_change(self):
        """Override to handle new vehicle types when accepting driver changes."""
        # Find all the vehicles of the same type for which the driver is the future_driver_id
        # remove their driver_id and close their history using current date
        vehicles = self.search([('driver_id', 'in', self.mapped('future_driver_id').ids), ('vehicle_type', '=', self.vehicle_type)])
        vehicles.write({'driver_id': False})

        for vehicle in self:
            self._update_driver_change_plan(vehicle.vehicle_type, vehicle.future_driver_id, False)
            vehicle.driver_id = vehicle.future_driver_id
            vehicle.future_driver_id = False

    def _update_driver_change_plan(self, vehicle_type, partner, plan_value):
        """Helper method to update the appropriate plan_to_change field based on vehicle type."""
        if not partner:
            return

        field_mapping = {
            'bike': 'plan_to_change_bike',
            'car': 'plan_to_change_car',
            'truck': 'plan_to_change_truck',
            'trailer': 'plan_to_change_trailer',
        }

        field_name = field_mapping.get(vehicle_type)
        if field_name:
            partner.sudo().write({field_name: plan_value})
