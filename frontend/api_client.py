import os
import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8081").rstrip("/")


def api(method: str, path: str, **kwargs):
    token = st.session_state.get("token")
    headers = kwargs.pop("headers", {})
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(
            method,
            f"{API_URL}{path}",
            headers=headers,
            timeout=kwargs.pop("timeout", 15),
            **kwargs,
        )
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text or f"Request failed ({response.status_code})"
            st.error(detail)
            return None
        return response.json()
    except requests.RequestException as exc:
        st.error(f"DemandCast API is unavailable: {exc}")
        return None
