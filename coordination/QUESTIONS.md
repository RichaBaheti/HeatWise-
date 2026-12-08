# Open decisions

- HW-005: The user deferred GitHub. Resume when the existing or newly approved repository URL, an authenticated account with repository access, and explicit push authorization are provided. Existing Git commits contain a work email in author and committer metadata. Publishing the existing history would expose that address, and using a private email for future commits would leave older metadata intact. Confirm whether publishing the existing metadata is acceptable before any push. The existing commits and tag are preserved.
- HW-006: Public Streamlit deployment needs separate user authorization and access to the approved repository. Hosted acceptance checks remain pending.
