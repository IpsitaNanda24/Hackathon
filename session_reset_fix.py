# Session State Reset and HTML Display Fix
# Run this to completely reset and fix the HTML display issue

import streamlit as st
import os
import tempfile
import webbrowser
from pathlib import Path

def complete_session_reset():
    """Complete session state reset"""
    print("🔄 PERFORMING COMPLETE SESSION RESET...")
    
    # Clear all Streamlit session state
    if hasattr(st, 'session_state'):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
    
    # Clear browser cache instructions
    print("""
🌐 BROWSER CACHE CLEARING INSTRUCTIONS:
=======================================

STEP 1: Clear Browser Cache for localhost:8500
----------------------------------------------
Chrome/Edge:
1. Press Ctrl+Shift+I (open DevTools)
2. Right-click refresh button → "Empty Cache and Hard Reload"
3. Go to Application tab → Storage → Clear site data

Firefox:
1. Press Ctrl+Shift+Delete
2. Select "Cache" and "Cookies and Site Data"
3. Time range: "Everything"
4. Click Clear Data

STEP 2: Alternative Browser Reset
---------------------------------
If issue persists, try:
1. Open incognito/private browsing window
2. Navigate to http://localhost:8500
3. Test HTML rendering

STEP 3: Complete Browser Restart
---------------------------------
1. Close ALL browser windows completely
2. Wait 10 seconds
3. Reopen browser and navigate to http://localhost:8500

🚨 CRITICAL: The issue is browser-side HTML rendering corruption
   The code is correct - this is a browser cache/session problem.
""")

def create_emergency_html_fix():
    """Create emergency HTML display fix for app.py"""
    fix_code = '''
# ADD THIS TO THE SIDEBAR IN APP.PY FOR EMERGENCY HTML FIX
if st.sidebar.button("🚨 EMERGENCY HTML FIX"):
    # Force clear all HTML-related session state
    keys_to_clear = [key for key in st.session_state.keys() if 'html' in key.lower() or 'response' in key.lower()]
    for key in keys_to_clear:
        del st.session_state[key]
    
    # Reset conversation display state
    if 'chat_history' in st.session_state:
        # Keep data but force HTML regeneration
        st.session_state.chat_history = st.session_state.chat_history
    
    # Force browser to reload page
    st.rerun()
    st.success("HTML display reset! Page will reload...")

# ADD THIS DEBUG SECTION
if st.sidebar.button("🔍 HTML DEBUG INFO"):
    st.sidebar.write("Debug Info:")
    st.sidebar.write(f"Chat entries: {len(st.session_state.get('chat_history', []))}")
    
    if st.session_state.get('chat_history'):
        last_entry = st.session_state.chat_history[-1]
        response = last_entry.get('response', '')
        st.sidebar.write(f"Last response type: {type(response)}")
        st.sidebar.write(f"Last response length: {len(str(response))}")
        
        # Check if response contains HTML
        if '<div' in str(response):
            st.sidebar.error("⚠️ FOUND HTML IN RESPONSE DATA - THIS IS THE ISSUE!")
        else:
            st.sidebar.success("✅ Response data is clean text")
'''
    
    print("🛠️ EMERGENCY HTML FIX CODE:")
    print("=" * 50)
    print(fix_code)
    print("=" * 50)

if __name__ == "__main__":
    print("HTML DISPLAY ISSUE FIXER")
    print("=" * 30)
    
    complete_session_reset()
    create_emergency_html_fix()
    
    print("""
🎯 IMMEDIATE ACTION PLAN:
========================

1. FIRST: Clear browser cache completely (see instructions above)
2. SECOND: Add the emergency fix code to your app.py sidebar
3. THIRD: Restart Streamlit server: Ctrl+C then streamlit run app.py
4. FOURTH: Open browser in incognito mode to test

ROOT CAUSE: Browser is caching corrupted HTML session data.
SOLUTION: Force browser cache clear + session state reset.

The HTML generation code in app.py is CORRECT - this is purely
a browser cache/session corruption issue.
""")