import os
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

BUCKET_NAME = "Vision_Board_4U"
DEFAULT_SUPABASE_URL = "https://elzqveygdnidwhjyxfjc.supabase.co"
DEFAULT_SUPABASE_KEY = "sb_publishable_FJQMAGvluotJ_Pg7UI-I2Q_9apXitbK"


def _get_secret(key: str, default: str):
    val = os.getenv(key)
    if val:
        return val
    try:
        return st.secrets[key]
    except Exception:
        return default


@st.cache_resource
def get_supabase() -> Client:
    url = _get_secret("SUPABASE_URL", DEFAULT_SUPABASE_URL)
    key = _get_secret("SUPABASE_KEY", DEFAULT_SUPABASE_KEY)
    return create_client(url, key)


def init_db():
    # Tables are already created in Supabase
    pass


def _upload_file(folder: str, uploaded_file) -> str:
    supabase = get_supabase()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean_name = uploaded_file.name.replace(" ", "_")
    storage_path = f"{folder}/{timestamp}_{clean_name}"

    file_bytes = uploaded_file.getvalue()
    content_type = uploaded_file.type or "application/octet-stream"

    supabase.storage.from_(BUCKET_NAME).upload(
        path=storage_path,
        file=file_bytes,
        file_options={"content-type": content_type},
    )
    return supabase.storage.from_(BUCKET_NAME).get_public_url(storage_path)


def _delete_file_from_url(public_url: str):
    try:
        marker = f"/object/public/{BUCKET_NAME}/"
        if marker in public_url:
            storage_path = public_url.split(marker, 1)[1]
            get_supabase().storage.from_(BUCKET_NAME).remove([storage_path])
    except Exception:
        pass


# --- Vision Board CRUD ---
def add_vision_item(title, caption, category, uploaded_file):
    image_url = _upload_file("images", uploaded_file)
    get_supabase().table("vision_items").insert({
        "title": title,
        "caption": caption,
        "category": category,
        "image_path": image_url,
        "created_at": datetime.now().strftime("%Y-%m-%d"),
    }).execute()


def get_vision_items():
    res = get_supabase().table("vision_items").select("*").order("id", desc=True).execute()
    return [
        (r["id"], r["title"], r["caption"], r["category"], r["image_path"], r["created_at"])
        for r in res.data
    ]


def delete_vision_item(item_id, image_path):
    _delete_file_from_url(image_path)
    get_supabase().table("vision_items").delete().eq("id", item_id).execute()


# --- Goals CRUD ---
def add_goal(title, category, target_date):
    get_supabase().table("goals").insert({
        "title": title,
        "category": category,
        "target_date": str(target_date),
        "progress": 0,
        "completed": False,
    }).execute()


def get_goals():
    res = (
        get_supabase()
        .table("goals")
        .select("*")
        .order("completed", desc=False)
        .order("id", desc=True)
        .execute()
    )
    return [
        (r["id"], r["title"], r["category"], r["target_date"], r["progress"], int(bool(r["completed"])))
        for r in res.data
    ]


def update_goal(goal_id, progress, completed):
    get_supabase().table("goals").update({
        "progress": progress,
        "completed": bool(completed),
    }).eq("id", goal_id).execute()


def delete_goal(goal_id):
    get_supabase().table("goals").delete().eq("id", goal_id).execute()


# --- Study Plans CRUD ---
def add_study_plan(title, notes, uploaded_file):
    file_url = _upload_file("plans", uploaded_file)
    get_supabase().table("study_plans").insert({
        "title": title,
        "notes": notes,
        "file_path": file_url,
        "file_name": uploaded_file.name,
        "uploaded_at": datetime.now().strftime("%Y-%m-%d"),
    }).execute()


def get_study_plans():
    res = get_supabase().table("study_plans").select("*").order("id", desc=True).execute()
    return [
        (r["id"], r["title"], r["notes"], r["file_path"], r["file_name"], r["uploaded_at"])
        for r in res.data
    ]


def delete_study_plan(plan_id, file_path):
    _delete_file_from_url(file_path)
    get_supabase().table("study_plans").delete().eq("id", plan_id).execute()