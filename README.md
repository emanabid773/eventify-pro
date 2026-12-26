# EVENTIFY PRO — Event Management System

A Streamlit + Python OOP-oriented academic project with SQLite persistence.

## Included modules
- Object-oriented domain models (`User`, `Event`, `Booking`, `Payment`, `Ticket`)
- Role-based login: administrator, organiser and attendee
- Event discovery, search and category filtering
- Event creation, editing, publishing and cancellation
- Seat availability checks and booking confirmation
- Simulated payments and unique booking references
- QR ticket generation
- Booking cancellation and notifications
- Attendee reviews
- Admin analytics, user role management and CSV reports
- Organiser workspace and attendee export

## Run locally
1. Install Python 3.10 or newer.
2. Extract the ZIP file.
3. Open a terminal in the extracted folder.
4. Run:

   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```

## First administrator login
- Email: `admin@eventify.local`
- Password: `Admin@123`

Change this demo password in a real deployment. The project uses a local SQLite database
(`eventify.db`) which is created automatically on first launch.

## Deploy on Streamlit Community Cloud
Upload the extracted project files to a GitHub repository. In Streamlit Community Cloud,
select `streamlit_app.py` as the main file and deploy.

## Academic project notes
- Payment is a simulation only; it does not connect to a bank or payment gateway.
- QR tickets contain booking details for a classroom demonstration; no live gate-scanning
  or external ticket validation service is configured.
- This is a learning project. Review and test the code before public production use.
