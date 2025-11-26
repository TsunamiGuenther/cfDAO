# -*- coding: utf-8 -*-
{
    'name': 'Fleet Vehicle Types Extended',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Fleet',
    'summary': 'Extend Fleet Vehicle Types with Truck and Trailer',
    'description': """
Fleet Vehicle Types Extended
============================

This module extends the Fleet application by adding new vehicle types:
- Truck
- Trailer

Features:
---------
* Adds 'Truck' and 'Trailer' to vehicle type selection
* Extends partner fields with plan_to_change_truck and plan_to_change_trailer
* Updates all related business logic to support new vehicle types
* Maintains compatibility with existing Fleet functionality

Installation:
-------------
Simply install this module and the new vehicle types will be available
in the Fleet application.
    """,
    'author': 'TsunamiGuenther',
    'website': '',
    'license': 'LGPL-3',
    'depends': ['fleet'],
    'data': [
        'security/ir.model.access.csv',
    ],
    'demo': [],
    'installable': True,
    'auto_install': False,
    'application': False,
}
