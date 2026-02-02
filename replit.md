# AutoPremium - Car Dealership Website

## Overview

AutoPremium is a Brazilian online car dealership web application built with Flask. The application showcases vehicles for sale with a modern, responsive interface. It serves as a catalog platform where users can browse available cars with details like pricing, year, and descriptions. The site is designed in Portuguese (Brazilian) targeting the Brazilian automotive market.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
- **Flask** serves as the web framework, chosen for its simplicity and lightweight nature
- Python-based backend with server-side rendering using Jinja2 templates
- Static asset serving configured for car images from the `attached_assets` directory

### Frontend Architecture
- Server-rendered HTML templates located in `templates/` directory
- **Tailwind CSS** via CDN for utility-first styling
- **Font Awesome** icons for UI elements
- Responsive design with mobile-first approach

### Data Layer
- Currently uses in-memory mock data (Python list of dictionaries)
- Car data structure includes: id, name, price, year, image filename, and details
- No database integration yet - data is hardcoded in `main.py`

### Routing Structure
- `/` - Main index page displaying car catalog
- `/assets/<filename>` - Static file serving for car images

### Design Patterns
- Template inheritance ready (base HTML structure in index.html)
- Separation of concerns: routes in main.py, presentation in templates

## External Dependencies

### CDN Services
- **Tailwind CSS** (cdn.tailwindcss.com) - Styling framework
- **Font Awesome** (cdnjs.cloudflare.com) - Icon library

### Static Assets
- Car images stored in `attached_assets/` directory
- Images served via custom Flask route

### Python Dependencies
- **Flask** - Web framework (primary dependency)