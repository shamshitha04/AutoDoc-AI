from __future__ import annotations

import json
import zipfile
from typing import Iterable, Tuple

import streamlit as st

import os
from dotenv import load_dotenv

from generator import generate_docs
from parser import parse_files
from utils.logger import get_logger, log_event
from utils.offline_guard import OfflineGuardError, enable_offline_guard
from vector_store import build_chunks_from_routes, build_vector_index, query_related_context, reset_collection

load_dotenv()

ALLOWED_EXTENSIONS = {".py", ".js", ".ts"}

logger = get_logger(__name__)

if os.getenv("OFFLINE_MODE") == "1":
    enable_offline_guard()

st.set_page_config(page_title="AutoDoc AI", layout="wide")

st.title("AutoDoc AI")
st.caption("Privacy-first, local-only API documentation generator.")

uploaded_files = st.file_uploader(
    "Upload source files",
    type=["py", "js", "ts", "zip"],
    accept_multiple_files=True,
)

st.subheader("Progress")
progress = st.progress(0, text="Waiting for input")
status = st.empty()

st.divider()
local_dir = st.text_input("Or enter the absolute path to your local project directory (Automated Scan):", placeholder="C:\\MyProject\\backend")
st.divider()

col_left, col_right = st.columns(2)
with col_left:
    generate_clicked = st.button("Generate", disabled=not (uploaded_files or local_dir))
with col_right:
    clear_clicked = st.button("Clear Cache")

if clear_clicked:
    reset_collection()
    st.session_state.clear()
    st.toast("Cache cleared.")
    st.rerun()

tab_md, tab_json, tab_int = st.tabs(["Markdown", "Swagger/JSON", "Integration"])


def _collect_files(files: Iterable[st.runtime.uploaded_file_manager.UploadedFile]) -> list[Tuple[str, bytes]]:
    collected: list[Tuple[str, bytes]] = []
    for uploaded in files:
        name = uploaded.name
        if name.endswith(".zip"):
            try:
                with zipfile.ZipFile(uploaded) as zip_file:
                    for member in zip_file.namelist():
                        if member.endswith("/"):
                            continue
                        lower = member.lower()
                        if not any(lower.endswith(ext) for ext in ALLOWED_EXTENSIONS):
                            continue
                        collected.append((member, zip_file.read(member)))
            except zipfile.BadZipFile as exc:
                raise ValueError(f"Invalid ZIP file: {name}") from exc
        else:
            collected.append((name, uploaded.read()))
    return collected


if generate_clicked:
    try:
        if not uploaded_files and not local_dir:
            st.warning("Please upload source files or provide a local directory path.")
            st.stop()
            
        for uf in uploaded_files:
            if uf.size == 0:
                st.warning(f"The file `{uf.name}` is completely empty (0 bytes). Please upload a file that contains code.")
                st.stop()

        status.info("Parsing Code")
        progress.progress(20, text="Parsing Code")
        collected_files = _collect_files(uploaded_files)
        
        if local_dir:
            if os.path.isdir(local_dir):
                for root, _, files in os.walk(local_dir):
                    if ".venv" in root or "__pycache__" in root or "node_modules" in root:
                        continue
                    for file in files:
                        if file.endswith(".py"):
                            file_path = os.path.join(root, file)
                            try:
                                with open(file_path, "rb") as f:
                                    collected_files.append((file_path, f.read()))
                            except Exception as e:
                                logger.warning(f"Could not read {file_path}: {e}")
            else:
                st.warning(f"The directory '{local_dir}' does not exist.")
                st.stop()
                
        log_event(logger, "upload.completed", file_count=len(collected_files))
        routes = parse_files(collected_files)

        if not routes:
            st.warning("No routes found in the uploaded files.")
            st.stop()

        status.info("Building Vector Index")
        progress.progress(60, text="Building Vector Index")
        chunks = build_chunks_from_routes(routes)
        collection = build_vector_index(chunks)

        status.info("Generating Docs")
        progress.progress(85, text="Generating Docs")
        context: list[dict] = []
        for route in routes:
            query = f"{route.get('handler_name')} {route.get('path')}"
            context.extend(query_related_context(collection, query, k=5))

        output = generate_docs(routes, context)
        st.session_state["markdown_output"] = output.get("markdown", "")
        st.session_state["json_output"] = output.get("openapi_json", "{}")
        st.session_state["errors"] = output.get("errors", [])
        st.session_state["integration_output"] = output.get("markdown", "")

        progress.progress(100, text="Done")
        status.success("Generation completed.")
    except OfflineGuardError as exc:
        st.error(str(exc))
        st.stop()
    except Exception as exc:
        st.error(f"Generation failed: {exc}")

with tab_md:
    markdown_output = st.session_state.get("markdown_output", "")
    if markdown_output:
        st.markdown(markdown_output)
    else:
        st.info("Output will appear here.")

with tab_json:
    json_output = st.session_state.get("json_output", "")
    if json_output:
        try:
            st.code(json.dumps(json.loads(json_output), indent=2), language="json")
        except json.JSONDecodeError:
            st.code(json_output, language="json")
    else:
        st.info("Output will appear here.")

with tab_int:
    integration_output = st.session_state.get("integration_output", "")
    if integration_output:
        st.markdown(integration_output)
    else:
        st.info("Output will appear here.")

if uploaded_files:
    st.success(f"{len(uploaded_files)} file(s) selected.")

if st.session_state.get("markdown_output"):
    st.download_button(
        "Export README.md",
        data=st.session_state.get("markdown_output", ""),
        file_name="README.md",
        mime="text/markdown",
    )
if st.session_state.get("json_output"):
    st.download_button(
        "Export swagger.json",
        data=st.session_state.get("json_output", "{}"),
        file_name="swagger.json",
        mime="application/json",
    )
