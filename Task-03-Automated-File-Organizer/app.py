


import streamlit as st
import pandas as pd
import os
from pathlib import Path
from organizer import get_preview, organize_files, LOG_FILE

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FileFlow | Smart Organizer",
    page_icon="📂",
    layout="wide"
)

# ==========================================
# WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background: #0B1120;
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] {
        background: #111C30;
    }

    .main-title {
        font-size: 36px;
        font-weight: 800;
        color: #FFFFFF;
    }

    .subtitle {
        color: #94A3B8;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background: #17263D;
        border: 1px solid #263B59;
        border-radius: 12px;
        padding: 18px;
    }

    div[data-testid="stMetricLabel"] {
        color: #A9BBD1;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .category-card {
        background: #17263D;
        border: 1px solid #263B59;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }

    .category-name {
        color: #CBD5E1;
        font-size: 14px;
    }

    .category-count {
        color: #60A5FA;
        font-size: 25px;
        font-weight: bold;
    }

    hr {
        border-color: #263B59;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "preview" not in st.session_state:
    st.session_state.preview = None

if "results" not in st.session_state:
    st.session_state.results = None


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 📂 FileFlow")

    st.caption("Smart File Organization System")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Organize Files",
            "Activity History",
            "About Project"
        ]
    )

    st.divider()

    st.markdown("### ⚙️ System")
    st.success("Organizer engine ready")

    st.caption("Built with Python and Streamlit")


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📂 Automated File Organizer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Organize your files automatically. '
    'Keep your folders clean and structured.</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.markdown("### Welcome to FileFlow")

    st.write(
        "A smart file management tool that sorts files "
        "into appropriate folders based on their extensions."
    )

    col1, col2, col3 = st.columns(3)

    if st.session_state.results:

        result = st.session_state.results

        col1.metric("Files Processed", result["total"])
        col2.metric("Files Relocated", result["moved"])
        col3.metric("Failed Operations", result["failed"])

    else:

        col1.metric("Files Processed", 0)
        col2.metric("Files Relocated", 0)
        col3.metric("Failed Operations", 0)

    st.divider()

    st.markdown("### 📁 Supported File Categories")

    categories = {
        "📄 Documents": "PDF, DOCX, TXT, XLSX, PPTX",
        "🖼️ Images": "JPG, PNG, GIF, SVG, WEBP",
        "🎬 Videos": "MP4, MKV, AVI, MOV",
        "🎵 Audio": "MP3, WAV, AAC, FLAC",
        "📦 Archives": "ZIP, RAR, 7Z, TAR",
        "💻 Code": "PY, JAVA, C, CPP, HTML, CSS",
        "📂 Others": "Other file extensions"
    }

    category_cols = st.columns(3)

    for index, (name, description) in enumerate(categories.items()):

        with category_cols[index % 3]:

            st.markdown(
                f"""
                <div class="category-card">
                    <div style="font-size:22px;font-weight:bold;">
                        {name}
                    </div>
                    <div class="category-name">
                        {description}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")


# ==========================================
# ORGANIZE FILES
# ==========================================

elif page == "Organize Files":

    st.markdown("### 🗂️ Select a Folder")

    st.info(
        "Enter the full folder path from your computer. "
        "First preview the files, then confirm before moving them."
    )

    folder_path = st.text_input(
        "Folder location",
        placeholder=r"C:\Users\YourName\Downloads"
    )

    col1, col2 = st.columns(2)

    with col1:

        preview_button = st.button(
            "🔍 Preview Files",
            use_container_width=True
        )

    with col2:

        clear_button = st.button(
            "Clear Preview",
            use_container_width=True
        )

    if clear_button:

        st.session_state.preview = None
        st.session_state.results = None
        st.rerun()

    if preview_button:

        if not folder_path.strip():

            st.error("Please enter a folder path.")

        else:

            try:

                preview = get_preview(folder_path)

                st.session_state.preview = preview
                st.session_state.source_path = folder_path
                st.session_state.results = None

                st.success(
                    f"Preview completed! {len(preview)} files found."
                )

            except Exception as error:

                st.error(f"Unable to scan folder: {error}")

    # DISPLAY PREVIEW

    if st.session_state.preview is not None:

        preview = st.session_state.preview

        st.divider()

        st.markdown("### 📋 File Organization Preview")

        if not preview:

            st.info("No files found in the selected folder.")

        else:

            df = pd.DataFrame(preview)

            c1, c2, c3 = st.columns(3)

            c1.metric("Total Files", len(df))

            c2.metric(
                "Total Categories",
                df["Category"].nunique()
            )

            c3.metric(
                "Total Size",
                f"{df['Size (KB)'].sum():,.2f} KB"
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("### 📊 Category Distribution")

            category_counts = (
                df["Category"]
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Files")
            )

            st.bar_chart(
                category_counts.set_index("Category")
            )

            st.warning(
                "Check the preview carefully. Moving files "
                "changes their location on your computer."
            )

            confirm = st.checkbox(
                "I have reviewed the preview and confirm that "
                "these files can be moved."
            )

            if st.button(
                "🚀 Organize Files Now",
                disabled=not confirm,
                use_container_width=True
            ):

                with st.spinner("Organizing your files..."):

                    try:

                        result = organize_files(
                            st.session_state.source_path
                        )

                        st.session_state.results = result
                        st.session_state.preview = None

                        st.rerun()

                    except Exception as error:

                        st.error(f"Organization failed: {error}")

    # DISPLAY EXECUTION RESULTS

    if st.session_state.results:

        result = st.session_state.results

        st.divider()

        st.markdown("### ✅ Organization Completed")

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Files", result["total"])
        c2.metric("Successfully Moved", result["moved"])
        c3.metric("Failed", result["failed"])

        if result["moved"] > 0:
            st.success(
                f"Successfully relocated {result['moved']} files!"
            )

        if result["failed"] > 0:
            st.warning(
                f"{result['failed']} files could not be moved."
            )

        if result["results"]:

            result_df = pd.DataFrame(result["results"])

            st.dataframe(
                result_df[
                    ["File Name", "Category", "Status", "Message"]
                ],
                use_container_width=True,
                hide_index=True
            )


# ==========================================
# ACTIVITY HISTORY
# ==========================================

elif page == "Activity History":

    st.markdown("### 📜 Organization Activity History")

    if LOG_FILE.exists():

        try:

            history = pd.read_csv(LOG_FILE)

            if history.empty:

                st.info("No activity recorded yet.")

            else:

                st.metric("Total Logged Operations", len(history))

                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "⬇️ Download Activity Log",
                    data=history.to_csv(index=False).encode("utf-8"),
                    file_name="organizer_log.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        except Exception as error:

            st.error(f"Unable to read activity log: {error}")

    else:

        st.info(
            "No activity history found. Organize some files first."
        )


# ==========================================
# ABOUT PROJECT
# ==========================================

elif page == "About Project":

    st.markdown("### ℹ️ About FileFlow")

    st.write(
        "FileFlow is an automated file organization utility "
        "developed using Python."
    )

    st.markdown("#### Technologies Used")

    st.write("""
    - Python
    - Streamlit
    - OS module
    - Shutil module
    - Pathlib module
    - CSV file handling
    """)

    st.markdown("#### Key Operations")

    st.write("""
    1. Scan files using os.scandir().
    2. Identify file extensions.
    3. Assign categories.
    4. Create destination folders.
    5. Move files using shutil.move().
    6. Handle errors and filename collisions.
    7. Record activities in a CSV log.
    """)

    st.markdown("#### Project Objective")

    st.write(
        "Reduce manual file sorting, improve directory organization "
        "and simplify file management."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center style="color:#94A3B8;">
        FileFlow | Automated File Organizer & Cleanup Utility<br>
        Built with Python and Streamlit
    </center>
    """,
    unsafe_allow_html=True
)
