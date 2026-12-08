# QA summary

- HW-001 — `b8dd622252e5175c07f8360f82d7a15e7a7a67d6`. ZIP integrity passed (`unzip -t`). `python -m pytest -q`: 4 passed. `python -m pip check`: no broken requirements. Headless Streamlit on 127.0.0.1:8765 returned HTTP health `ok`. AppTest checked the simulated official-source error and six-row demo. Sandbox network approval was needed for package downloads and the localhost socket.
