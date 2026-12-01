import os

import streamlit as st
import requests

# =================================
# PAGE CONFIGURATION
# =================================

st.set_page_config(
    page_title="Smart Return System",
    page_icon="ðŸ“¦",
    layout="wide"
)

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("ðŸ“¦ Smart Return & Exchange System")
st.caption("Smart Product Return Management Portal")


# =================================
# CREATE THREE TABS
# =================================

tab1, tab2, tab3 = st.tabs([
    "ðŸ›’ Register Purchase",
    "ðŸ”„ Return / Exchange",
    "ðŸ“‹ Track Request"
])


# =================================
# TAB 1: REGISTER PURCHASE
# =================================

with tab1:

    st.header("Register Product Purchase")

    with st.form("purchase_form"):

        order_id = st.text_input("Order ID")

        product_name = st.text_input("Product Name")

        price = st.number_input(
            "Product Price (â‚¹)",
            min_value=1.0,
            value=1000.0
        )

        # MOBILE CAMERA
        original_image = st.camera_input(
            "ðŸ“¸ Take Original Product Photo",
            key="original_camera"
        )

        purchase_submit = st.form_submit_button(
            "Register Purchase"
        )

    if original_image:

        st.image(
            original_image,
            caption="Original Product Photo Preview",
            width=300
        )

    if purchase_submit:

        if not order_id or not product_name or not original_image:

            st.error(
                "Please fill all fields and capture the product photo."
            )

        else:

            try:

                data = {
                    "order_id": order_id,
                    "product_name": product_name,
                    "price": price
                }

                files = {
                    "image": (
                        "original_product.jpg",
                        original_image.getvalue(),
                        "image/jpeg"
                    )
                }

                response = requests.post(
                    f"{API}/purchases",
                    data=data,
                    files=files,
                    timeout=30
                )

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        "Purchase registered successfully!"
                    )

                    st.write(
                        "**Order ID:**",
                        result["order_id"]
                    )

                    st.write(
                        "**Product:**",
                        result["product_name"]
                    )

                    st.write(
                        "**Price:**",
                        f"â‚¹{result['price']}"
                    )

                    st.image(
                        original_image,
                        caption="Saved Original Product Photo",
                        width=300
                    )

                else:

                    st.error(response.text)

            except requests.exceptions.RequestException as e:

                st.error(f"Backend connection error: {e}")


# =================================
# TAB 2: RETURN / EXCHANGE
# =================================

with tab2:

    st.header("Submit Return / Exchange Request")

    with st.form("return_form"):

        order_id = st.text_input(
            "Enter Order ID",
            key="return_order_id"
        )

        request_type = st.selectbox(
            "Request Type",
            ["Return", "Exchange"]
        )

        reason = st.selectbox(
            "Reason",
            [
                "Damaged Product",
                "Wrong Product",
                "Size Issue",
                "Quality Issue",
                "Other"
            ]
        )

        description = st.text_area(
            "Describe your problem"
        )

        # MOBILE CAMERA
        return_image = st.camera_input(
            "ðŸ“¸ Take Current Product Photo",
            key="return_camera"
        )

        return_submit = st.form_submit_button(
            "Submit Request"
        )

    if return_image:

        st.image(
            return_image,
            caption="Current Product Photo Preview",
            width=300
        )

    if return_submit:

        if not order_id or not return_image:

            st.error(
                "Order ID and captured product photo are required."
            )

        else:

            try:

                data = {
                    "order_id": order_id,
                    "request_type": request_type,
                    "reason": reason,
                    "description": description
                }

                files = {
                    "image": (
                        "returned_product.jpg",
                        return_image.getvalue(),
                        "image/jpeg"
                    )
                }

                response = requests.post(
                    f"{API}/returns",
                    data=data,
                    files=files,
                    timeout=30
                )

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        result["message"]
                    )

                    st.subheader("Request Summary")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Product Price",
                        f"â‚¹{result['purchase_price']}"
                    )

                    col2.metric(
                        "Deduction",
                        f"{result['deduction_percent']}%"
                    )

                    col3.metric(
                        "Final Amount",
                        f"â‚¹{result['final_amount']}"
                    )

                    st.write(
                        "Deduction Amount:",
                        f"â‚¹{result['deduction_amount']}"
                    )

                    st.write(
                        "Request Status:",
                        result["status"]
                    )

                    st.image(
                        return_image,
                        caption="Submitted Return Product Photo",
                        width=300
                    )

                else:

                    st.error(response.text)

            except requests.exceptions.RequestException as e:

                st.error(f"Backend connection error: {e}")


# =================================
# TAB 3: TRACK REQUEST
# =================================

with tab3:

    st.header("ðŸ“‹ Track Your Request")

    st.write(
        "Enter your Order ID to check your Return / Exchange status."
    )

    with st.form("tracking_form"):

        tracking_order_id = st.text_input(
            "Enter Order ID"
        )

        track_submit = st.form_submit_button(
            "Track Request"
        )

    if track_submit:

        if not tracking_order_id:

            st.warning(
                "Please enter your Order ID"
            )

        else:

            try:

                response = requests.get(
                    f"{API}/track/{tracking_order_id}",
                    timeout=10
                )

                if response.status_code == 200:

                    results = response.json()

                    st.success("Request Found!")

                    for request_data in results:

                        st.divider()

                        st.subheader(
                            f"Request ID: {request_data['request_id']}"
                        )

                        st.write(
                            "**Order ID:**",
                            request_data["order_id"]
                        )

                        st.write(
                            "**Product Name:**",
                            request_data["product_name"]
                        )

                        st.write(
                            "**Request Type:**",
                            request_data["request_type"]
                        )

                        st.write(
                            "**Reason:**",
                            request_data["reason"]
                        )

                        status = request_data["status"]

                        if status == "Approved":

                            st.success(
                                "âœ… Request Approved"
                            )

                        elif status == "Rejected":

                            st.error(
                                "âŒ Request Rejected"
                            )

                        else:

                            st.info(
                                "â³ Request Pending"
                            )

                        st.metric(
                            "Refund Amount",
                            f"â‚¹{request_data['refund_amount']}"
                        )

                        st.write(
                            "**Request Time:**",
                            request_data["request_time"]
                        )

                elif response.status_code == 404:

                    st.error(
                        "No Return / Exchange request found for this Order ID."
                    )

                else:

                    st.error(response.text)

            except requests.exceptions.RequestException as e:

                st.error(f"Backend connection error: {e}")


