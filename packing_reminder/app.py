"""Streamlit interface. Run with:  streamlit run app.py"""
import streamlit as st

import logic

st.set_page_config(page_title="Smart Packing Reminder", page_icon="🎒")

if "data" not in st.session_state:
    st.session_state.data = logic.load_data()
    st.session_state.version = 0   # gives each new checklist fresh checkboxes
data = st.session_state.data

st.title("🎒 Smart Packing Reminder")
st.caption("So that you never forget something important on a trip or hostel return.")

new_tab, check_tab, history_tab = st.tabs(["New Trip", "Checklist", "Forgotten History"])

with new_tab:
    with st.form("trip_form"):
        trip_type = st.selectbox("Trip type", logic.TRIP_TYPES)
        days = st.number_input("Number of days", 1, 60, 3)
        weather = st.selectbox("Weather", logic.WEATHER)
        create = st.form_submit_button("Create checklist")
    if create:
        data["trip"] = {
            "type": trip_type,
            "items": logic.generate_checklist(trip_type, int(days), weather,
                                              data["forgotten"]),
        }
        st.session_state.version += 1
        logic.save_data(data)
        st.success("Checklist created. Open the Checklist tab.")

with check_tab:
    trip = data["trip"]
    if not trip:
        st.info("Create a trip first.")
    else:
        items = trip["items"]
        st.subheader(trip["type"])

        with st.form("add_form", clear_on_submit=True):
            name = st.text_input("Add your own item")
            important = st.checkbox("This is important")
            if st.form_submit_button("Add item"):
                if not logic.add_item(items, name, important):
                    st.warning("Enter a new item name.")

        for index, item in enumerate(items):
            label = item["name"] + (" ⭐" if item["important"] else "")
            if item["name"] in data["forgotten"]:
                label += f" (forgotten {data['forgotten'][item['name']]}x before)"
            item["packed"] = st.checkbox(
                label, value=item["packed"],
                key=f"item_{st.session_state.version}_{index}")
        logic.save_data(data)

        packed, total = logic.progress(items)
        st.progress(packed / total, text=f"{packed} of {total} items packed")

        st.divider()
        if st.button("🚪 I am about to leave"):
            missing = logic.missing_important(items)
            if missing:
                st.error("STOP! Important items not packed: " + ", ".join(missing))
            elif packed < total:
                st.warning("All important items are packed. Some optional items are left.")
            else:
                st.success("Everything is packed. Happy journey!")

        with st.form("forgot_form", clear_on_submit=True):
            st.write("**After the trip:** did you forget anything?")
            forgot = st.multiselect("Select from the list", [i["name"] for i in items])
            other = st.text_input("Something not in the list")
            if st.form_submit_button("Save and finish trip"):
                names = forgot + ([other.strip().capitalize()] if other.strip() else [])
                logic.record_forgotten(data["forgotten"], list(dict.fromkeys(names)))
                data["trip"] = None
                logic.save_data(data)
                st.rerun()

with history_tab:
    if not data["forgotten"]:
        st.info("Nothing recorded yet.")
    else:
        ranked = sorted(data["forgotten"].items(), key=lambda x: x[1], reverse=True)
        st.table([{"Item": n, "Times forgotten": c} for n, c in ranked])
        st.bar_chart(data["forgotten"])
        if st.button("Clear history"):
            data["forgotten"] = {}
            logic.save_data(data)
            st.rerun()
