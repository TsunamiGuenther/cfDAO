# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Partner Extensions for Fleet Vehicle Types
Extends the res.partner model to support truck and trailer change plans.
"""

# pylint: disable=import-error,no-name-in-module
from odoo import fields, models


class ResPartner(models.Model):
    """Extends partner model to support truck and trailer change plans."""
    _inherit = 'res.partner'

    # Add new fields for truck and trailer change plans
    plan_to_change_truck = fields.Boolean(
        'Plan To Change Truck',
        default=False,
        help="Check this box if the partner plans to change their truck."
    )
    plan_to_change_trailer = fields.Boolean(
        'Plan To Change Trailer',
        default=False,
        help="Check this box if the partner plans to change their trailer."
    )
