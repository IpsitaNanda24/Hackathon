# 🔧 Natural Language Query Troubleshooting Guide

## ✅ **Status: Backend Processing is Working Correctly**

I've tested the natural language processing and confirmed:
- ✅ A2A Weather Agent is working
- ✅ Orchestrator routing is working  
- ✅ Query analysis is working
- ✅ Response generation is working
- ✅ MCP server is running (port 8001)
- ✅ Streamlit app is starting correctly

## 🔍 **Potential Issues & Solutions**

### 1. **Browser/Frontend Issues**
The backend is working, so the issue might be in the browser or frontend display.

**Solutions:**
- **Hard refresh**: Ctrl+F5 or Ctrl+Shift+R
- **Clear browser cache**: Settings → Privacy → Clear browsing data
- **Try incognito/private mode**
- **Try a different browser** (Chrome, Firefox, Edge)

### 2. **Streamlit Session State Issues**
Sometimes Streamlit session state can get corrupted.

**Solutions:**
- Use the **"🗑️ Clear Chat History"** button in the sidebar
- Use the **"🔄 Fix HTML Display"** button in the sidebar  
- Use the **"🚨 EMERGENCY HTML FIX"** button as last resort

### 3. **Input Method Selection**
Make sure you're using the correct input method.

**Steps:**
1. Click **"📝 Natural Language Query"** button (should turn blue)
2. Enter your query in the text field: `"What's the weather in Paris?"`
3. Click **"🚀 Submit Query"**

### 4. **API Key Issues**
The system should get the API key automatically, but check for errors.

**Check:**
- Look for any red error messages in the Streamlit app
- Check the terminal output for authentication warnings

### 5. **Model Selection Issues**
Try a different Gemini model in the sidebar.

**Steps:**
1. In sidebar under "🤖 Gemini Model"
2. Try switching from "Gemini 2.0 Flash (Experimental)" to "Gemini 1.5 Flash"
3. Test the query again

## 🧪 **Step-by-Step Debugging Process**

### Step 1: Test Basic Functionality
1. Open Streamlit app: http://localhost:8501
2. Try the **ZIP Code Lookup** first with `10001`
3. If ZIP lookup works, the backend is definitely working

### Step 2: Test Natural Language
1. Click **"📝 Natural Language Query"** 
2. Use a simple sample query: **"What's the weather in Paris?"**
3. Check for any error messages or spinner that never stops

### Step 3: Check Sample Queries
1. In the sidebar under "📝 Sample Queries"
2. Try clicking any of the preset options
3. These should clear the chat and run immediately

### Step 4: Monitor for Errors
1. **Browser Console**: Press F12 → Console tab → Look for JavaScript errors
2. **Streamlit Output**: Check the terminal running Streamlit for Python errors
3. **Network Tab**: F12 → Network → Look for failed requests

## ⚡ **Quick Fixes to Try**

### Fix 1: Complete Reset
```bash
# Stop Streamlit (Ctrl+C)
# Restart Streamlit
streamlit run app.py
```

### Fix 2: Clear All Cache
1. Click **"🚨 EMERGENCY HTML FIX"** button in sidebar
2. This forces a complete UI reset

### Fix 3: Test Different Queries
Try these specific working queries:
- `"Weather in London"`
- `"Current temperature in Tokyo"`
- `"What's the weather like in New York?"`

## 📊 **Expected Behavior**

When working correctly, you should see:
1. **Input Detection**: Blue info message like "🔍 **Detected**: Weather Query → Routing to Weather Agent"
2. **Processing Spinner**: "🔄 Analyzing your query and routing to the best agent..."
3. **Success Message**: "✅ Query processed successfully! Agent used: 🤖 Root Agent → A2A Weather Agent"
4. **Response Display**: Weather data in a formatted table with location, temperature, etc.

## 🆘 **If Still Not Working**

### Check These Specific Things:

1. **Exact Error Messages**: Look for any red error text and copy it exactly
2. **Spinner Behavior**: Does the spinner appear and then disappear, or get stuck?
3. **Button Response**: Does the "🚀 Submit Query" button respond when clicked?
4. **Sample Queries**: Do the sidebar sample query buttons work?

### Advanced Debugging:

1. **Terminal Output**: Check the terminal running Streamlit for Python error messages
2. **Browser DevTools**: F12 → Console → Look for JavaScript errors
3. **Network Activity**: F12 → Network → See if requests are being made

---

## 🎯 **Most Likely Solution**

Based on my testing, the backend is working perfectly. The issue is most likely:
1. **Browser caching** - Try Ctrl+F5 hard refresh
2. **Streamlit session state** - Use the "🗑️ Clear Chat History" button
3. **Input method confusion** - Make sure "📝 Natural Language Query" is selected (blue)

Try these in order, and the natural language queries should start working immediately! 🚀

---

**Live Demo URL**: https://a2a-weather-agent-173701449015.us-central1.run.app