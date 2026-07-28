"""
Submit Job Page - MediaConvert Job Submission

Allows users to submit transcoding jobs to AWS MediaConvert by specifying
a converted JSON config, S3 paths, IAM role, and region.
"""

import json
import os

import streamlit as st


def render_submit_page():
    """Render the job submission page."""
    st.title("Submit MediaConvert Job")
    st.markdown("Submit a transcoding job to AWS MediaConvert using a converted configuration.")

    st.markdown("---")

    # Configuration file
    st.subheader("1. Job Configuration")

    config_path = st.text_input(
        "MediaConvert Config Path",
        value="",
        help="Path to the converted MediaConvert JSON configuration file",
    )

    if config_path and os.path.exists(config_path):
        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)
            with st.expander("Preview Configuration"):
                st.json(config_data)
        except Exception as e:
            st.warning(f"Could not preview config: {e}")

    st.markdown("---")

    # S3 paths
    st.subheader("2. S3 Paths")

    col1, col2 = st.columns(2)

    with col1:
        input_url = st.text_input(
            "S3 Input URL",
            value="",
            placeholder="s3://my-bucket/input/video.mp4",
            help="S3 URL for the source video file",
        )

    with col2:
        output_destination = st.text_input(
            "S3 Output Destination",
            value="",
            placeholder="s3://my-bucket/output/",
            help="S3 destination path for transcoded output",
        )

    st.markdown("---")

    # AWS settings
    st.subheader("3. AWS Settings")

    col3, col4 = st.columns(2)

    with col3:
        role_arn = st.text_input(
            "IAM Role ARN",
            value="",
            placeholder="arn:aws:iam::123456789012:role/MediaConvertRole",
            help="IAM role ARN that MediaConvert will assume",
        )

    with col4:
        region = st.selectbox(
            "AWS Region",
            [
                "us-east-1",
                "us-east-2",
                "us-west-1",
                "us-west-2",
                "eu-west-1",
                "eu-west-2",
                "eu-central-1",
                "ap-northeast-1",
                "ap-southeast-1",
                "ap-southeast-2",
            ],
            index=0,
            help="AWS region for MediaConvert",
        )

    st.markdown("---")

    # Optional filters
    st.subheader("4. Optional Settings")

    col5, col6 = st.columns(2)

    with col5:
        include_ids = st.text_input(
            "Include IDs (comma-separated)",
            value="",
            help="Only include specific profile IDs",
            key="submit_include",
        )

    with col6:
        exclude_ids = st.text_input(
            "Exclude IDs (comma-separated)",
            value="",
            help="Exclude specific profile IDs",
            key="submit_exclude",
        )

    track_job = st.checkbox(
        "Track job after submission",
        value=False,
        help="Poll job status until completion (may take a while)",
    )

    st.markdown("---")

    # Submit button
    st.subheader("5. Submit")

    if st.button("Submit Job", type="primary"):
        # Validate inputs
        if not config_path:
            st.error("Please provide a configuration file path.")
            return
        if not os.path.exists(config_path):
            st.error(f"Configuration file not found: {config_path}")
            return
        if not input_url:
            st.error("Please provide an S3 input URL.")
            return
        if not output_destination:
            st.error("Please provide an S3 output destination.")
            return
        if not role_arn:
            st.error("Please provide an IAM Role ARN.")
            return

        try:
            from e2mc_assistant.requester import MediaConvertJobSubmitter

            with st.spinner("Submitting job to MediaConvert..."):
                submitter = MediaConvertJobSubmitter(
                    region=region,
                    role_arn=role_arn,
                )

                # Load and configure the job profile
                job_profile = submitter.load_job_profile(config_path)
                job_profile = submitter.update_input_url(job_profile, input_url)
                job_profile = submitter.update_output_destination(
                    job_profile, output_destination
                )

                # Submit the job
                response = submitter.submit_job(job_profile)

            job_id = response["Job"]["Id"]
            st.success(f"Job submitted successfully! Job ID: {job_id}")

            with st.expander("Job Response Details"):
                st.json(response)

            if track_job:
                with st.spinner(f"Tracking job {job_id}..."):
                    final_status = submitter.track_job(job_id, poll_interval=5, timeout=300)
                st.info(f"Job final status: {final_status.get('Status', 'Unknown')}")
                with st.expander("Final Job Details"):
                    st.json(final_status)

        except ImportError as e:
            st.error(f"Failed to import submitter module: {e}")
        except Exception as e:
            error_msg = str(e)
            if "credentials" in error_msg.lower() or "NoCredentialsError" in error_msg:
                st.error(
                    "AWS credentials not found. Please configure your AWS credentials "
                    "(e.g., via environment variables, AWS CLI, or IAM role) before "
                    "submitting jobs."
                )
            elif "endpoint" in error_msg.lower():
                st.error(
                    f"Could not connect to MediaConvert in region '{region}'. "
                    "Please verify the region and your network connectivity."
                )
            else:
                st.error(f"Job submission failed: {e}")
            st.exception(e)
