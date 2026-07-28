"""
Convert Page - XML to JSON Configuration Conversion

Allows users to upload Encoding.com XML configuration files and convert
them to AWS MediaConvert JSON format using the ConfigConverter engine.
"""

import json
import os
import tempfile

import streamlit as st


def render_convert_page():
    """Render the configuration conversion page."""
    st.title("Configuration Conversion")
    st.markdown("Convert Encoding.com XML configurations to AWS MediaConvert JSON format.")

    st.markdown("---")

    # File upload section
    st.subheader("1. Upload XML Configuration")
    uploaded_file = st.file_uploader(
        "Upload an Encoding.com XML configuration file",
        type=["xml"],
        help="Select an XML file exported from Encoding.com",
    )

    st.markdown("---")

    # Rules and template selection
    st.subheader("2. Conversion Settings")

    col1, col2 = st.columns(2)

    # Determine default paths
    package_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_rules = os.path.join(package_dir, "converter", "rules", "e2mc_rules.yaml")
    default_mp4_template = os.path.join(package_dir, "converter", "templates", "mp4_template.json")
    default_stream_template = os.path.join(package_dir, "converter", "templates", "stream_template.json")

    with col1:
        rules_file = st.text_input(
            "Rules File Path",
            value=default_rules if os.path.exists(default_rules) else "",
            help="Path to the YAML rules file for conversion mapping",
        )

    with col2:
        template_options = ["mp4_template.json", "stream_template.json", "Custom..."]
        template_choice = st.selectbox(
            "Template",
            template_options,
            help="Select the MediaConvert template to use",
        )

        if template_choice == "mp4_template.json":
            template_file = default_mp4_template
        elif template_choice == "stream_template.json":
            template_file = default_stream_template
        else:
            template_file = st.text_input(
                "Custom Template Path",
                value="",
                help="Path to a custom MediaConvert JSON template",
            )

    st.markdown("---")

    # Optional settings
    st.subheader("3. Optional Filters")
    col3, col4 = st.columns(2)

    with col3:
        include_ids = st.text_input(
            "Include IDs (comma-separated)",
            value="",
            help="Only process profiles with these IDs",
        )

    with col4:
        exclude_ids = st.text_input(
            "Exclude IDs (comma-separated)",
            value="",
            help="Skip profiles with these IDs",
        )

    st.markdown("---")

    # Conversion action
    st.subheader("4. Run Conversion")

    if st.button("Convert", type="primary", disabled=uploaded_file is None):
        if not rules_file or not os.path.exists(rules_file):
            st.error("Please provide a valid rules file path.")
            return

        if template_file and not os.path.exists(template_file):
            st.error(f"Template file not found: {template_file}")
            return

        try:
            from e2mc_assistant.converter import ConfigConverter

            # Write uploaded file to a temp location
            with tempfile.NamedTemporaryFile(
                mode="wb", suffix=".xml", delete=False
            ) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name

            try:
                # Run conversion
                with st.spinner("Converting configuration..."):
                    converter = ConfigConverter(rules_file)
                    result = converter.convert(
                        tmp_path,
                        template_file if template_file else None,
                    )

                st.success("Conversion completed successfully!")

                # Display result
                st.subheader("Conversion Result")
                result_json = json.dumps(result, indent=2)
                st.code(result_json, language="json")

                # Download button
                st.download_button(
                    label="Download JSON",
                    data=result_json,
                    file_name="mediaconvert_config.json",
                    mime="application/json",
                )
            finally:
                # Clean up temp file
                os.unlink(tmp_path)

        except ImportError as e:
            st.error(f"Failed to import converter module: {e}")
        except Exception as e:
            st.error(f"Conversion failed: {e}")
            st.exception(e)

    elif uploaded_file is None:
        st.info("Upload an XML file to begin conversion.")
