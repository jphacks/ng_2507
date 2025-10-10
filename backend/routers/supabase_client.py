### Supabase client setup: initializes and exports the Supabase client ###

import os
from dotenv import load_dotenv
from supabase import create_client

# Load/ Retrieve environment variables
load_dotenv()
 
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Sanity check
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase URL or Key is missing")

# Create the client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)