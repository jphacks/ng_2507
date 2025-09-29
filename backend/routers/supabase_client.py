import os
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables first
load_dotenv()

# Then retrieve them
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Optional: sanity check
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase URL or Key is missing")

# Create the client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)