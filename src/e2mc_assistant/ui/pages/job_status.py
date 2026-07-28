"""
Job Status Page - MediaConvert Job Monitoring

Allows users to query job status by ID or list recent jobs,
displaying progress and detailed job information.
"""

import json

import streamlit as st


def render_job_status_page():
    """Render the job status monitoring page."""
    st.title("Job Status")
    st.markdown("Monitor AWS MediaConvert job status and progress.")

    st.markdown("---")

    # Job status query
    st.subheader("Query Job Status")

    col1, col2 = st.columns([3, 1])

    with col1:
        job_id = st.text_input(
            "Job ID",
            value="",
            placeholder="Enter a MediaConvert job ID",
            help="The unique identifier of the MediaConvert job",
        )

    with col2:
        region = st.selectbox(
            "Region",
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
            help="AWS region where the job was submitted",
            key="status_region",
        )

    col3, col4 = st.columns(2)

    with col3:
        if st.button("Get Job Status", type="primary", disabled=not job_id):
            _query_job_status(job_id, region)

    with col4:
        if st.button("List Recent Jobs"):
            _list_recent_jobs(region)

    st.markdown("---")

    # Job status filter for listing
    st.subheader("List Jobs by Status")

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "SUBMITTED", "PROGRESSING", "COMPLETE", "CANCELED", "ERROR"],
        index=0,
        help="Filter jobs by their current status",
    )

    max_results = st.slider(
        "Max Results",
        min_value=1,
        max_value=50,
        value=10,
        help="Maximum number of jobs to retrieve",
    )

    if st.button("List Jobs"):
        _list_recent_jobs(
            region,
            status=status_filter if status_filter != "All" else None,
            max_results=max_results,
        )


def _query_job_status(job_id, region):
    """Query and display the status of a specific job."""
    try:
        from e2mc_assistant.requester import MediaConvertJobSubmitter

        with st.spinner(f"Querying job {job_id}..."):
            submitter = MediaConvertJobSubmitter(region=region)
            job = submitter.get_job_status(job_id)

        # Display status
        status = job.get("Status", "Unknown")
        progress = job.get("JobPercentComplete", 0)

        # Status indicator
        status_colors = {
            "SUBMITTED": "blue",
            "PROGRESSING": "orange",
            "COMPLETE": "green",
            "CANCELED": "gray",
            "ERROR": "red",
        }
        color = status_colors.get(status, "gray")
        st.markdown(f"**Status:** :{color}[{status}]")

        if status == "PROGRESSING":
            st.progress(progress / 100, text=f"Progress: {progress}%")

        # Job details
        with st.expander("Job Details", expanded=True):
            st.json(job)

    except ImportError as e:
        st.error(f"Failed to import submitter module: {e}")
    except Exception as e:
        error_msg = str(e)
        if "credentials" in error_msg.lower() or "NoCredentialsError" in error_msg:
            st.error(
                "AWS credentials not found. Please configure your AWS credentials "
                "before querying job status."
            )
        elif "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
            st.error(f"Job not found: {job_id}. Please verify the job ID and region.")
        else:
            st.error(f"Failed to get job status: {e}")
        st.exception(e)


def _list_recent_jobs(region, status=None, max_results=10):
    """List recent MediaConvert jobs."""
    try:
        from e2mc_assistant.requester import MediaConvertJobSubmitter

        with st.spinner("Listing jobs..."):
            submitter = MediaConvertJobSubmitter(region=region)
            jobs = submitter.list_jobs(status=status, max_results=max_results)

        if not jobs:
            st.info("No jobs found matching the criteria.")
            return

        st.success(f"Found {len(jobs)} job(s)")

        # Display jobs in a table-like format
        for job in jobs:
            job_id = job.get("Id", "N/A")
            job_status = job.get("Status", "Unknown")
            created = job.get("CreatedAt", "N/A")

            with st.expander(f"Job: {job_id} - {job_status}"):
                st.markdown(f"**ID:** `{job_id}`")
                st.markdown(f"**Status:** {job_status}")
                st.markdown(f"**Created:** {created}")
                st.json(job)

    except ImportError as e:
        st.error(f"Failed to import submitter module: {e}")
    except Exception as e:
        error_msg = str(e)
        if "credentials" in error_msg.lower() or "NoCredentialsError" in error_msg:
            st.error(
                "AWS credentials not found. Please configure your AWS credentials "
                "before listing jobs."
            )
        else:
            st.error(f"Failed to list jobs: {e}")
        st.exception(e)
