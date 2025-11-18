@echo off
echo ===================================
echo    BROWSER CACHE CLEAR SCRIPT
echo ===================================
echo.
echo This script will help you clear browser cache for localhost:8500
echo to fix the HTML rendering issue.
echo.
echo STEP 1: Close all browser windows
echo ---------------------------------
echo Please close ALL browser windows completely, then press any key...
pause >nul
echo.
echo STEP 2: Clear browser data manually
echo -----------------------------------
echo Open your browser and clear cache for localhost:8500:
echo.
echo Chrome/Edge:
echo 1. Press Ctrl+Shift+I (open DevTools)
echo 2. Right-click refresh button → "Empty Cache and Hard Reload"
echo 3. Go to Application tab → Storage → Clear site data
echo.
echo Firefox:
echo 1. Press Ctrl+Shift+Delete
echo 2. Select "Cache" and "Cookies and Site Data" 
echo 3. Time range: "Everything"
echo 4. Click Clear Data
echo.
echo Press any key after clearing browser cache...
pause >nul
echo.
echo STEP 3: Restart Streamlit server
echo --------------------------------
echo 1. Go back to your terminal where Streamlit is running
echo 2. Press Ctrl+C to stop the server
echo 3. Run: streamlit run app.py
echo 4. Open http://localhost:8500 in a FRESH browser window
echo.
echo STEP 4: Use Emergency Fix Button
echo --------------------------------
echo 1. In the Streamlit app sidebar, click "🚨 EMERGENCY HTML FIX"
echo 2. This will clear all session state and force HTML regeneration
echo.
echo ===================================
echo If issue persists, try incognito mode!
echo ===================================
pause