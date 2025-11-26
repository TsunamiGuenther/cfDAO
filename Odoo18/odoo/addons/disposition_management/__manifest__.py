# -*- coding: utf-8 -*-
{
    'name': 'Disposition Management',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Fleet',
    'summary': 'Advanced Fleet Disposition with Mobile Warehouse Management',
    'description': """
Disposition Management
======================

Advanced disposition system that integrates fleet management with warehouse operations.

Key Features:
-------------
* **Mobile Warehouses**: Trucks and Trailers as stock locations
* **FIFO/LIFO Support**: Full inventory management on vehicles
* **Real-time Tracking**: Live inventory status on moving vehicles
* **Route Optimization**: Based on current vehicle load and capacity
* **Integrated Planning**: Seamless connection between sales, stock, and fleet

Mobile Warehouse Concept:
-------------------------
* Trucks and Trailers become stock locations
* Full inventory tracking with lot/serial numbers
* Automatic FIFO/LIFO/FEFO strategies
* Real-time stock levels and valuation
* Complete traceability from warehouse to delivery

Integration:
------------
* Fleet Management (requires fleet_vehicle_types_extended)
* Stock/Warehouse Management
* Sales Orders and Delivery
* Purchase Orders and Receipts
* Route Planning and Optimization

Technical Features:
------------------
* Automatic location creation for truck/trailer vehicles
* Stock moves between warehouse and vehicles
* Vehicle capacity management
* Load optimization algorithms
* Disposition dashboard and reporting
    """,
    'author': 'TsunamiGuenther',
    'website': 'https://www.odoo.com',
    'license': 'LGPL-3',
    'depends': [
        'fleet_vehicle_types_extended',
        'stock',
        'sale_management',
        'purchase',
        'delivery',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/stock_location_data.xml',
        'views/fleet_vehicle_views.xml',
        'views/stock_location_views.xml',
        'views/disposition_views.xml',
        'views/stock_picking_views.xml',
        'views/menus.xml',
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 95,
}
