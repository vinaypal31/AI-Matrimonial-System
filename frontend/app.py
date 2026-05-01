import streamlit as st
import requests
import os

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Matrimonial", layout="centered")
st.title("💍 AI Matrimonial System")

# SESSION
if "token" not in st.session_state:
    st.session_state.token = None

# ---------------- AUTH ----------------
if not st.session_state.token:
    tab1, tab2, tab3 = st.tabs(["Register", "Login", "Forgot Password"])

    # REGISTER
    with tab1:
        st.subheader("Register")

        name = st.text_input("Name")
        email = st.text_input("Email")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        mobile = st.text_input("Mobile")
        dob = st.date_input("DOB")

        if st.button("Register"):
            res = requests.post(f"{BASE_URL}/auth/register", json={
                "name": name,
                "email": email,
                "username": username,
                "password": password,
                "gender": gender,
                "mobile": mobile,
                "date_of_birth": str(dob),
                "is_verified": True
            })
            st.success("Registered Successfully") if res.status_code == 200 else st.error(res.text)

    # LOGIN
    with tab2:
        st.subheader("Login")

        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            res = requests.post(f"{BASE_URL}/auth/login", json={
                "username": username,
                "password": password
            })
            if res.status_code == 200:
                st.session_state.token = res.json()["token"]
                st.success("Login Successful")
                st.rerun()
            else:
                st.error(res.text)

    # FORGOT PASSWORD
    with tab3:
        st.subheader("Forgot Password")

        email = st.text_input("Enter Email")

        if st.button("Send Reset"):
            res = requests.post(f"{BASE_URL}/auth/forgot", json={"email": email})
            st.success(res.json()) if res.status_code == 200 else st.error(res.text)

# ---------------- AFTER LOGIN ----------------
else:
    headers = {"Authorization": f"Bearer {st.session_state.token}"}

    menu = st.sidebar.selectbox("Menu", [
        "Create Profile",
        "View Profile",
        "Update Profile",
        "Matches",
        "Send Interest",
        "Received Interest",
        "Update Password",
        "Reset Password",
        "Logout"
    ])

    # CREATE PROFILE
    if menu == "Create Profile":
        st.subheader("Create Profile")

        religion = st.text_input("Religion")
        caste = st.text_input("Caste")
        height = st.text_input("Height")
        colour = st.text_input("Colour")
        education = st.text_input("Education")
        occupation = st.text_input("Occupation")
        income = st.text_input("Income")
        marital_status = st.selectbox("Status", ["Single", "Divorced"])
        location = st.text_input("Location")
        about = st.text_area("About")
        hobbies = st.text_area("Hobbies")
        interests = st.text_area("Interests")
        partner_preference = st.text_area("Partner Preference")

        if st.button("Create"):
            res = requests.post(f"{BASE_URL}/profile/create",
                json={
                    "religion": religion,
                    "caste": caste,
                    "height": height,
                    "colour": colour,
                    "education": education,
                    "occupation": occupation,
                    "income": income,
                    "marital_status": marital_status,
                    "location": location,
                    "about": about,
                    "hobbies": hobbies,
                    "interests": interests,
                    "partner_preference": partner_preference
                },
                headers=headers
            )
            st.success("Profile Created") if res.status_code == 200 else st.error(res.text)

    # VIEW PROFILE
    elif menu == "View Profile":
        res = requests.get(f"{BASE_URL}/profile/read", headers=headers)
        if res.status_code == 200:
            st.json(res.json())
        else:
            st.error(res.text)

    # UPDATE PROFILE
    elif menu == "Update Profile":
        location = st.text_input("New Location")
        income = st.text_input("New Income")

        if st.button("Update"):
            res = requests.put(f"{BASE_URL}/profile/update_profile",
                json={"location": location, "income": income},
                headers=headers
            )
            st.success("Updated") if res.status_code == 200 else st.error(res.text)

    # MATCHES
    elif menu == "Matches":
        res = requests.get(f"{BASE_URL}/profile/match", headers=headers)

        if res.status_code == 200:
            data = res.json()
            
            matches = data.get("matches", [])

            if not matches:
                st.info("No matches found 😅")
            else:
               for m in matches:
                  st.write(f"Profile {m['profile_id']} → {m['match_percentage']}%")
                  st.progress(m["match_percentage"] / 100)
        else:
            st.error(res.text)

    # SEND INTEREST
    elif menu == "Send Interest":
        user_id = st.number_input("Enter User ID", step=1)

        if st.button("Send"):
            res = requests.post(f"{BASE_URL}/profile/interest/send",
                json={"receiver_id": int(user_id)},
                headers=headers
            )
            st.success(res.json()) if res.status_code == 200 else st.error(res.text)

    # RECEIVED INTEREST
    elif menu == "Received Interest":
        res = requests.get(f"{BASE_URL}/profile/interest/received", headers=headers)

        if res.status_code == 200:
            for r in res.json():
                st.write(r)

                if st.button(f"Accept {r['id']}", key=f"a{r['id']}"):
                    requests.put(f"{BASE_URL}/profile/interest/respond",
                        json={"request_id": r["id"], "action": "accept"},
                        headers=headers
                    )
                    st.success("Accepted")

                if st.button(f"Reject {r['id']}", key=f"r{r['id']}"):
                    requests.put(f"{BASE_URL}/profile/interest/respond",
                        json={"request_id": r["id"], "action": "reject"},
                        headers=headers
                    )
                    st.error("Rejected")
        else:
            st.error(res.text)

    # UPDATE PASSWORD
    elif menu == "Update Password":
        username = st.text_input("Username")
        old = st.text_input("Old Password", type="password")
        new = st.text_input("New Password", type="password")

        if st.button("Update Password"):
            res = requests.put(f"{BASE_URL}/auth/update",
                json={
                    "username": username,
                    "old_password": old,
                    "new_password": new},
                headers=headers
            )
            st.success(res.json()) if res.status_code == 200 else st.error(res.text)

    #Forget Password
    elif menu == "Forget Password":
        st.subheader("Forget Password")

        email = st.text_input("Enter Email")

        if st.button("Send OTP"):
            res = requests.post(
                f"{BASE_URL}/auth/forget",
                json={"email" : email}
            )

            if res.status_code == 200:
                st.success("OTP sent")
            else:
                st.error(res.text)

    # RESET PASSWORD
    elif menu == "Reset Password":
        email = st.text_input("Email")
        otp = st.text_input("Enter OTP")
        new_password = st.text_input("New Password", type="password")

        if st.button("Reset"):
            res = requests.post(f"{BASE_URL}/auth/reset",
                json={
                    "email": email, 
                    "otp": otp,
                    "new_password": new_password}
            )
            st.success(res.json()) if res.status_code == 200 else st.error(res.text)

    # LOGOUT
    elif menu == "Logout":
        st.session_state.token = None
        st.rerun()