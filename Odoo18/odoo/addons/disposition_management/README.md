# Disposition Management

## Mobile Warehouse Management for Odoo 18

This module transforms trucks and trailers into mobile warehouses with full inventory management capabilities.

### Key Features:
- **Mobile Warehouses**: Trucks and trailers become stock locations
- **Truck-Trailer Combinations**: Support for sattelzug configurations with combined capacity
- **FIFO/LIFO Support**: Complete inventory strategies on vehicles  
- **Real-time Tracking**: Live inventory status on moving vehicles
- **Load Optimization**: Capacity management and utilization tracking
- **Integrated Planning**: Seamless connection with sales, purchase, and delivery

### Truck-Trailer System:
- **Trucks**: Sattelschlepper/Zugmaschine (with or without individual capacity)
- **Trailers**: Auflieger/Anhänger (high load capacity, no mobility alone)
- **Combined Units**: Truck + Trailer = Full capacity + mobility
- **Dynamic Capacity**: Automatic calculation based on current combination
- **Flexible Assignment**: Trucks can attach different trailers as needed

### Installation:
1. Requires `fleet_vehicle_types_extended` module
2. Install this module through Apps menu
3. Configure your trucks and trailers with capacity data
4. Use "Attach Trailer" / "Detach Trailer" buttons to create combinations
5. Start managing inventory on vehicles!

### Usage Examples:
- **Solo Truck**: Small capacity for direct deliveries
- **Solo Trailer**: Stationary storage in depot
- **Combined Unit**: Full capacity for long-distance transport
- **Flexible Operations**: Quickly reconfigure truck-trailer combinations

Developed by TsunamiGuenther for Odoo 18.0
