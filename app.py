import streamlit as st
import pandas as pd
import os
import base64
from datetime import datetime, timedelta

# --- Configuration & Theme ---
st.set_page_config(
    page_title="Nashik Snooker Club",
    page_icon="🎱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Helper: Background Image ---
def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_background(png_file):
    bin_str = get_base64(png_file)
    page_bg_img = '''
    <style>
    .stApp {
        background-image: linear-gradient(rgba(0, 0, 0, 0.85), rgba(0, 0, 0, 0.9)), url("data:image/png;base64,%s");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    </style>
    ''' % bin_str
    st.markdown(page_bg_img, unsafe_allow_html=True)

# --- Premium Design System ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Lato:wght@300;400;700&display=swap');

    /* Global Reset & Colors */
    :root {
        --primary-gold: #D4AF37;
        --secondary-gold: #C5A028;
        --snooker-green: #0B3B17;
        --text-main: #E0E0E0;
        --text-muted: #A0A0A0;
    }

    .stApp {
        color: var(--text-main);
        font-family: 'Lato', sans-serif;
    }

    /* Typography */
    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
        color: var(--primary-gold) !important;
        letter-spacing: 1px;
    }
    
    h1 {
        font-size: 3.5rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8);
        margin-bottom: 0.2rem !important;
    }
    
    p.subtitle {
        font-family: 'Lato', sans-serif;
        color: var(--text-muted);
        font-size: 1.1rem;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 3rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8);
    }

    /* Custom Cards */
    .glass-card {
        background: rgba(10, 10, 10, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(212, 175, 55, 0.15);
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
        margin-bottom: 2rem;
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .glass-card:hover {
        border-color: var(--primary-gold);
    }

    /* Interactive Elements */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary-gold) 0%, var(--secondary-gold) 100%);
        color: #000 !important;
        font-weight: 700 !important;
        border: none !important;
        padding: 0.6rem 2rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        border-radius: 4px !important;
        box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(212, 175, 55, 0.5);
    }

    /* Inputs Override - Making them more visible */
    .stDateInput > div > div > input, 
    .stSelectbox > div > div > div, 
    .stTextInput > div > div > input {
        background-color: rgba(20, 20, 20, 0.8) !important;
        color: var(--text-main) !important;
        border: 1px solid rgba(212, 175, 55, 0.3) !important;
        border-radius: 4px !important;
        padding-left: 10px !important;
    }
    
    .stDateInput > div > div > input:focus, 
    .stSelectbox > div > div > div:focus, 
    .stTextInput > div > div > input:focus {
        border-color: var(--primary-gold) !important;
        box-shadow: 0 0 0 1px var(--primary-gold) !important;
        background-color: rgba(30, 30, 30, 0.95) !important;
    }
    
    /* Labels */
    .stDateInput label, .stSelectbox label, .stTextInput label {
        color: var(--primary-gold) !important;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-shadow: 0 1px 2px rgba(0,0,0,0.8);
    }

    /* Slot Grid Styling */
    .slot-container {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
        gap: 10px;
    }

    .slot-box {
        padding: 12px 5px;
        text-align: center;
        border-radius: 6px;
        font-size: 0.9rem;
        font-weight: 600;
        transition: all 0.2s ease;
        text-shadow: 0 1px 2px rgba(0,0,0,0.5);
    }

    .slot-free {
        background-color: rgba(11, 59, 23, 0.6);
        border: 1px solid var(--snooker-green);
        color: #4CAF50;
    }
    
    .slot-free:hover {
        background-color: var(--snooker-green);
        color: #fff;
        cursor: default;
    }

    .slot-booked {
        background-color: rgba(255, 50, 50, 0.2);
        border: 1px solid rgba(255, 50, 50, 0.3);
        color: #ff6b6b;
        text-decoration: line-through;
        opacity: 0.7;
    }

    /* Section Headers */
    .section-header {
        color: var(--text-main);
        font-family: 'Playfair Display', serif;
        font-size: 1.5rem;
        border-bottom: 2px solid var(--primary-gold);
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
        display: inline-block;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8);
    }
    </style>
""", unsafe_allow_html=True)

# --- Database Functions (CSV) ---
DB_FILE = "bookings.csv"

def init_db():
    if not os.path.exists(DB_FILE):
        df = pd.DataFrame(columns=["customer_name", "phone", "booking_date", "time_slot", "table_id", "created_at"])
        df.to_csv(DB_FILE, index=False)

def get_bookings(date_str, table_id):
    if not os.path.exists(DB_FILE):
        return []
    df = pd.read_csv(DB_FILE)
    booked = df[(df['booking_date'] == date_str) & (df['table_id'] == table_id)]
    return booked['time_slot'].tolist()

def add_booking(name, phone, date_str, time_slot, table_id):
    init_db()
    df = pd.read_csv(DB_FILE)
    
    is_booked = not df[(df['booking_date'] == date_str) & 
                       (df['time_slot'] == time_slot) & 
                       (df['table_id'] == table_id)].empty
    
    if is_booked:
        return False, "This slot has just been booked by someone else."
    
    new_booking = pd.DataFrame([{
        "customer_name": name,
        "phone": phone,
        "booking_date": date_str,
        "time_slot": time_slot,
        "table_id": table_id,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }])
    
    df = pd.concat([df, new_booking], ignore_index=True)
    df.to_csv(DB_FILE, index=False)
    return True, "Booking Confirmed! See you at the table."

def get_all_bookings():
    if not os.path.exists(DB_FILE):
        return pd.DataFrame(columns=["customer_name", "phone", "booking_date", "time_slot", "table_id", "created_at"])
    return pd.read_csv(DB_FILE).sort_values(by=["booking_date", "time_slot"], ascending=[False, True])

# --- Main App ---
def main():
    init_db()
    
    # Set Background
    if os.path.exists("snooker_banner.png"):
        set_background("snooker_banner.png")
    
    # Hero / Header
    col_spacer_l, col_head, col_spacer_r = st.columns([1, 6, 1])
    with col_head:
        st.markdown("<div style='text-align: center; margin-top: 20px;'>", unsafe_allow_html=True)
        st.markdown("<h1>Nashik Snooker Club</h1>", unsafe_allow_html=True)
        st.markdown("<p class='subtitle'>Where Precision Meets Elegance</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Sidebar Admin
    with st.sidebar:
        st.markdown("### 🛡️ Admin Portal")
        password = st.text_input("Access Key", type="password")
        if password == "admin123":
            st.success("Authenticated")
            st.markdown("---")
            st.markdown("#### 📅 Booking Registry")
            df = get_all_bookings()
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            if st.button("↻ Refresh Registry"):
                st.rerun()
            
            with open(DB_FILE, "rb") as f:
                st.download_button("⇩ Export CSV", f, file_name="bookings.csv", mime="text/csv")
        else:
            st.caption("Restricted Access Only")

    # Main Layout
    c1, c2 = st.columns([1, 1.5], gap="large")
    
    # Left Column: Controls
    with c1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">1. Reserve Your Table</div>', unsafe_allow_html=True)
        
        selected_date = st.date_input("Select Date", min_value=datetime.today())
        date_str = selected_date.strftime("%Y-%m-%d")
        
        table_id = st.selectbox("Choose Experience", 
                                ["Table 1 (Standard Match)", "Table 2 (VIP Private Room)"])
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Booking Form
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header">3. Snookerhead Details</div>', unsafe_allow_html=True)
        
        with st.form("booking_form"):
            name = st.text_input("Snookerhead Name")
            phone = st.text_input("Contact Number")
            
            # Get slots for dropdown
            time_slots = [f"{10+i}:00 - {10+i+1}:00" for i in range(12)]
            booked_slots = get_bookings(date_str, table_id)
            available_slots = [s for s in time_slots if s not in booked_slots]
            
            if not available_slots:
                st.error("⚠️ No slots available for this date.")
                slot_choice = None
            else:
                slot_choice = st.selectbox("Confirm Time Slot", available_slots)
            
            st.markdown("<br>", unsafe_allow_html=True)
            submit = st.form_submit_button("Confirm Reservation")
            
            if submit:
                if name and phone and slot_choice:
                    success, msg = add_booking(name, phone, date_str, slot_choice, table_id)
                    if success:
                        st.balloons()
                        st.success(f"✨ {msg}")
                        st.rerun()
                    else:
                        st.error(f"❌ {msg}")
                else:
                    st.warning("Please complete all details.")
        st.markdown("</div>", unsafe_allow_html=True)

    # Right Column: Visual Availability
    with c2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">2. Availability • {date_str}</div>', unsafe_allow_html=True)
        
        # Visual Grid
        time_slots = [f"{10+i}:00 - {10+i+1}:00" for i in range(12)]
        booked_slots = get_bookings(date_str, table_id)
        
        # Create a 3-column grid layout for the slots
        cols = st.columns(3)
        for idx, slot in enumerate(time_slots):
            is_booked = slot in booked_slots
            col = cols[idx % 3]
            
            if is_booked:
                col.markdown(f'''
                    <div class="slot-box slot-booked">
                        {slot}<br>RESERVED
                    </div>
                ''', unsafe_allow_html=True)
            else:
                col.markdown(f'''
                    <div class="slot-box slot-free">
                        {slot}<br>AVAILABLE
                    </div>
                ''', unsafe_allow_html=True)
                
        st.markdown("<br><small style='color: #666;'>* Slots update in real-time. Select an available time in the form to the left.</small>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
