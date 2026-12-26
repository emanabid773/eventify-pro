"""EVENTIFY PRO — Streamlit event management application."""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, time
from config import APP_NAME, TAGLINE, DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD
from database import initialize_database, query_all, query_one, scalar, execute
from auth import ensure_default_admin, create_user, authenticate, require_role
from services import (
    create_event, update_event, delete_event, list_events, get_event,
    seats_remaining, make_booking, cancel_booking, user_bookings,
    all_bookings, notifications, mark_notifications_read, add_review,
    event_reviews, dashboard_metrics, organiser_events, organiser_booking_list
)
from utils import money, dataframe_download, ticket_qr

st.set_page_config(page_title=APP_NAME, page_icon=None, layout="wide")
initialize_database()
ensure_default_admin()

st.markdown("""
<style>
/* EVENTIFY PRO — vibrant lavender, violet and coral visual system */
:root {
    --ev-primary: #7047EB;
    --ev-primary-dark: #5631C9;
    --ev-lavender: #F1ECFF;
    --ev-ink: #242044;
    --ev-muted: #77738F;
    --ev-coral: #FF718D;
    --ev-teal: #28B9AD;
}
.block-container {
    padding-top: 1.65rem;
    padding-bottom: 3rem;
    max-width: 1480px;
}
[data-testid="stAppViewContainer"] {
    background:
      radial-gradient(ellipse at 8% 0%, rgba(112,71,235,.075), transparent 34%),
      linear-gradient(180deg, #FBFAFF 0%, #F7F5FF 100%);
}
[data-testid="stHeader"] { background: rgba(251,250,255,.82); }
h1, h2, h3 { color: var(--ev-ink); letter-spacing: -.025em; }
h1 { font-weight: 800; }
h2, h3 { font-weight: 750; }
p, label, .stMarkdown { color: #393653; }
.hero {
    position: relative;
    overflow: hidden;
    padding: 1.8rem 2rem;
    border-radius: 24px;
    background: linear-gradient(118deg, #5631C9 0%, #7047EB 52%, #A56AF2 100%);
    color: #fff;
    margin-bottom: 1.45rem;
    box-shadow: 0 14px 34px rgba(91, 55, 190, .20);
}
.hero:after {
    content: "";
    position: absolute;
    right: 5%;
    top: -42px;
    font-size: 170px;
    line-height: 1;
    color: rgba(255,255,255,.12);
    transform: rotate(12deg);
}
.hero h1 { color: #fff !important; font-size: 2.35rem; margin: 0; font-weight: 850; }
.hero p { color: #F0EAFE !important; margin: .45rem 0 0; font-size: 1rem; }
.metric-card {
    padding: 1rem;
    border: 1px solid rgba(112,71,235,.15);
    border-radius: 17px;
    background: #fff;
}
div[data-testid="stMetric"] {
    padding: 16px 17px;
    border: 1px solid rgba(112,71,235,.14);
    border-radius: 17px;
    background: linear-gradient(145deg, #fff 0%, #F8F5FF 100%);
    box-shadow: 0 5px 18px rgba(50,35,100,.045);
}
div[data-testid="stMetric"] label { color: #77718F; font-weight: 650; }
div[data-testid="stMetricValue"] { color: #5631C9; font-weight: 800; }
div[data-testid="stMetricDelta"] { font-weight: 650; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #211747 0%, #35216F 58%, #4D2E91 100%);
}
[data-testid="stSidebar"] * { color: #F7F3FF !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px;
    padding: 5px 8px;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.18); }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border: 0;
    border-radius: 11px;
    min-height: 2.65rem;
    color: white;
    font-weight: 700;
    background: linear-gradient(110deg, #7047EB, #8C5CF0);
    box-shadow: 0 5px 13px rgba(112,71,235,.18);
    transition: transform .16s ease, box-shadow .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    color: white;
    border: 0;
    background: linear-gradient(110deg, #5631C9, #7047EB);
    transform: translateY(-1px);
    box-shadow: 0 8px 18px rgba(112,71,235,.25);
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input {
    border-radius: 10px;
    border-color: #DDD5F6;
    background: #fff;
}
div[data-baseweb="select"] > div {
    border-radius: 10px;
    border-color: #DDD5F6;
}
[data-testid="stTabs"] button[role="tab"] { font-weight: 700; }
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #7047EB;
    border-bottom-color: #7047EB;
}
div[data-testid="stExpander"] {
    border: 1px solid rgba(112,71,235,.17);
    border-radius: 14px;
    background: rgba(255,255,255,.78);
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 17px;
    border-color: rgba(112,71,235,.16);
    background: rgba(255,255,255,.82);
}
[data-testid="stDataFrame"] { border: 1px solid #E8E1FA; border-radius: 12px; }
hr { border-color: #E8E1FA; }
.small-muted { color: var(--ev-muted); font-size: .9rem; }
@media (max-width: 700px) {
    .hero { padding: 1.35rem; border-radius: 18px; }
    .hero h1 { font-size: 1.8rem; }
    .hero:after { right: -2%; font-size: 115px; }
}

/* Readable light controls: explicit backgrounds + dark foregrounds */
[data-testid="stAppViewContainer"] div[data-baseweb="select"] > div,
[data-testid="stAppViewContainer"] div[data-baseweb="select"] [role="combobox"],
[data-testid="stAppViewContainer"] div[data-baseweb="input"] > div,
[data-testid="stAppViewContainer"] div[data-baseweb="textarea"] > div {
    background-color: #FFFFFF !important;
    color: #17152B !important;
    border-color: #CFC4EE !important;
}
[data-testid="stAppViewContainer"] div[data-baseweb="select"] *,
[data-testid="stAppViewContainer"] div[data-baseweb="input"] *,
[data-testid="stAppViewContainer"] div[data-baseweb="textarea"] * {
    color: #17152B !important;
}
[data-testid="stAppViewContainer"] div[data-baseweb="select"] svg {
    fill: #45415A !important;
    color: #45415A !important;
}
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"] {
    background-color: #FFFFFF !important;
    color: #17152B !important;
}
[role="option"] {
    background-color: #FFFFFF !important;
    color: #17152B !important;
}
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: #F1ECFF !important;
    color: #211442 !important;
}
[data-testid="stAppViewContainer"] [data-testid="stAlert"] {
    background-color: #F1ECFF !important;
    border: 1px solid #D9CDF8 !important;
    color: #211442 !important;
}
[data-testid="stAppViewContainer"] [data-testid="stAlert"] *,
[data-testid="stAppViewContainer"] [data-testid="stAlert"] p {
    color: #211442 !important;
}



/* FINAL ACCESSIBILITY PALETTE: light surfaces, dark text and dark symbols */
:root {
    color-scheme: light !important;
}
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: #FBFAFF !important;
    color: #17152B !important;
}

/* Text remains dark throughout the main app */
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] div,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 {
    color: #17152B;
}

/* Input and select surfaces stay light */
[data-testid="stAppViewContainer"] input,
[data-testid="stAppViewContainer"] textarea,
[data-testid="stAppViewContainer"] div[data-baseweb="input"] > div,
[data-testid="stAppViewContainer"] div[data-baseweb="textarea"] > div,
[data-testid="stAppViewContainer"] div[data-baseweb="select"] > div,
[data-testid="stAppViewContainer"] div[data-baseweb="select"] [role="combobox"] {
    background: #FFFFFF !important;
    color: #17152B !important;
    -webkit-text-fill-color: #17152B !important;
    border-color: #CFC4EE !important;
}

/* Dropdown selected value and menu options */
[data-baseweb="select"] *,
[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[role="listbox"] *,
[role="option"] {
    color: #17152B !important;
    -webkit-text-fill-color: #17152B !important;
}
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {
    background: #FFFFFF !important;
}
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background: #F0EBFF !important;
}

/* Arrows, chevrons, clear buttons and other UI symbols */
[data-testid="stAppViewContainer"] svg,
[data-testid="stAppViewContainer"] [data-baseweb="select"] svg,
[data-testid="stAppViewContainer"] button svg,
[data-testid="stAppViewContainer"] [role="button"] svg {
    color: #211442 !important;
    fill: #211442 !important;
    stroke: #211442 !important;
    opacity: 1 !important;
}
[data-testid="stAppViewContainer"] button,
[data-testid="stAppViewContainer"] [role="button"] {
    color: #211442 !important;
}

/* Informational and empty-state panels are pale, never dark */
[data-testid="stAppViewContainer"] [data-testid="stAlert"],
[data-testid="stAppViewContainer"] [data-testid="stNotification"],
[data-testid="stAppViewContainer"] [data-testid="stInfo"],
[data-testid="stAppViewContainer"] [data-testid="stWarning"],
[data-testid="stAppViewContainer"] [data-testid="stSuccess"] {
    background: #F0EBFF !important;
    color: #211442 !important;
    border: 1px solid #D8CCF4 !important;
}
[data-testid="stAppViewContainer"] [data-testid="stAlert"] *,
[data-testid="stAppViewContainer"] [data-testid="stNotification"] *,
[data-testid="stAppViewContainer"] [data-testid="stInfo"] *,
[data-testid="stAppViewContainer"] [data-testid="stWarning"] *,
[data-testid="stAppViewContainer"] [data-testid="stSuccess"] * {
    color: #211442 !important;
}

/* Keep muted helper text readable rather than pale */
[data-testid="stAppViewContainer"] small,
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] {
    color: #514B66 !important;
}

/* Sidebar uses a light surface too, with dark readable text and symbols */
[data-testid="stSidebar"] {
    background: #F2EEFC !important;
}
[data-testid="stSidebar"] *,
[data-testid="stSidebar"] svg {
    color: #211442 !important;
    fill: #211442 !important;
    stroke: #211442 !important;
}

</style>
""", unsafe_allow_html=True)

def hero():
    st.markdown(
        f'<div class="hero"><h1>{APP_NAME}</h1>'
        f'<p>{TAGLINE} &nbsp; • &nbsp; Discover. Connect. Celebrate.</p></div>',
        unsafe_allow_html=True
    )

def show_login():
    hero()
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(
            """
            <div style="
                padding: 1.7rem 1.65rem;
                border-radius: 22px;
                background: linear-gradient(145deg, #EEE8FF 0%, #FFF0F4 100%);
                border: 1px solid #E4DAFF;
                min-height: 315px;">
              
              <h2 style="color:#35216F; margin:.55rem 0;">Your next great experience starts here.</h2>
              <p style="color:#625A7D; font-size:1.02rem;">
                Discover experiences, reserve your place, and manage every detail
                in one beautiful event hub.
              </p>
              <div style="margin-top:1.2rem; color:#493B78; line-height:2.0;">
                Discover seminars, concerts and celebrations<br>
                Book tickets and access digital confirmations<br>
                Organisers can track events and attendance
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with right:
        tab_login, tab_register = st.tabs(["Sign in", "Create account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)
            if submitted:
                user = authenticate(email, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")
        with tab_register:
            with st.form("register_form"):
                name = st.text_input("Full name")
                new_email = st.text_input("Email")
                phone = st.text_input("Phone (optional)")
                new_password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm password", type="password")
                role = st.selectbox("Account type", ["attendee", "organiser"])
                submitted = st.form_submit_button("Create account", use_container_width=True)
            if submitted:
                if new_password != confirm:
                    st.error("Passwords do not match.")
                else:
                    try:
                        create_user(name, new_email, new_password, role, phone)
                        st.success("Account created. You can now sign in.")
                    except Exception as exc:
                        st.error(str(exc))
    with st.expander("Demo administrator access"):
        st.code(f"Email: {DEFAULT_ADMIN_EMAIL}\nPassword: {DEFAULT_ADMIN_PASSWORD}")
        st.caption("Change the demo password before using this application beyond a classroom demo.")

def metric_row(metrics):
    cols = st.columns(4)
    items = [
        ("Total events", metrics["events"], ""),
        ("Confirmed bookings", metrics["bookings"], ""),
        ("Registered users", metrics["users"], ""),
        ("Revenue (demo)", money(metrics["revenue"]), "")
    ]
    for col, (label, value, icon) in zip(cols, items):
        col.metric(f"{icon} {label}", value)

def event_card(event, user):
    with st.container(border=True):
        a, b = st.columns([3, 1])
        with a:
            st.subheader(event["title"])
            st.caption(f"{event['category']} • {event['city']} • {event['event_date']} at {event['event_time']}")
            st.write(event["description"] or "An exciting event experience.")
            st.write(f"{event['venue']}  |  {seats_remaining(event['id'])} seats left")
            st.write(f"**Ticket price: {money(event['price'])}**")
        with b:
            st.write("")
            st.write("")
            if st.button("View & book", key=f"view_{event['id']}", use_container_width=True):
                st.session_state.selected_event = event["id"]
                st.session_state.page = "Event details"
                st.rerun()

def page_discover(user):
    st.title("Discover events")
    c1,c2,c3 = st.columns([2,1,1])
    search = c1.text_input("Search by event, venue or city")
    categories = ["All"] + sorted({r["category"] for r in list_events(status="Published")})
    category = c2.selectbox("Category", categories)
    sort = c3.selectbox("Sort by", ["Upcoming first", "Price: low to high", "Price: high to low"])
    events = list_events(search, category, "Published")
    events = [e for e in events if e["event_date"] >= str(date.today())]
    if sort == "Price: low to high":
        events = sorted(events, key=lambda x: x["price"])
    elif sort == "Price: high to low":
        events = sorted(events, key=lambda x: x["price"], reverse=True)
    st.caption(f"{len(events)} event(s) found")
    if not events:
        st.info("No events match your search. Try another keyword or category.")
    for event in events:
        event_card(event, user)

def page_event_details(user):
    event_id = st.session_state.get("selected_event")
    event = get_event(event_id) if event_id else None
    if not event:
        st.warning("Choose an event from Discover first.")
        return
    if st.button("← Back to discovery"):
        st.session_state.page = "Discover"
        st.rerun()
    st.title(event["title"])
    st.caption(f"{event['category']} • {event['city']} • {event['event_date']} • {event['event_time']}")
    left,right = st.columns([1.5,1])
    with left:
        st.subheader("About this event")
        st.write(event["description"])
        st.write(f"**Venue:** {event['venue']}, {event['city']}")
        st.write(f"**Organiser:** {event['organiser_id']}")
        st.subheader("Attendee reviews")
        reviews = event_reviews(event_id)
        if reviews:
            for review in reviews:
                st.write(f"{review['rating']}/5 — **{review['name']}**")
                st.caption(review["comment"])
        else:
            st.caption("No reviews yet.")
    with right:
        st.metric("Available seats", seats_remaining(event_id))
        st.metric("Ticket price", money(event["price"]))
        with st.form("booking_form"):
            quantity = st.number_input("Number of tickets", 1, 10, 1)
            method = st.selectbox("Demo payment method",
                                  ["Card (simulation)", "Bank transfer (simulation)", "Pay at venue"])
            submit = st.form_submit_button("Confirm booking", use_container_width=True)
        if submit:
            try:
                booking_id, code = make_booking(user["id"], event_id, quantity, method)
                st.success(f"Booking confirmed! Your code is {code}")
                st.session_state.last_booking = booking_id
            except Exception as exc:
                st.error(str(exc))
        with st.expander("Leave a review"):
            with st.form("review_form"):
                rating = st.slider("Rating", 1, 5, 5)
                comment = st.text_area("Your experience")
                send = st.form_submit_button("Submit review")
            if send:
                try:
                    add_review(user["id"], event_id, rating, comment)
                    st.success("Thank you for your feedback.")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

def page_my_bookings(user):
    st.title("My bookings & digital tickets")
    bookings = user_bookings(user["id"])
    if not bookings:
        st.info("You have not booked an event yet.")
        return
    for booking in bookings:
        with st.container(border=True):
            c1,c2,c3 = st.columns([2,1,1])
            c1.subheader(booking["title"])
            c1.caption(f"{booking['event_date']} • {booking['event_time']} • {booking['venue']}")
            c2.metric("Tickets", booking["quantity"])
            c2.write(money(booking["total"]))
            c3.write(f"**{booking['status']}**")
            c3.caption(booking["booking_code"])
            if booking["status"] == "Confirmed":
                qr = ticket_qr(booking["booking_code"], booking["title"], user["name"])
                st.download_button("Download QR ticket", qr,
                    file_name=f"{booking['booking_code']}.png", mime="image/png",
                    key=f"qr_{booking['id']}")
                if st.button("Cancel booking", key=f"cancel_{booking['id']}"):
                    try:
                        cancel_booking(booking["id"], user["id"])
                        st.success("Booking cancelled.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

def page_notifications(user):
    st.title("Notifications")
    items = notifications(user["id"])
    if not items:
        st.info("You are all caught up.")
    for item in items:
        prefix = ""
        st.write(f"{prefix} {item['message']}")
        st.caption(item["created_at"])
    if items and st.button("Mark all as read"):
        mark_notifications_read(user["id"])
        st.rerun()

def event_form(prefix, existing=None):
    existing = dict(existing) if existing else {}
    with st.form(prefix):
        title = st.text_input("Event title", existing.get("title", ""))
        categories = ["Conference", "Seminar", "Concert", "Wedding", "Workshop",
                      "Sports", "Exhibition", "Community", "Other"]
        category = st.selectbox("Category", categories,
            index=categories.index(existing["category"]) if existing.get("category") in categories else 0)
        description = st.text_area("Description", existing.get("description", ""))
        venue = st.text_input("Venue", existing.get("venue", ""))
        city = st.text_input("City", existing.get("city", "Lahore"))
        event_date = st.date_input("Event date", value=date.fromisoformat(existing["event_date"]) if existing.get("event_date") else date.today())
        event_time = st.time_input("Event time", value=time.fromisoformat(existing["event_time"]) if existing.get("event_time") else time(17,0))
        capacity = st.number_input("Total capacity", min_value=1, max_value=100000,
                                   value=int(existing.get("capacity", 100)))
        price = st.number_input("Ticket price (PKR)", min_value=0.0,
                                value=float(existing.get("price", 500)), step=100.0)
        status = st.selectbox("Publication status", ["Published", "Draft", "Cancelled"],
                              index=["Published","Draft","Cancelled"].index(existing.get("status","Published")))
        image_url = st.text_input("Event image URL (optional)", existing.get("image_url", ""))
        submitted = st.form_submit_button("Save event", use_container_width=True)
    if submitted:
        if not title.strip() or not venue.strip() or not city.strip():
            st.error("Title, venue and city are required.")
            return None
        return dict(title=title, category=category, description=description,
                    venue=venue, city=city, event_date=event_date,
                    event_time=event_time, capacity=capacity, price=price,
                    status=status, image_url=image_url)
    return None

def page_manage_events(user):
    st.title("Event management")
    tab1,tab2 = st.tabs(["Create event", "Manage existing"])
    with tab1:
        data = event_form("create_event")
        if data:
            try:
                create_event(data, user["id"])
                st.success("Event created successfully.")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
    with tab2:
        events = organiser_events(user["id"]) if user["role"] == "organiser" else list_events(status="All")
        if not events:
            st.info("No events to manage.")
        for event in events:
            with st.expander(f"{event['title']} — {event['status']}"):
                data = event_form(f"edit_{event['id']}", event)
                if data:
                    update_event(event["id"], data)
                    st.success("Event updated.")
                    st.rerun()
                if st.button("Delete event", key=f"delete_{event['id']}"):
                    try:
                        delete_event(event["id"])
                        st.success("Event deleted.")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

def page_admin_dashboard():
    st.title("Administrator dashboard")
    metrics = dashboard_metrics()
    metric_row(metrics)
    st.divider()
    left,right = st.columns(2)
    with left:
        st.subheader("Bookings by event")
        rows = query_all("""SELECT e.title,COUNT(b.id) AS bookings FROM events e
                            LEFT JOIN bookings b ON e.id=b.event_id AND b.status='Confirmed'
                            GROUP BY e.id ORDER BY bookings DESC""")
        if rows:
            fig = px.bar(pd.DataFrame([dict(r) for r in rows]), x="title", y="bookings",
                         title="Confirmed bookings", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Event categories")
        rows = query_all("SELECT category,COUNT(*) AS total FROM events GROUP BY category")
        if rows:
            fig = px.pie(pd.DataFrame([dict(r) for r in rows]),
                         names="category", values="total", hole=.45)
            st.plotly_chart(fig, use_container_width=True)
    st.subheader("Recent bookings")
    rows = all_bookings()[:12]
    if rows:
        st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True)

def page_admin_users():
    st.title("User administration")
    users = query_all("SELECT id,name,email,role,phone,created_at FROM users ORDER BY created_at DESC")
    st.dataframe(pd.DataFrame([dict(u) for u in users]), use_container_width=True)
    st.subheader("Change user role")
    choices = query_all("SELECT id,name,email,role FROM users WHERE role!='admin'")
    if choices:
        mapping = {f"{u['name']} ({u['email']})": u["id"] for u in choices}
        selected = st.selectbox("Select account", list(mapping))
        role = st.selectbox("New role", ["attendee", "organiser"])
        if st.button("Update role"):
            execute("UPDATE users SET role=? WHERE id=?", (role, mapping[selected]))
            st.success("Role updated.")
            st.rerun()

def page_reports():
    st.title("Reports & exports")
    bookings = all_bookings()
    events = list_events(status="All")
    c1,c2 = st.columns(2)
    c1.metric("Bookings in database", len(bookings))
    c2.metric("Events in database", len(events))
    if bookings:
        content, filename = dataframe_download(bookings, "eventify_bookings.csv")
        st.download_button("Download bookings CSV", content, filename,
                           mime="text/csv")
        frame = pd.DataFrame([dict(x) for x in bookings])
        st.dataframe(frame, use_container_width=True)
    if events:
        content, filename = dataframe_download(events, "eventify_events.csv")
        st.download_button("Download events CSV", content, filename,
                           mime="text/csv")
    st.caption("Payment processing in this academic project is simulated; no real money is charged.")

def page_organiser_overview(user):
    st.title("Organiser workspace")
    events = organiser_events(user["id"])
    bookings = organiser_booking_list(user["id"])
    c1,c2,c3 = st.columns(3)
    c1.metric("My events", len(events))
    c2.metric("Attendee bookings", len(bookings))
    c3.metric("Tickets sold", sum(int(b["quantity"]) for b in bookings if b["status"]=="Confirmed"))
    st.subheader("My event performance")
    if events:
        st.dataframe(pd.DataFrame([dict(e) for e in events]), use_container_width=True)
    st.subheader("Attendee list")
    if bookings:
        st.dataframe(pd.DataFrame([dict(b) for b in bookings]), use_container_width=True)
        content,_ = dataframe_download(bookings, "my_attendees.csv")
        st.download_button("Export attendee list", content, "my_attendees.csv",
                           mime="text/csv")

def main():
    user = st.session_state.get("user")
    if not user:
        show_login()
        return
    with st.sidebar:
        st.title("EVENTIFY PRO")
        st.write(f"Signed in as **{user['name']}**")
        st.caption(f"Role: {user['role'].title()}")
        if user["role"] == "admin":
            pages = ["Dashboard", "Discover", "Event details", "Event management",
                     "Users", "Reports", "Notifications"]
        elif user["role"] == "organiser":
            pages = ["Organiser overview", "Discover", "Event details",
                     "Event management", "My bookings", "Notifications"]
        else:
            pages = ["Discover", "Event details", "My bookings", "Notifications"]
        default_page = st.session_state.get("page", pages[0])
        if default_page not in pages:
            default_page = pages[0]
        page = st.radio("Navigation", pages, index=pages.index(default_page))
        st.session_state.page = page
        st.divider()
        if st.button("Sign out", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    if page == "Discover":
        page_discover(user)
    elif page == "Event details":
        page_event_details(user)
    elif page == "My bookings":
        page_my_bookings(user)
    elif page == "Notifications":
        page_notifications(user)
    elif page == "Event management":
        page_manage_events(user)
    elif page == "Dashboard" and require_role(user, "admin"):
        page_admin_dashboard()
    elif page == "Users" and require_role(user, "admin"):
        page_admin_users()
    elif page == "Reports" and require_role(user, "admin"):
        page_reports()
    elif page == "Organiser overview" and require_role(user, "organiser"):
        page_organiser_overview(user)
    else:
        st.info("Choose a section from the navigation.")

if __name__ == "__main__":
    main()
