"""
E2MC Assistant - Streamlit Web UI

Main application entry point providing a multi-page interface for:
- Home: Project overview and quick-start instructions
- Convert: XML-to-JSON configuration conversion
- Profiles: Browse and view encoding profiles
- Submit Job: Submit MediaConvert jobs
- Job Status: Monitor job progress and status
"""

import streamlit as st


def render_home():
    """Render the Home page with project overview."""
    st.title("E2MC Assistant")
    st.subheader("Encoding.com to AWS MediaConvert Migration Toolkit")

    st.markdown("""
    Welcome to the **E2MC Assistant** web interface. This tool helps you migrate
    video transcoding workflows from Encoding.com to AWS MediaConvert.
    """)

    st.markdown("---")

    st.markdown("### Supported Features")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **Configuration Conversion**
        - Convert Encoding.com XML to MediaConvert JSON
        - Rule-based mapping with template support
        - Support for 10+ video formats
        """)

        st.markdown("""
        **Profile Management**
        - Browse XML input profiles
        - View converted JSON configurations
        - Syntax-highlighted file viewer
        """)

    with col2:
        st.markdown("""
        **Job Submission**
        - Submit MediaConvert transcoding jobs
        - Configure S3 input/output paths
        - Set IAM roles and regions
        """)

        st.markdown("""
        **Job Monitoring**
        - Check job status by ID
        - View job progress and details
        - List recent jobs
        """)

    st.markdown("---")

    st.markdown("### Quick Start")
    st.markdown("""
    1. **Convert**: Go to the Convert page to upload an Encoding.com XML file and
       convert it to a MediaConvert JSON configuration.
    2. **Browse**: Use the Profiles page to view your XML sources and converted JSON files.
    3. **Submit**: On the Submit Job page, select a converted config and submit it
       as a MediaConvert job.
    4. **Monitor**: Check the Job Status page to track your submitted jobs.
    """)

    st.markdown("### Supported Formats")
    st.markdown("""
    MP4, HLS, DASH, CMAF, WebM, MXF, MOV, AVI, FLV, MPEG-TS, and more.
    """)


def main():
    """Main entry point for the Streamlit application."""
    st.set_page_config(
        page_title="E2MC Assistant",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Sidebar navigation
    st.sidebar.title("E2MC Assistant")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Convert", "Profiles", "Submit Job", "Job Status"],
        index=0,
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "*Encoding.com to AWS MediaConvert*\n\n"
        "*Migration Toolkit*"
    )

    # Page routing
    if page == "Home":
        render_home()
    elif page == "Convert":
        from e2mc_assistant.ui.pages.convert import render_convert_page
        render_convert_page()
    elif page == "Profiles":
        from e2mc_assistant.ui.pages.profiles import render_profiles_page
        render_profiles_page()
    elif page == "Submit Job":
        from e2mc_assistant.ui.pages.submit import render_submit_page
        render_submit_page()
    elif page == "Job Status":
        from e2mc_assistant.ui.pages.job_status import render_job_status_page
        render_job_status_page()


if __name__ == "__main__":
    main()
