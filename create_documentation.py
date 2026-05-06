#!/usr/bin/env python3
"""
Generate GeoMatchSystem Architecture Documentation as .docx
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_heading_with_color(doc, text, level, color_rgb=None):
    """Add a heading with optional color"""
    heading = doc.add_heading(text, level=level)
    if color_rgb:
        for run in heading.runs:
            run.font.color.rgb = RGBColor(*color_rgb)
    return heading

def shade_cell(cell, color):
    """Shade a table cell with color"""
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), color)
    cell._element.get_or_add_tcPr().append(shading_elm)

def create_documentation():
    doc = Document()

    # Title Page
    title = doc.add_heading('GeoMatchSystem', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.size = Pt(28)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 102, 204)

    subtitle = doc.add_paragraph('Architecture & High-Level Design Documentation')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(14)
    subtitle.runs[0].italic = True

    subtitle2 = doc.add_paragraph('Location-Based Ride Matching System')
    subtitle2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle2.runs[0].font.size = Pt(12)

    doc.add_paragraph('College Assignment / Internal Exam')
    doc.add_paragraph(f'Date: May 2026')

    doc.add_page_break()

    # Table of Contents
    doc.add_heading('Table of Contents', 1)
    toc_items = [
        '1. Executive Summary',
        '2. System Architecture',
        '3. Core Components',
        '4. Database Design',
        '5. Algorithm Design',
        '6. Data Flow',
        '7. Technology Stack',
        '8. Performance Considerations'
    ]
    for item in toc_items:
        doc.add_paragraph(item, style='List Bullet')

    doc.add_page_break()

    # Executive Summary
    add_heading_with_color(doc, '1. Executive Summary', 1, (0, 102, 204))
    doc.add_paragraph(
        'GeoMatchSystem is a location-based ride-matching platform designed to efficiently '
        'connect riders with nearby available drivers. The system uses geospatial indexing '
        'techniques (geohashing) combined with haversine distance calculations to provide '
        'fast, accurate matching within a distributed network of drivers.'
    )

    doc.add_heading('Key Features:', 2)
    features = [
        'Real-time driver location tracking',
        'Spatial grid-based search using geohashing',
        'Haversine distance calculation for precise matching',
        'Atomic database transactions for reliable booking',
        'Background driver movement simulation',
        'Fallback radius search mechanism',
        'Performance latency measurement'
    ]
    for feature in features:
        doc.add_paragraph(feature, style='List Bullet')

    doc.add_page_break()

    # System Architecture
    add_heading_with_color(doc, '2. System Architecture', 1, (0, 102, 204))

    doc.add_heading('High-Level Architecture Diagram:', 2)
    doc.add_paragraph(
        'The system follows a layered architecture with the following components:\n'
    )

    # ASCII Art Diagram
    diagram_text = (
        '┌─────────────────────────────────────────────────────────────┐\n'
        '│                    USER INTERFACE LAYER                      │\n'
        '│  (Menu-driven CLI: Request Ride, View Status, Shutdown)     │\n'
        '└────────────────────────┬────────────────────────────────────┘\n'
        '                         │\n'
        '┌────────────────────────▼────────────────────────────────────┐\n'
        '│                  MATCHING SERVICE LAYER                      │\n'
        '│  ┌──────────────────────────────────────────────────────┐  │\n'
        '│  │ request_ride_visual()    - Main matching orchestrator │  │\n'
        '│  │ get_nearby_drivers_visual() - Grid-based search      │  │\n'
        '│  │ Fallback radius search (10km)                        │  │\n'
        '│  └──────────────────────────────────────────────────────┘  │\n'
        '└────────────────────────┬────────────────────────────────────┘\n'
        '                         │\n'
        '┌────────────────────────▼────────────────────────────────────┐\n'
        '│                  GEOSPATIAL SERVICE LAYER                    │\n'
        '│  ┌──────────────────────────────────────────────────────┐  │\n'
        '│  │ GeohashService:                                      │  │\n'
        '│  │  - encode_location(lat, lon) → geohash             │  │\n'
        '│  │  - get_neighbors(geohash) → 8 adjacent cells       │  │\n'
        '│  │ haversine_distance() - Great circle distance        │  │\n'
        '│  └──────────────────────────────────────────────────────┘  │\n'
        '└────────────────────────┬────────────────────────────────────┘\n'
        '                         │\n'
        '┌────────────────────────▼────────────────────────────────────┐\n'
        '│                    DATABASE LAYER (SQLite)                   │\n'
        '│  ┌─────────────────────┐  ┌──────────────────────────────┐ │\n'
        '│  │  DRIVERS Table      │  │  RIDES Table                 │ │\n'
        '│  │  - driver_id (PK)   │  │  - ride_id (PK)              │ │\n'
        '│  │  - lat, lon         │  │  - rider_id, driver_id (FK)  │ │\n'
        '│  │  - geohash (index)  │  │  - status, timestamp         │ │\n'
        '│  │  - status           │  │                              │ │\n'
        '│  └─────────────────────┘  └──────────────────────────────┘ │\n'
        '└──────────────────────────────────────────────────────────────┘\n'
        '                         │\n'
        '                    Background Thread\n'
        '           (Simulates driver movement every 4s)\n'
    )

    p = doc.add_paragraph(diagram_text)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

    doc.add_page_break()

    # Core Components
    add_heading_with_color(doc, '3. Core Components', 1, (0, 102, 204))

    doc.add_heading('3.1 GeohashService', 2)
    doc.add_paragraph(
        'Responsible for spatial indexing and location encoding.'
    )

    table = doc.add_table(rows=3, cols=2)
    table.style = 'Light Grid Accent 1'
    shade_cell(table.rows[0].cells[0], 'D9E1F2')
    shade_cell(table.rows[0].cells[1], 'D9E1F2')

    table.rows[0].cells[0].text = 'Method'
    table.rows[0].cells[1].text = 'Purpose'
    table.rows[1].cells[0].text = 'encode_location(lat, lon)'
    table.rows[1].cells[1].text = 'Converts GPS coordinates to geohash (precision=5)'
    table.rows[2].cells[0].text = 'get_neighbors(geohash)'
    table.rows[2].cells[1].text = 'Returns 8 adjacent grid cells'

    doc.add_heading('3.2 MatchingService', 2)
    doc.add_paragraph(
        'Core business logic for matching riders with drivers using a two-phase approach.'
    )

    doc.add_paragraph('Phase 1: Grid Search', style='List Number')
    doc.add_paragraph(
        'Scans rider\'s geohash cell and 8 neighbors (9 cells total) for available drivers',
        style='List Bullet'
    )

    doc.add_paragraph('Phase 2: Fallback Search', style='List Number')
    doc.add_paragraph(
        'If no drivers found in grid, searches all drivers within 10km radius',
        style='List Bullet'
    )

    doc.add_paragraph('Phase 3: Atomic Assignment', style='List Number')
    doc.add_paragraph(
        'Executes database transaction: mark driver as busy, create ride record',
        style='List Bullet'
    )

    doc.add_heading('3.3 Background Driver Movement', 2)
    doc.add_paragraph(
        'Runs in separate daemon thread, updating driver positions every 4 seconds. '
        'Simulates real-world driver movement with random offsets (±0.0004 degrees).'
    )

    doc.add_page_break()

    # Database Design
    add_heading_with_color(doc, '4. Database Design', 1, (0, 102, 204))

    doc.add_heading('4.1 DRIVERS Table', 2)

    drivers_table = doc.add_table(rows=7, cols=3)
    drivers_table.style = 'Light Grid Accent 1'
    for i in range(3):
        shade_cell(drivers_table.rows[0].cells[i], 'D9E1F2')

    headers = ['Column', 'Type', 'Description']
    for i, header in enumerate(headers):
        drivers_table.rows[0].cells[i].text = header

    data = [
        ('driver_id', 'TEXT (PK)', 'Unique driver identifier'),
        ('lat', 'REAL', 'Latitude coordinate'),
        ('lon', 'REAL', 'Longitude coordinate'),
        ('geohash', 'TEXT (INDEX)', 'Geohash for spatial indexing'),
        ('status', 'TEXT', 'available or busy'),
        ('last_updated', 'REAL', 'Unix timestamp of last update')
    ]

    for i, (col, typ, desc) in enumerate(data, 1):
        drivers_table.rows[i].cells[0].text = col
        drivers_table.rows[i].cells[1].text = typ
        drivers_table.rows[i].cells[2].text = desc

    doc.add_heading('4.2 RIDES Table', 2)

    rides_table = doc.add_table(rows=6, cols=3)
    rides_table.style = 'Light Grid Accent 1'
    for i in range(3):
        shade_cell(rides_table.rows[0].cells[i], 'D9E1F2')

    for i, header in enumerate(headers):
        rides_table.rows[0].cells[i].text = header

    data = [
        ('ride_id', 'TEXT (PK)', 'Unique ride identifier'),
        ('rider_id', 'TEXT', 'Rider identifier'),
        ('driver_id', 'TEXT (FK)', 'Reference to driver'),
        ('status', 'TEXT', 'ongoing, completed, cancelled'),
        ('timestamp', 'REAL', 'Ride creation timestamp')
    ]

    for i, (col, typ, desc) in enumerate(data, 1):
        rides_table.rows[i].cells[0].text = col
        rides_table.rows[i].cells[1].text = typ
        rides_table.rows[i].cells[2].text = desc

    doc.add_page_break()

    # Algorithm Design
    add_heading_with_color(doc, '5. Algorithm Design', 1, (0, 102, 204))

    doc.add_heading('5.1 Geohash Algorithm', 2)
    doc.add_paragraph(
        'Geohashing divides the Earth into a grid of cells using base-32 encoding. '
        'Each geohash represents a rectangular geographic area. At precision=5, '
        'the grid cell is approximately 1.2km × 0.6km.'
    )

    doc.add_heading('Benefits:', 3)
    benefits = [
        'O(1) lookup of drivers in same cell',
        'Spatial proximity: nearby coordinates share geohash prefix',
        'Reduces search space: 9 cells instead of circular radius',
        'Natural indexing capability in database'
    ]
    for benefit in benefits:
        doc.add_paragraph(benefit, style='List Bullet')

    doc.add_heading('5.2 Haversine Distance Formula', 2)
    doc.add_paragraph(
        'Calculates great-circle distance between two GPS coordinates:\n\n'
        'a = sin²(Δφ/2) + cos(φ1) × cos(φ2) × sin²(Δλ/2)\n'
        'c = 2 × atan2(√a, √(1−a))\n'
        'd = R × c  (R = Earth radius = 6371 km)\n\n'
        'Provides accurate distances accounting for Earth\'s spherical shape.'
    )

    doc.add_heading('5.3 Matching Algorithm', 2)

    pseudocode = (
        'function request_ride(rider_id, lat, lon):\n'
        '    riders_geohash = encode_location(lat, lon)\n'
        '    search_cells = [riders_geohash] + get_neighbors(riders_geohash)\n'
        '    \n'
        '    // Phase 1: Grid Search\n'
        '    nearby_drivers = []\n'
        '    for each cell in search_cells:\n'
        '        drivers = query(WHERE geohash=cell AND status=available)\n'
        '        for each driver in drivers:\n'
        '            distance = haversine(lat, lon, driver.lat, driver.lon)\n'
        '            nearby_drivers.append({driver_id, distance})\n'
        '    \n'
        '    // Phase 2: Fallback\n'
        '    if nearby_drivers is empty:\n'
        '        drivers = query(WHERE status=available)\n'
        '        for each driver:\n'
        '            if haversine(...) < 10km:\n'
        '                nearby_drivers.append({driver_id, distance})\n'
        '    \n'
        '    // Phase 3: Assignment\n'
        '    if nearby_drivers is not empty:\n'
        '        best_match = min(nearby_drivers, by distance)\n'
        '        UPDATE drivers SET status=busy WHERE id=best_match.driver_id\n'
        '        INSERT INTO rides(...)\n'
        '        COMMIT\n'
        '        return {driver_id, distance, ride_id, latency}\n'
        '    else:\n'
        '        return None\n'
    )

    p = doc.add_paragraph(pseudocode)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

    doc.add_page_break()

    # Data Flow
    add_heading_with_color(doc, '6. Data Flow & Process Flows', 1, (0, 102, 204))

    doc.add_heading('6.1 Request Ride Flow (Complete Process):', 2)

    flow_text = (
        '┌─────────────────────────────────────────────────────────────────┐\n'
        '│  STEP 1: USER INITIATION                                        │\n'
        '├─────────────────────────────────────────────────────────────────┤\n'
        '│  • User selects "1. ⚡ REQUEST FASTEST RIDE" from menu          │\n'
        '│  • System receives: rider_id = "User_Omsawant"                  │\n'
        '│                     lat = 19.0761, lon = 72.8778                │\n'
        '│  • Timestamp recorded: start_time = current_time()              │\n'
        '└──────────────────────────┬──────────────────────────────────────┘\n'
        '                           │\n'
        '┌──────────────────────────▼──────────────────────────────────────┐\n'
        '│  STEP 2: GEOLOCATION ENCODING                                   │\n'
        '├─────────────────────────────────────────────────────────────────┤\n'
        '│  Input: lat=19.0761, lon=72.8778                                │\n'
        '│  Operation: GeohashService.encode_location(19.0761, 72.8778)    │\n'
        '│  Process: pygeohash.encode(lat, lon, precision=5)               │\n'
        '│  Output: rider_geohash = "tezjq" (example)                      │\n'
        '│  Meaning: Geohash covers ~1.2km x 0.6km grid cell               │\n'
        '└──────────────────────────┬──────────────────────────────────────┘\n'
        '                           │\n'
        '┌──────────────────────────▼──────────────────────────────────────┐\n'
        '│  STEP 3: FIND NEIGHBORING CELLS                                 │\n'
        '├─────────────────────────────────────────────────────────────────┤\n'
        '│  Input: rider_geohash = "tezjq"                                 │\n'
        '│  Operation: GeohashService.get_neighbors("tezjq")               │\n'
        '│  8 Directions searched:                                          │\n'
        '│    → Top, Bottom, Left, Right                                   │\n'
        '│    → TopLeft, TopRight, BottomLeft, BottomRight                │\n'
        '│  Output: neighbors = ["tezjr", "tezje", "tezjm", ...]          │\n'
        '│  Search Cells = ["tezjq"] + 8 neighbors = 9 total cells         │\n'
        '└──────────────────────────┬──────────────────────────────────────┘\n'
        '                           │\n'
        '┌──────────────────────────▼──────────────────────────────────────┐\n'
        '│  STEP 4: PHASE 1 - GRID SEARCH (Main Search)                    │\n'
        '├─────────────────────────────────────────────────────────────────┤\n'
        '│  For EACH of 9 cells:                                            │\n'
        '│    1. Query: SELECT * FROM drivers                              │\n'
        '│       WHERE geohash = cell_i AND status = "available"           │\n'
        '│    2. For EACH driver found:                                    │\n'
        '│       - Calculate distance = haversine(rider_lat, rider_lon,    │\n'
        '│                               driver_lat, driver_lon)           │\n'
        '│       - Add to nearby_drivers = {driver_id, distance}           │\n'
        '│    3. Visual feedback: print progress with emoji icons          │\n'
        '│       🏠 [CENTER] Scanning tezjq... ✅ FOUND 2 Drivers          │\n'
        '│       📦 [CELL 1] Scanning tezjr... ❌ Empty                    │\n'
        '│       ... (continues for all 9 cells)                           │\n'
        '│                                                                  │\n'
        '│  Result: nearby_drivers = [                                      │\n'
        '│    {driver_id: "Driver_Suresh", dist: 0.15},                    │\n'
        '│    {driver_id: "Driver_Ramesh", dist: 0.25}                     │\n'
        '│  ]                                                               │\n'
        '└──────────────────────────┬──────────────────────────────────────┘\n'
        '                           │\n'
        '                    Is nearby_drivers empty?\n'
        '                     /                    \\\n'
        '                   YES                    NO\n'
        '                    │                      │\n'
        '┌───────────────────▼──┐        ┌──────────▼────────────────────┐\n'
        '│ STEP 5A:             │        │ STEP 5B: SORT & SELECT        │\n'
        '│ FALLBACK RADIUS      │        ├───────────────────────────────┤\n'
        '│ SEARCH (10km)        │        │ 1. Sort drivers by distance   │\n'
        '├──────────────────────┤        │ 2. Select closest: best =     │\n'
        '│ • Query ALL drivers  │        │    nearby_drivers[0]          │\n'
        '│   with status=avail  │        │ 3. Example:                   │\n'
        '│ • For each driver:   │        │    best = Driver_Suresh       │\n'
        '│   dist = haversine() │        │    dist = 0.15 km             │\n'
        '│ • Keep if dist<10km  │        │ 4. Proceed to Step 6          │\n'
        '│ • Result: fallback   │        └──────────┬───────────────────┘\n'
        '│   drivers found      │                   │\n'
        '└──────────┬───────────┘                   │\n'
        '           │                               │\n'
        '           └───────────────┬───────────────┘\n'
        '                           │\n'
        '                    Still no drivers?\n'
        '                     /            \\\n'
        '                   YES             NO\n'
        '                    │               │\n'
        '                    │        ┌──────▼─────────────────────────┐\n'
        '                    │        │ STEP 6: ATOMIC TRANSACTION      │\n'
        '                    │        ├────────────────────────────────┤\n'
        '                    │        │ ⛓️  BEGIN TRANSACTION           │\n'
        '                    │        │                                 │\n'
        '                    │        │ OPERATION 1:                    │\n'
        '                    │        │ UPDATE drivers                  │\n'
        '                    │        │ SET status = "busy"             │\n'
        '                    │        │ WHERE driver_id = best_id       │\n'
        '                    │        │ AND status = "available"        │\n'
        '                    │        │ → rowcount = 1 ✅               │\n'
        '                    │        │                                 │\n'
        '                    │        │ OPERATION 2:                    │\n'
        '                    │        │ INSERT INTO rides               │\n'
        '                    │        │ (ride_id, rider_id, driver_id,  │\n'
        '                    │        │  status, timestamp)             │\n'
        '                    │        │ VALUES (                         │\n'
        '                    │        │  "RIDE_A1B2C3D4",               │\n'
        '                    │        │  "User_Omsawant",               │\n'
        '                    │        │  "Driver_Suresh",               │\n'
        '                    │        │  "ongoing",                     │\n'
        '                    │        │  1715000000.123                 │\n'
        '                    │        │ )                                │\n'
        '                    │        │                                 │\n'
        '                    │        │ ⛓️  COMMIT TRANSACTION          │\n'
        '                    │        └──────────┬─────────────────────┘\n'
        '                    │                   │\n'
        '                    │        ┌──────────▼─────────────────────┐\n'
        '                    │        │ STEP 7: RETURN SUCCESS RESULT   │\n'
        '                    │        ├────────────────────────────────┤\n'
        '                    │        │ latency = (time.now() -         │\n'
        '                    │        │            start_time) * 1000   │\n'
        '                    │        │                                 │\n'
        '                    │        │ Return: {                       │\n'
        '                    │        │   "driver_id": "Driver_Suresh", │\n'
        '                    │        │   "dist": 0.15,                 │\n'
        '                    │        │   "ride_id": "RIDE_A1B2C3D4",   │\n'
        '                    │        │   "latency": 245.8 (ms)         │\n'
        '                    │        │ }                                │\n'
        '                    │        └──────────┬─────────────────────┘\n'
        '                    │                   │\n'
        '                    │        ┌──────────▼─────────────────────┐\n'
        '                    │        │ STEP 8: DISPLAY SUCCESS MSG     │\n'
        '                    │        ├────────────────────────────────┤\n'
        '                    │        │ ✅✅✅✅✅✅✅✅✅✅✅✅✅✅       │\n'
        '                    │        │ RIDE BOOKED SUCCESSFULLY!       │\n'
        '                    │        │ Driver: Driver_Suresh           │\n'
        '                    │        │ Ride ID: RIDE_A1B2C3D4         │\n'
        '                    │        │ Latency: 245.8ms                │\n'
        '                    │        │ ✅✅✅✅✅✅✅✅✅✅✅✅✅✅       │\n'
        '                    │        └────────────────────────────────┘\n'
        '                    │\n'
        '        ┌───────────▼──────────────────────────────┐\n'
        '        │ STEP 9: DISPLAY FAILURE MESSAGE           │\n'
        '        ├──────────────────────────────────────────┤\n'
        '        │ ❌ System Failure: No drivers available   │\n'
        '        │    in network.                            │\n'
        '        │                                            │\n'
        '        │ (User presses Enter, returns to menu)     │\n'
        '        └──────────────────────────────────────────┘\n'
    )

    p = doc.add_paragraph(flow_text)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)

    doc.add_page_break()

    # State Transitions
    doc.add_heading('6.2 Driver State Transitions:', 2)

    state_diagram = (
        '                    ┌─────────────┐\n'
        '                    │   INITIAL   │\n'
        '                    │   STATE     │\n'
        '                    └──────┬──────┘\n'
        '                           │\n'
        '                     Driver registered\n'
        '                           │\n'
        '        ┌──────────────────▼────────────────────┐\n'
        '        │         AVAILABLE STATE               │\n'
        '        │  (Driver online, no active ride)      │\n'
        '        │  - Location updated every 4s          │\n'
        '        │  - Can accept ride requests           │\n'
        '        │  - Appears in grid search             │\n'
        '        └──────────────────┬────────────────────┘\n'
        '                           │\n'
        '                  Ride request matched\n'
        '                           │\n'
        '        ┌──────────────────▼────────────────────┐\n'
        '        │          BUSY STATE                   │\n'
        '        │  (Driver assigned to a ride)          │\n'
        '        │  - Excluded from grid search          │\n'
        '        │  - Active ride ongoing                │\n'
        '        │  - Ride ID: RIDE_XXXX                 │\n'
        '        └──────────────────┬────────────────────┘\n'
        '                           │\n'
        '                  Ride completed\n'
        '                           │\n'
        '        ┌──────────────────▼────────────────────┐\n'
        '        │          AVAILABLE STATE              │\n'
        '        │  (Back online, ready for new rides)   │\n'
        '        └──────────────────────────────────────┘\n'
    )

    p = doc.add_paragraph(state_diagram)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)

    doc.add_heading('6.3 Background Driver Movement Flow:', 2)

    bg_flow = (
        '┌──────────────────────────────────────────────────────────┐\n'
        '│  BACKGROUND THREAD EXECUTION (Runs continuously)         │\n'
        '├──────────────────────────────────────────────────────────┤\n'
        '│                                                            │\n'
        '│  1. THREAD START: background_driver_movement()           │\n'
        '│     └─ Daemon thread (dies when main program exits)      │\n'
        '│                                                            │\n'
        '│  2. INFINITE LOOP: while True:                           │\n'
        '│                                                            │\n'
        '│     Step A: Query all available drivers                  │\n'
        '│     ┌─────────────────────────────────────┐              │\n'
        '│     │ SELECT driver_id, lat, lon          │              │\n'
        '│     │ FROM drivers                        │              │\n'
        '│     │ WHERE status = "available"          │              │\n'
        '│     │ Result: [                           │              │\n'
        '│     │   (Driver_Suresh, 19.0760, 72.8777)│              │\n'
        '│     │   (Driver_Ramesh, 19.0770, 72.8780)│              │\n'
        '│     │   (Driver_Kamlesh, 19.1000, 72.9000)│             │\n'
        '│     │ ]                                   │              │\n'
        '│     └─────────────────────────────────────┘              │\n'
        '│                                                            │\n'
        '│     Step B: For EACH driver:                             │\n'
        '│     ┌─────────────────────────────────────┐              │\n'
        '│     │ Simulate movement (random walk):    │              │\n'
        '│     │                                      │              │\n'
        '│     │ new_lat = old_lat +                 │              │\n'
        '│     │           random(-0.0004, 0.0004)   │              │\n'
        '│     │ new_lon = old_lon +                 │              │\n'
        '│     │           random(-0.0004, 0.0004)   │              │\n'
        '│     │                                      │              │\n'
        '│     │ Example: Driver_Suresh              │              │\n'
        '│     │ ─────────────────────────────────   │              │\n'
        '│     │ Before: lat=19.0760, lon=72.8777    │              │\n'
        '│     │ Random offset: +0.00018, -0.00032   │              │\n'
        '│     │ After:  lat=19.07618, lon=72.87738  │              │\n'
        '│     │ Distance moved: ~6.4 meters          │              │\n'
        '│     └─────────────────────────────────────┘              │\n'
        '│                                                            │\n'
        '│     Step C: Calculate new geohash                        │\n'
        '│     ┌─────────────────────────────────────┐              │\n'
        '│     │ geohash = pygeohash.encode(         │              │\n'
        '│     │   new_lat, new_lon, precision=5     │              │\n'
        '│     │ )                                    │              │\n'
        '│     │ geohash may stay same or change      │              │\n'
        '│     │ to adjacent cell                     │              │\n'
        '│     └─────────────────────────────────────┘              │\n'
        '│                                                            │\n'
        '│     Step D: Update database                              │\n'
        '│     ┌─────────────────────────────────────┐              │\n'
        '│     │ UPDATE drivers                      │              │\n'
        '│     │ SET lat = new_lat,                  │              │\n'
        '│     │     lon = new_lon,                  │              │\n'
        '│     │     geohash = new_geohash,          │              │\n'
        '│     │     last_updated = current_time()   │              │\n'
        '│     │ WHERE driver_id = "Driver_Suresh"   │              │\n'
        '│     │                                      │              │\n'
        '│     │ Database now reflects new location! │              │\n'
        '│     └─────────────────────────────────────┘              │\n'
        '│                                                            │\n'
        '│  3. SLEEP 4 SECONDS                                      │\n'
        '│     └─ Pauses thread, then repeats loop                  │\n'
        '│        (Total cycle time: ~4 seconds per driver)         │\n'
        '│                                                            │\n'
        '│  Timeline Example:                                       │\n'
        '│  ─────────────────                                       │\n'
        '│  T=0s:  Loop starts, queries drivers                     │\n'
        '│  T=0-3s: Updates 3 drivers with new positions            │\n'
        '│  T=3s:  Sleep begins                                     │\n'
        '│  T=7s:  Sleep ends, loop repeats                         │\n'
        '│  T=7-10s: Updates again                                  │\n'
        '│  ...continues forever...                                 │\n'
        '│                                                            │\n'
        '└──────────────────────────────────────────────────────────┘\n'
    )

    p = doc.add_paragraph(bg_flow)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)

    doc.add_page_break()

    doc.add_heading('6.4 Database State Changes During Ride Request:', 2)

    db_state = (
        '╔════════════════════════════════════════════════════════════╗\n'
        '║                  INITIAL STATE (T=0)                       ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║                                                             ║\n'
        '║  DRIVERS TABLE:                                            ║\n'
        '║  ┌──────────────┬────────┬────────┬─────────┬───────────┐  ║\n'
        '║  │ driver_id    │ lat    │ lon    │ geohash │ status    │  ║\n'
        '║  ├──────────────┼────────┼────────┼─────────┼───────────┤  ║\n'
        '║  │ Suresh       │19.0760 │72.8777 │ tezjq   │available  │  ║\n'
        '║  │ Ramesh       │19.0770 │72.8780 │ tezjq   │available  │  ║\n'
        '║  │ Kamlesh      │19.1000 │72.9000 │ tezjv   │available  │  ║\n'
        '║  └──────────────┴────────┴────────┴─────────┴───────────┘  ║\n'
        '║                                                             ║\n'
        '║  RIDES TABLE:                                              ║\n'
        '║  ┌──────────┬──────────┬──────────┬────────┬──────────┐    ║\n'
        '║  │ ride_id  │ rider_id │driver_id │ status │timestamp │    ║\n'
        '║  ├──────────┼──────────┼──────────┼────────┼──────────┤    ║\n'
        '║  │  (empty) │          │          │        │          │    ║\n'
        '║  └──────────┴──────────┴──────────┴────────┴──────────┘    ║\n'
        '║                                                             ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
        '                           │\n'
        '              User clicks: REQUEST FASTEST RIDE\n'
        '                           │\n'
        '╔════════════════════════════════════════════════════════════╗\n'
        '║           TRANSACTION BEGINS (BEGIN TRANSACTION)            ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║  Lock acquired on DRIVERS and RIDES tables                 ║\n'
        '║  Other threads cannot modify data during transaction       ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
        '                           │\n'
        '╔════════════════════════════════════════════════════════════╗\n'
        '║         OPERATION 1: UPDATE DRIVER STATUS (T=0.1s)          ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║                                                             ║\n'
        '║  SQL: UPDATE drivers SET status = "busy"                   ║\n'
        '║       WHERE driver_id = "Suresh"                           ║\n'
        '║       AND status = "available"                             ║\n'
        '║                                                             ║\n'
        '║  DRIVERS TABLE (AFTER UPDATE):                             ║\n'
        '║  ┌──────────────┬────────┬────────┬─────────┬──────────┐   ║\n'
        '║  │ driver_id    │ lat    │ lon    │ geohash │ status   │   ║\n'
        '║  ├──────────────┼────────┼────────┼─────────┼──────────┤   ║\n'
        '║  │ Suresh       │19.0760 │72.8777 │ tezjq   │ BUSY✓    │   ║\n'
        '║  │ Ramesh       │19.0770 │72.8780 │ tezjq   │available │   ║\n'
        '║  │ Kamlesh      │19.1000 │72.9000 │ tezjv   │available │   ║\n'
        '║  └──────────────┴────────┴────────┴─────────┴──────────┘   ║\n'
        '║                                                             ║\n'
        '║  rowcount = 1 (indicates update was successful)             ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
        '                           │\n'
        '╔════════════════════════════════════════════════════════════╗\n'
        '║      OPERATION 2: INSERT RIDE RECORD (T=0.2s)               ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║                                                             ║\n'
        '║  SQL: INSERT INTO rides                                    ║\n'
        '║       (ride_id, rider_id, driver_id, status, timestamp)    ║\n'
        '║       VALUES ("RIDE_A1B2C3D4", "User_Omsawant",             ║\n'
        '║               "Suresh", "ongoing", 1715000000.123)          ║\n'
        '║                                                             ║\n'
        '║  RIDES TABLE (AFTER INSERT):                               ║\n'
        '║  ┌────────────────┬──────────────┬──────────┬────────┐     ║\n'
        '║  │ ride_id        │ rider_id     │driver_id │ status │     ║\n'
        '║  ├────────────────┼──────────────┼──────────┼────────┤     ║\n'
        '║  │RIDE_A1B2C3D4✓  │User_Omsawant │Suresh    │ongoing │     ║\n'
        '║  └────────────────┴──────────────┴──────────┴────────┘     ║\n'
        '║                                                             ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
        '                           │\n'
        '╔════════════════════════════════════════════════════════════╗\n'
        '║           TRANSACTION COMMITTED (COMMIT) (T=0.3s)           ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║  ✓ All changes permanently written to database              ║\n'
        '║  ✓ Locks released, other threads can proceed               ║\n'
        '║  ✓ State is now consistent and durable                     ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
        '                           │\n'
        '╔════════════════════════════════════════════════════════════╗\n'
        '║              FINAL STATE (T=0.3s onwards)                   ║\n'
        '╠════════════════════════════════════════════════════════════╣\n'
        '║                                                             ║\n'
        '║  DRIVERS TABLE:                                            ║\n'
        '║  ┌──────────────┬────────┬────────┬─────────┬──────────┐   ║\n'
        '║  │ driver_id    │ lat    │ lon    │ geohash │ status   │   ║\n'
        '║  ├──────────────┼────────┼────────┼─────────┼──────────┤   ║\n'
        '║  │ Suresh       │19.0760 │72.8777 │ tezjq   │ busy     │   ║\n'
        '║  │ Ramesh       │19.0770 │72.8780 │ tezjq   │available │   ║\n'
        '║  │ Kamlesh      │19.1000 │72.9000 │ tezjv   │available │   ║\n'
        '║  └──────────────┴────────┴────────┴─────────┴──────────┘   ║\n'
        '║                                                             ║\n'
        '║  RIDES TABLE:                                              ║\n'
        '║  ┌────────────────┬──────────────┬──────────┬────────┐     ║\n'
        '║  │ ride_id        │ rider_id     │driver_id │ status │     ║\n'
        '║  ├────────────────┼──────────────┼──────────┼────────┤     ║\n'
        '║  │RIDE_A1B2C3D4   │User_Omsawant │Suresh    │ongoing │     ║\n'
        '║  └────────────────┴──────────────┴──────────┴────────┘     ║\n'
        '║                                                             ║\n'
        '║  NEXT RIDE SEARCHES:                                       ║\n'
        '║  → Will NOT find Driver Suresh (status = busy)             ║\n'
        '║  → Will find Driver Ramesh and Kamlesh (available)          ║\n'
        '║                                                             ║\n'
        '╚════════════════════════════════════════════════════════════╝\n'
    )

    p = doc.add_paragraph(db_state)
    p.style = 'Normal'
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(8)

    doc.add_page_break()

    # Technology Stack
    add_heading_with_color(doc, '7. Technology Stack', 1, (0, 102, 204))

    tech_table = doc.add_table(rows=7, cols=2)
    tech_table.style = 'Light Grid Accent 1'
    for i in range(2):
        shade_cell(tech_table.rows[0].cells[i], 'D9E1F2')

    tech_table.rows[0].cells[0].text = 'Component'
    tech_table.rows[0].cells[1].text = 'Technology'

    tech_data = [
        ('Language', 'Python 3'),
        ('Database', 'SQLite 3'),
        ('Geospatial Library', 'pygeohash'),
        ('Concurrency', 'Threading'),
        ('Distance Calculation', 'Haversine formula'),
        ('Interface', 'Command-line menu')
    ]

    for i, (component, tech) in enumerate(tech_data, 1):
        tech_table.rows[i].cells[0].text = component
        tech_table.rows[i].cells[1].text = tech

    doc.add_page_break()

    # Performance Considerations
    add_heading_with_color(doc, '8. Performance Considerations', 1, (0, 102, 204))

    doc.add_heading('Time Complexity:', 2)
    complexity_table = doc.add_table(rows=4, cols=2)
    complexity_table.style = 'Light Grid Accent 1'
    for i in range(2):
        shade_cell(complexity_table.rows[0].cells[i], 'D9E1F2')

    complexity_table.rows[0].cells[0].text = 'Operation'
    complexity_table.rows[0].cells[1].text = 'Complexity'
    complexity_table.rows[1].cells[0].text = 'Geohash encoding'
    complexity_table.rows[1].cells[1].text = 'O(1)'
    complexity_table.rows[2].cells[0].text = 'Grid search (9 cells)'
    complexity_table.rows[2].cells[1].text = 'O(n) where n = drivers per cell'
    complexity_table.rows[3].cells[0].text = 'Distance sorting'
    complexity_table.rows[3].cells[1].text = 'O(k log k) where k = matched drivers'

    doc.add_heading('Space Complexity:', 2)
    doc.add_paragraph(
        'Database storage: O(d + r) where d = drivers, r = rides'
    )
    doc.add_paragraph(
        'Geohash index: O(d) for indexed column'
    )

    doc.add_heading('Latency Optimization:', 2)
    optimizations = [
        'Geohash index on drivers table for O(1) cell lookup',
        'Limit search to 9 cells instead of full database scan',
        'Fallback to 10km radius only when grid search fails',
        'Atomic transactions prevent race conditions',
        'Background thread updates locations asynchronously'
    ]
    for opt in optimizations:
        doc.add_paragraph(opt, style='List Bullet')

    doc.add_heading('Scalability Limitations:', 2)
    limitations = [
        'SQLite is not suitable for high-concurrency production use',
        'Single-threaded database access (SQLite locking)',
        'All drivers updated synchronously in background thread',
        'No partitioning across geographic regions',
        'No caching layer (Redis) for frequently accessed data'
    ]
    for lim in limitations:
        doc.add_paragraph(lim, style='List Bullet')

    doc.add_page_break()

    # Additional Info
    doc.add_heading('Key Implementation Details', 1)

    doc.add_heading('Sample Coordinates (Mumbai):', 2)
    doc.add_paragraph('Driver Suresh: 19.0760°N, 72.8777°E')
    doc.add_paragraph('Driver Ramesh: 19.0770°N, 72.8780°E')
    doc.add_paragraph('Driver Kamlesh: 19.1000°N, 72.9000°E')

    doc.add_heading('Key Metrics:', 2)
    doc.add_paragraph('• Geohash Precision: 5 (≈1.2km × 0.6km grid cells)')
    doc.add_paragraph('• Earth Radius: 6371 km')
    doc.add_paragraph('• Fallback Search Radius: 10 km')
    doc.add_paragraph('• Background Update Interval: 4 seconds')
    doc.add_paragraph('• Driver Movement Variance: ±0.0004 degrees')

    # Save document
    output_path = '/Users/omsawant/Desktop/SystemInternal/GeoMatchSystem_Documentation.docx'
    doc.save(output_path)
    print(f"✅ Documentation created successfully: {output_path}")
    return output_path

if __name__ == '__main__':
    create_documentation()
