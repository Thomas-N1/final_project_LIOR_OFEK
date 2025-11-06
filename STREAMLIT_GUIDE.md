# 🎨 Streamlit Web Interface Guide

## 🚀 Quick Start

### Launch the Web Interface

```bash
./launch_ui.sh
```

This will:
1. Check if Streamlit is installed (install if needed)
2. Launch the web interface
3. Open your browser to http://localhost:8501

**Or manually:**
```bash
streamlit run streamlit_app.py
```

---

## 📱 Interface Features

### 🏠 Home Page
- **Project Overview** - Understanding what the pipeline does
- **Quick Stats** - Agent count, expected runtime
- **Setup Status** - Visual checks for API key, data file, dependencies
- **Architecture Diagram** - System flow visualization

### ⚙️ Configuration Page
- **API Key Setup** - Enter and save your OpenAI API key directly in the UI
- **Data File Status** - See which data file is being used
- **Data Preview** - View sample rows from your dataset
- **Pipeline Settings** - Model configuration (view-only)

### 🚀 Run Pipeline Page
- **One-Click Execution** - Start the pipeline with a button click
- **Real-Time Progress** - Live progress bar and status updates
- **Execution Logs** - See what's happening in real-time
- **Stop/Resume** - Control pipeline execution

### 📊 Results Page
- **Overview Tab** - Summary of all generated files
- **EDA Report Tab** - View business insights and open interactive EDA
- **Model Performance Tab** - See confusion matrix, ROC curve, feature importance
- **All Files Tab** - Download any output file

---

## 🎯 Step-by-Step Usage

### 1. Launch Interface
```bash
cd retail_crewai_project
./launch_ui.sh
```

### 2. Check Setup (Home Page)
- Verify all green checkmarks:
  - ✅ .env file exists
  - ✅ API key configured
  - ✅ Data file found

### 3. Configure (if needed)
- If API key is missing:
  - Go to **Configuration** page
  - Enter your API key
  - Click "Save API Key"

### 4. Run Pipeline
- Go to **Run Pipeline** page
- Click "▶️ Start Pipeline"
- Watch real-time progress
- Wait 5-10 minutes for completion

### 5. View Results
- Go to **Results** page
- Explore different tabs:
  - View EDA insights
  - See model metrics
  - Download files

---

## 🎨 Interface Benefits

### For Presentation
- ✅ **Professional Look** - Beautiful, modern UI
- ✅ **Visual Progress** - See pipeline running live
- ✅ **Easy Demo** - No command line needed
- ✅ **Interactive Results** - Click to explore outputs

### For Development
- ✅ **Quick Testing** - Start/stop pipeline easily
- ✅ **Configuration** - Change settings without editing files
- ✅ **Debugging** - See logs in real-time
- ✅ **File Management** - Download results directly

---

## 💡 Tips

### Best Practices
1. **First Time**
   - Check Home page for setup status
   - Configure API key if needed
   - Verify data file is detected

2. **Running Pipeline**
   - Don't close browser during execution
   - Keep terminal window open
   - Watch logs for any errors

3. **After Completion**
   - Review all tabs in Results page
   - Download important files
   - Open EDA report in browser for full experience

### Keyboard Shortcuts
- **R** - Refresh app
- **C** - Clear cache
- **Ctrl+C** - Stop server (in terminal)

---

## 🐛 Troubleshooting

### "Address already in use"
If port 8501 is busy:
```bash
streamlit run streamlit_app.py --server.port 8502
```

### UI not updating
Press **R** to refresh or **C** to clear cache

### Can't see logs
Expand the "📋 Execution Logs" section in Run Pipeline page

### Browser doesn't open automatically
Manually visit: http://localhost:8501

---

## 🎓 For University Presentation

### Demo Flow
1. **Start** - Show Home page, explain architecture
2. **Config** - Show how easy it is to set up
3. **Run** - Click button, show real-time execution
4. **Results** - Navigate through all visualizations
5. **Impact** - Discuss business insights from model

### Talking Points
- "Visual interface makes AI accessible"
- "Real-time monitoring of AI agents"
- "Professional presentation of results"
- "Easy to use for non-technical stakeholders"

---

## 📞 Quick Commands

```bash
# Launch UI
./launch_ui.sh

# Or manually
streamlit run streamlit_app.py

# Custom port
streamlit run streamlit_app.py --server.port 8502

# Stop server
# Press Ctrl+C in terminal
```

---

**Enjoy your visual AI pipeline! 🎨🤖**
