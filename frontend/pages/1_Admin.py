
import streamlit as st
import requests
import pandas as pd
import os
import cv2

from skimage.metrics import structural_similarity as ssim


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Admin Dashboard | SmartReturn",
    page_icon="ðŸ“¦",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "https://smart-return-backend.onrender.com"


# ==========================================
# SESSION AUTHENTICATION
# ==========================================

if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    st.stop()

user = st.session_state.get("user") or {}

USER_ROLE = str(
    user.get("role", "")
).strip().lower()

if USER_ROLE != "admin":
    st.error(
        f"Admin access required. Current role: {USER_ROLE or 'Unknown'}"
    )
    st.stop()

TOKEN = st.session_state.get("token")

if not TOKEN:
    st.error("Login token missing. Please login again.")
    st.stop()

HEADERS = {
    "Authorization": f"Bearer {TOKEN}"
}


# ==========================================
# PROJECT PATH
# ==========================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

UPLOAD_DIR = os.path.join(
    PROJECT_ROOT,
    "uploads"
)


# ==========================================
# LOAD CSS
# ==========================================

CSS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "assets",
    "style.css"
)

if os.path.exists(CSS_PATH):
    with open(CSS_PATH, "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )


# ==========================================
# ADMIN STYLING
# ==========================================

st.markdown(
    """
    <style>

    .admin-header {
        background: linear-gradient(110deg, #eff6ff, #ffffff);
        border: 1px solid #dbeafe;
        border-radius: 18px;
        padding: 25px 30px;
        margin-bottom: 20px;
    }

    .admin-header h1 {
        color: #172033;
        font-size: 30px;
        margin-bottom: 5px;
    }

    .admin-header p {
        color: #64748b;
        margin-bottom: 0;
    }

    .section-heading {
        font-size: 21px;
        font-weight: 750;
        color: #172033;
        margin-bottom: 5px;
    }

    .section-description {
        font-size: 13px;
        color: #64748b;
        margin-bottom: 18px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# SESSION STATE
# ==========================================

if "ai_results" not in st.session_state:
    st.session_state.ai_results = {}


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def safe_number(value, default=0):

    try:
        return float(value) if value is not None else default

    except (ValueError, TypeError):
        return default


def api_error(response):

    try:
        return response.json().get(
            "detail",
            response.text
        )

    except Exception:
        return response.text


def api_request(method, endpoint, **kwargs):

    kwargs.setdefault("headers", HEADERS)
    kwargs.setdefault("timeout", 30)

    return requests.request(
        method,
        f"{API_URL}{endpoint}",
        **kwargs
    )


def get_full_image_path(image_path):

    if not image_path:
        return None

    if os.path.isabs(image_path):
        return image_path

    return os.path.normpath(
        os.path.join(PROJECT_ROOT, image_path)
    )


def image_exists(image_path):

    return (
        image_path is not None
        and os.path.isfile(image_path)
    )


# ==========================================
# IMAGE SIMILARITY
# ==========================================

def compare_product_images(original_path, returned_path):

    original = cv2.imread(original_path)
    returned = cv2.imread(returned_path)

    if original is None or returned is None:
        return None

    original = cv2.resize(original, (500, 500))
    returned = cv2.resize(returned, (500, 500))

    original_gray = cv2.cvtColor(
        original,
        cv2.COLOR_BGR2GRAY
    )

    returned_gray = cv2.cvtColor(
        returned,
        cv2.COLOR_BGR2GRAY
    )

    score, difference = ssim(
        original_gray,
        returned_gray,
        full=True,
        data_range=255
    )

    return max(0, min(100, score * 100))


# ==========================================
# DAMAGE INDICATORS
# ==========================================

def detect_possible_damage(image_path):

    image = cv2.imread(image_path)

    if image is None:
        return None, "Unable to read returned image."

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(gray, 100, 200)

    edge_density = (
        cv2.countNonZero(edges) / edges.size
    ) * 100

    laplacian = cv2.Laplacian(
        gray,
        cv2.CV_64F
    )

    surface_variation = laplacian.var()

    result = {
        "edge_density": round(edge_density, 2),
        "surface_variation": round(surface_variation, 2)
    }

    message = (
        "Image indicators calculated. "
        "These measurements cannot independently confirm physical damage."
    )

    return result, message


# ==========================================
# VISUAL DIFFERENCE
# ==========================================

def generate_difference_map(original_path, returned_path):

    original = cv2.imread(original_path)
    returned = cv2.imread(returned_path)

    if original is None or returned is None:
        return None

    original = cv2.resize(original, (500, 500))
    returned = cv2.resize(returned, (500, 500))

    original_gray = cv2.cvtColor(
        original,
        cv2.COLOR_BGR2GRAY
    )

    returned_gray = cv2.cvtColor(
        returned,
        cv2.COLOR_BGR2GRAY
    )

    difference = cv2.absdiff(
        original_gray,
        returned_gray
    )

    _, threshold = cv2.threshold(
        difference,
        30,
        255,
        cv2.THRESH_BINARY
    )

    heatmap = cv2.applyColorMap(
        difference,
        cv2.COLORMAP_JET
    )

    return heatmap, threshold


# ==========================================
# AI DETECTION
# ==========================================

def run_ai_detection(request_id):

    try:

        response = api_request(
            "POST",
            f"/ai-detect/{request_id}",
            timeout=120
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:

        return {
            "error": str(e)
        }


# ==========================================
# LOGOUT
# ==========================================

def logout():

    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.token = None

    st.rerun()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## ðŸ“¦ SmartReturn")

    st.caption("ADMIN CONTROL PANEL")

    st.divider()

    st.markdown("### ðŸ‘¤ Administrator")

    st.write(f"**{user.get('name', 'Admin')}**")

    st.caption(user.get("email", ""))

    st.divider()

    st.markdown("### ðŸ› ï¸ Dashboard")

    st.caption("ðŸ“Š System Overview")
    st.caption("ðŸ›’ Purchase Management")
    st.caption("ðŸ”„ Return Management")
    st.caption("ðŸ¤– AI Product Inspection")

    st.divider()

    if st.button(
        "ðŸ”„ Refresh Dashboard",
        use_container_width=True
    ):
        st.rerun()

    if st.button(
        "ðŸšª Logout",
        use_container_width=True
    ):
        logout()

    st.divider()

    st.caption("Smart Return System v1.0")


# ==========================================
# PAGE HEADER
# ==========================================

st.markdown(
    """
    <div class="admin-header">
        <h1>Admin Dashboard</h1>
        <p>
            Manage purchases, customer returns,
            exchanges and AI product verification.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.write(
    f"Welcome back, **{user.get('name', 'Admin')}** ðŸ‘‹"
)


# ==========================================
# FETCH DASHBOARD DATA
# ==========================================

try:

    with st.spinner("Loading dashboard data..."):

        response = api_request(
            "GET",
            "/admin/dashboard",
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        purchase_response = api_request(
            "GET",
            "/purchases",
            timeout=15
        )

        purchase_response.raise_for_status()

        purchases = purchase_response.json()

        if not isinstance(purchases, list):
            purchases = []

        return_response = api_request(
            "GET",
            "/returns",
            timeout=15
        )

        return_response.raise_for_status()

        returns = return_response.json()

        if not isinstance(returns, list):
            returns = []

    # ======================================
    # PREPARE DATA
    # ======================================

    purchase_map = {
        p.get("order_id"): p
        for p in purchases
        if p.get("order_id")
    }

    total_returns = sum(
        1 for r in returns
        if str(r.get("request_type", "")).lower() == "return"
    )

    total_exchanges = sum(
        1 for r in returns
        if str(r.get("request_type", "")).lower() == "exchange"
    )

    pending_requests = sum(
        1 for r in returns
        if str(r.get("status", "")).lower() == "pending"
    )

    # ======================================
    # OVERVIEW
    # ======================================

    st.markdown(
        '<div class="section-heading">ðŸ“Š System Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Live summary of your return management system.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "ðŸ›’ Total Purchases",
        data.get("total_purchases", len(purchases))
    )

    col2.metric(
        "â†©ï¸ Total Returns",
        data.get("total_returns", total_returns)
    )

    col3.metric(
        "ðŸ”„ Total Exchanges",
        data.get("total_exchanges", total_exchanges)
    )

    col4.metric(
        "â³ Pending Requests",
        data.get("pending_requests", pending_requests)
    )

    st.divider()

    # ======================================
    # TABS
    # ======================================

    purchase_tab, request_tab, manage_tab = st.tabs([
        "ðŸ›’ Purchase History",
        "ðŸ”„ Return / Exchange History",
        "âš™ï¸ Request Management"
    ])

    # ======================================
    # PURCHASE HISTORY
    # ======================================

    with purchase_tab:

        st.subheader("Purchase Management")

        if purchases:

            purchase_df = pd.DataFrame(purchases)

            st.dataframe(
                purchase_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total registered purchases: {len(purchases)}"
            )

        else:

            st.info("No purchases found.")

    # ======================================
    # RETURN HISTORY
    # ======================================

    with request_tab:

        st.subheader("Return / Exchange Management")

        if returns:

            return_df = pd.DataFrame(returns)

            st.dataframe(
                return_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total customer requests: {len(returns)}"
            )

        else:

            st.info("No return or exchange requests found.")

    # ======================================
    # REQUEST MANAGEMENT
    # ======================================

    with manage_tab:

        st.subheader("Customer Request Management")

        if not returns:

            st.info("No customer requests available.")

        else:

            request_ids = [
                r["id"]
                for r in returns
                if r.get("id") is not None
            ]

            if not request_ids:

                st.warning("Request IDs are missing.")

            else:

                selected_id = st.selectbox(
                    "Select Request ID",
                    request_ids,
                    format_func=lambda x: f"Request #{x}"
                )

                selected_request = next(
                    r for r in returns
                    if r.get("id") == selected_id
                )

                # REQUEST DETAILS

                st.markdown("### ðŸ“‹ Request Details")

                c1, c2, c3 = st.columns(3)

                c1.write("**Request ID**")
                c1.write(f"#{selected_id}")

                c1.write("**Order ID**")
                c1.write(selected_request.get("order_id", "-"))

                c2.write("**Product**")
                c2.write(selected_request.get("product_name", "-"))

                c2.write("**Request Type**")
                c2.write(selected_request.get("request_type", "-"))

                c3.write("**Current Status**")

                current_status = str(
                    selected_request.get("status", "Pending")
                ).strip().lower()

                if current_status == "approved":
                    c3.success("Approved")
                elif current_status == "rejected":
                    c3.error("Rejected")
                else:
                    c3.warning("Pending")

                c3.write("**Refund Amount**")
                c3.write(
                    f"â‚¹{safe_number(selected_request.get('refund_amount')):.2f}"
                )

                st.divider()

                # DESCRIPTION

                st.markdown("### ðŸ“ Customer Description")

                with st.container(border=True):

                    st.write(
                        selected_request.get("description")
                        or "No description provided."
                    )

                    st.write(
                        "**Reason:**",
                        selected_request.get("reason", "-")
                    )

                    st.write(
                        "**Deduction:**",
                        f"{safe_number(selected_request.get('deduction_percent'))}%"
                    )

                st.divider()

                # IMAGE PATHS

                st.markdown("### ðŸ“¸ Product Image Verification")

                order_id = selected_request.get("order_id")

                purchase_details = purchase_map.get(
                    order_id,
                    {}
                )

                original_image_path = purchase_details.get(
                    "product_image"
                )

                return_image_path = selected_request.get(
                    "image_path"
                )

                full_original_path = get_full_image_path(
                    original_image_path
                )

                full_return_path = get_full_image_path(
                    return_image_path
                )

                image_col1, image_col2 = st.columns(2)

                with image_col1:

                    st.markdown("#### ðŸ›’ Original Product")

                    if image_exists(full_original_path):

                        st.image(
                            full_original_path,
                            caption="Uploaded during purchase",
                            use_container_width=True
                        )

                    else:

                        st.info("Original image not available.")

                with image_col2:

                    st.markdown("#### ðŸ”„ Returned Product")

                    if image_exists(full_return_path):

                        st.image(
                            full_return_path,
                            caption="Uploaded during return",
                            use_container_width=True
                        )

                    else:

                        st.info("Returned image not available.")

                st.divider()

                # AI OBJECT DETECTION

                st.markdown("### ðŸ¤– AI Product Object Detection")

                st.caption(
                    "Run YOLO detection on the returned product image."
                )

                if image_exists(full_return_path):

                    if st.button(
                        "ðŸš€ Run AI Detection",
                        use_container_width=True,
                        type="primary"
                    ):

                        with st.spinner("AI model analyzing product..."):

                            ai_result = run_ai_detection(selected_id)

                            if "error" in ai_result:

                                st.error(ai_result["error"])

                            else:

                                st.session_state.ai_results[
                                    selected_id
                                ] = ai_result

                                st.success("AI detection completed.")

                    ai_result = st.session_state.ai_results.get(
                        selected_id
                    )

                    if ai_result:

                        detections = ai_result.get(
                            "detections",
                            []
                        )

                        st.write(
                            ai_result.get(
                                "message",
                                "Detection completed."
                            )
                        )

                        if detections:

                            st.metric(
                                "Total Objects Detected",
                                len(detections)
                            )

                            detection_df = pd.DataFrame([
                                {
                                    "Detected Object": item.get(
                                        "object", "Unknown"
                                    ),
                                    "Confidence (%)": item.get(
                                        "confidence", 0
                                    )
                                }
                                for item in detections
                            ])

                            st.dataframe(
                                detection_df,
                                use_container_width=True,
                                hide_index=True
                            )

                        else:

                            st.info("No objects detected.")

                        st.caption(
                            "YOLO detects general objects. It does not "
                            "independently confirm physical damage."
                        )

                else:

                    st.warning(
                        "Returned image required for AI detection."
                    )

                st.divider()

                # IMAGE QUALITY

                st.markdown("### ðŸ” Image Quality Analysis")

                if image_exists(full_return_path):

                    image = cv2.imread(full_return_path)

                    if image is not None:

                        height, width = image.shape[:2]

                        gray = cv2.cvtColor(
                            image,
                            cv2.COLOR_BGR2GRAY
                        )

                        blur_score = cv2.Laplacian(
                            gray,
                            cv2.CV_64F
                        ).var()

                        c1, c2, c3 = st.columns(3)

                        c1.metric("Image Width", f"{width} px")
                        c2.metric("Image Height", f"{height} px")
                        c3.metric("Blur Score", f"{blur_score:.2f}")

                        if blur_score < 100:
                            st.warning("Image may be blurry.")
                        else:
                            st.success("Image appears sufficiently clear.")

                        st.caption(
                            "Blur score is only an image sharpness indicator."
                        )

                    else:

                        st.error("Unable to read returned image.")

                else:

                    st.info("Returned image unavailable.")

                st.divider()

                # IMAGE SIMILARITY

                st.markdown("### ðŸ§  Product Image Similarity")

                if (
                    image_exists(full_original_path)
                    and image_exists(full_return_path)
                ):

                    similarity = compare_product_images(
                        full_original_path,
                        full_return_path
                    )

                    if similarity is not None:

                        st.metric(
                            "Image Similarity Score",
                            f"{similarity:.2f}%"
                        )

                        st.progress(
                            int(similarity)
                        )

                        if similarity >= 80:
                            st.success("High visual similarity detected.")
                        elif similarity >= 50:
                            st.warning("Moderate visual similarity detected.")
                        else:
                            st.error("Low visual similarity detected.")

                        st.caption(
                            "SSIM is affected by lighting, camera angle "
                            "and background. Manual verification is required."
                        )

                    else:

                        st.error("Unable to compare images.")

                else:

                    st.info(
                        "Both original and returned images are required."
                    )

                st.divider()

                # DAMAGE INDICATORS

                st.markdown("### ðŸ” Preliminary Damage Indicators")

                if image_exists(full_return_path):

                    damage_result, damage_message = (
                        detect_possible_damage(full_return_path)
                    )

                    if damage_result:

                        c1, c2 = st.columns(2)

                        c1.metric(
                            "Edge Density",
                            f"{damage_result['edge_density']}%"
                        )

                        c2.metric(
                            "Surface Variation",
                            damage_result["surface_variation"]
                        )

                        st.info(damage_message)

                    else:

                        st.warning(damage_message)

                else:

                    st.info("Returned image required.")

                st.divider()

                # DIFFERENCE MAP

                st.markdown("### ðŸ§© Visual Difference Detection")

                if (
                    image_exists(full_original_path)
                    and image_exists(full_return_path)
                ):

                    difference_result = generate_difference_map(
                        full_original_path,
                        full_return_path
                    )

                    if difference_result:

                        heatmap, threshold = difference_result

                        c1, c2 = st.columns(2)

                        with c1:

                            st.markdown("**Difference Heatmap**")

                            st.image(
                                cv2.cvtColor(
                                    heatmap,
                                    cv2.COLOR_BGR2RGB
                                ),
                                use_container_width=True
                            )

                        with c2:

                            st.markdown("**Difference Regions**")

                            st.image(
                                threshold,
                                use_container_width=True
                            )

                        changed_pixels = cv2.countNonZero(threshold)

                        difference_percentage = (
                            changed_pixels / threshold.size
                        ) * 100

                        st.metric(
                            "Pixel Difference",
                            f"{difference_percentage:.2f}%"
                        )

                        st.caption(
                            "Pixel differences do not independently confirm damage."
                        )

                    else:

                        st.error("Unable to generate difference map.")

                else:

                    st.info(
                        "Both images are required for difference detection."
                    )

                st.divider()

                # ADMIN DECISION

                st.markdown("### âœ… Administrative Decision")

                if current_status == "pending":

                    st.warning(
                        "This request is waiting for an admin decision."
                    )

                    c1, c2 = st.columns(2)

                    with c1:

                        if st.button(
                            "âœ… Approve Request",
                            use_container_width=True
                        ):

                            update_response = api_request(
                                "PUT",
                                f"/returns/{selected_id}/status",
                                json={"status": "Approved"},
                                timeout=15
                            )

                            if update_response.ok:

                                st.success("Request approved successfully!")
                                st.rerun()

                            else:

                                st.error(
                                    f"Approval failed: {api_error(update_response)}"
                                )

                    with c2:

                        if st.button(
                            "âŒ Reject Request",
                            use_container_width=True
                        ):

                            update_response = api_request(
                                "PUT",
                                f"/returns/{selected_id}/status",
                                json={"status": "Rejected"},
                                timeout=15
                            )

                            if update_response.ok:

                                st.success("Request rejected successfully!")
                                st.rerun()

                            else:

                                st.error(
                                    f"Rejection failed: {api_error(update_response)}"
                                )

                elif current_status == "approved":

                    st.success("This request has already been approved.")

                elif current_status == "rejected":

                    st.error("This request has already been rejected.")

                else:

                    st.info(
                        f"Current Status: {current_status}"
                    )


# ==========================================
# ERROR HANDLING
# ==========================================

except requests.exceptions.HTTPError as e:

    response = e.response

    if response is not None:

        if response.status_code == 401:

            st.error(
                "Authentication failed. Please logout and login again."
            )

        elif response.status_code == 403:

            st.error(
                "Access denied. Admin permission is required."
            )

        else:

            st.error(
                f"Backend API error ({response.status_code}): "
                f"{api_error(response)}"
            )

    else:

        st.error(f"HTTP error: {e}")


except requests.exceptions.ConnectionError:

    st.error(
        "Cannot connect to backend. "
        "Please start FastAPI on https://smart-return-backend.onrender.com"
    )


except requests.exceptions.Timeout:

    st.error("Backend request timed out. Please try again.")


except requests.exceptions.RequestException as e:

    st.error(f"API request failed: {e}")


except Exception as e:

    st.error(
        f"Unexpected dashboard error: {type(e).__name__}: {e}"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Â© Smart Return & Exchange System | Admin Dashboard"
)

