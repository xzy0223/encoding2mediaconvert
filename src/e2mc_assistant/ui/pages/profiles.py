"""
Profiles Page - Browse and View Encoding Profiles

Allows users to browse local directories for XML input profiles
and converted JSON configurations, with syntax-highlighted viewing.
"""

import json
import os

import streamlit as st


def render_profiles_page():
    """Render the profiles browsing page."""
    st.title("Profile Browser")
    st.markdown("Browse and view Encoding.com XML profiles and converted MediaConvert JSON configs.")

    st.markdown("---")

    # Directory input
    st.subheader("Select Directory")

    col1, col2 = st.columns(2)

    with col1:
        input_dir = st.text_input(
            "XML Profiles Directory",
            value="",
            help="Path to directory containing Encoding.com XML profiles",
        )

    with col2:
        output_dir = st.text_input(
            "JSON Configs Directory",
            value="",
            help="Path to directory containing converted MediaConvert JSON files",
        )

    st.markdown("---")

    # File browser tabs
    tab1, tab2 = st.tabs(["XML Profiles", "JSON Configs"])

    with tab1:
        _render_file_list(input_dir, "xml", "XML")

    with tab2:
        _render_file_list(output_dir, "json", "JSON")


def _render_file_list(directory, extension, label):
    """Render a list of files from a directory with content preview."""
    if not directory:
        st.info(f"Enter a directory path above to browse {label} files.")
        return

    if not os.path.isdir(directory):
        st.warning(f"Directory not found: {directory}")
        return

    # List files with the given extension
    files = sorted(
        f for f in os.listdir(directory)
        if f.lower().endswith(f".{extension}")
    )

    if not files:
        st.info(f"No .{extension} files found in {directory}")
        return

    st.markdown(f"**Found {len(files)} {label} file(s)**")

    # File selector
    selected_file = st.selectbox(
        f"Select a {label} file to view",
        files,
        key=f"select_{extension}",
    )

    if selected_file:
        file_path = os.path.join(directory, selected_file)

        # Display file metadata
        file_size = os.path.getsize(file_path)
        st.caption(f"File: {selected_file} | Size: {file_size:,} bytes")

        # Display file content
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            if extension == "json":
                # Pretty-print JSON
                try:
                    parsed = json.loads(content)
                    content = json.dumps(parsed, indent=2)
                except json.JSONDecodeError:
                    pass
                st.code(content, language="json")
            else:
                st.code(content, language="xml")

        except Exception as e:
            st.error(f"Failed to read file: {e}")
