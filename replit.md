# Test Stand Scheduler

## Overview

A battery test stand scheduling and load management system that automates the planning and allocation of 60 testing stations (52x 60V100A and 8x 120V50A testers) for battery testing orders. The system calculates test durations based on battery chemistry formulas (charge, discharge, storage), respects working hours (Mon-Fri 08:00-17:00), manages priorities, and provides real-time schedule visualization through a Streamlit UI and FastAPI REST endpoints.

**Status**: ✅ MVP Complete - All core functionality implemented and tested

## User Preferences

Preferred communication style: Simple, everyday language.
No authorization required (as per user request) - public access to all features.

## System Architecture

### Backend Architecture

**Framework**: FastAPI with synchronous SQLAlchemy ORM
- RESTful API design with automatic OpenAPI documentation (`/docs`, `/redoc`)
- Separation of concerns: routers in `app/api/` handle HTTP layer, `crud.py` manages database operations, `scheduler.py` contains core business logic
- WebSocket support for live updates via `ws_manager` utility
- Dependency injection pattern using FastAPI's `Depends()` for database sessions

**Scheduling Algorithm** (`app/scheduler.py`)
- Respects working hours (08:00-17:00) and work days (Monday-Friday only)
- Calculates test duration using battery chemistry formulas with configurable K_CV coefficients for different cell types (Li-ion, LFP, LiPo, LTO)
- Advances time across non-working periods (nights/weekends) automatically
- Priority-based allocation: lower priority numbers get scheduled first
- Tester selection based on availability (`free_from_time` tracking)

**Data Models** (`app/models.py`)
- **Tester**: Represents physical test equipment with voltage/current specifications, availability status, and next free time
- **Order**: Customer requests with battery specifications (capacity, charge/discharge currents, quantity, priority)
- **Assignment**: Links orders to testers with time slots, tracking planned vs actual start/end times

### Frontend Architecture

**Streamlit UI** (`streamlit_app.py`)
- Multi-tab interface: Order creation, Tester management, Order listing, Schedule visualization, Reports
- Plotly integration for Gantt chart schedule visualization
- Direct HTTP requests to FastAPI backend running on localhost:5000
- CSV export functionality for reporting

**API Communication Pattern**
- Frontend makes synchronous HTTP calls to backend endpoints
- No client-side state management - fetches fresh data on each interaction
- WebSocket endpoint available at `/ws` for real-time updates (implementation incomplete)

### Database Design

**Technology**: SQLite with SQLAlchemy ORM (synchronous)
- Single-file database at `app/db.sqlite3` for Replit compatibility
- Indexed columns on frequently queried fields (tester name, order/assignment IDs, assignment state)
- Relationships: One-to-many between Tester→Assignments and Order→Assignments

**Initialization Flow**
1. `/init` endpoint creates tables via `Base.metadata.create_all()`
2. `/seed` endpoint populates 60 testers and 5 demo orders
3. Database session management via `get_db()` dependency with automatic cleanup

### Core Business Logic

**Time Calculation** (`scheduler.py`)
- Test time formula: `T_total = (capacity_Ah / I_charge) * k_CV + (capacity_Ah / I_discharge) + storage_time + setup_time`
- Working time advancement handles shift boundaries and weekend gaps
- Setup time constant: 4 minutes per unit

**Order Scheduling Process**
1. Validate order parameters (positive currents and capacity)
2. Calculate total test time per unit
3. Find available testers matching order quantity
4. Create assignments with start/end times considering working hours
5. Update tester `free_from_time` to end of last assignment

**Replanning** (`/assignments/replan`)
- Fetches all queued orders sorted by priority
- Clears existing planned assignments
- Reschedules from scratch with current priorities

### API Structure

**Resource Endpoints**
- `/orders`: CRUD operations, scheduling trigger on POST
- `/testers`: CRUD operations, maintenance status management
- `/assignments`: List/filter, state updates, completion tracking
- `/reports`: CSV export for orders and full schedule

**Response Patterns**
- Pydantic schemas for request validation and response serialization
- `ScheduleResponse` bundles order, assignments, and summary statistics
- Error handling via HTTPException with appropriate status codes

## External Dependencies

**Core Framework Stack**
- `fastapi==0.109.0`: Web framework and API routing
- `uvicorn[standard]==0.27.0`: ASGI server with WebSocket support
- `pydantic==2.7.0`: Data validation and serialization
- `SQLAlchemy==1.4.49`: ORM and database toolkit

**Frontend & Visualization**
- `streamlit==1.28.0`: Web UI framework
- `plotly==5.17.0`: Interactive charting (Gantt diagrams)
- `pandas==2.2.3`: Data manipulation for reports

**Supporting Libraries**
- `python-dotenv==1.0.0`: Environment configuration
- `python-multipart==0.0.6`: Form data parsing
- `websockets==11.0.3`: WebSocket protocol support
- `requests==2.32.0`: HTTP client for frontend→backend communication
- `pytest==7.4.2`: Testing framework

**Database**
- SQLite (built-in Python): File-based relational database at `app/db.sqlite3`

**Infrastructure**
- No external services required
- Self-contained application suitable for Replit deployment
- All data persists in local SQLite file