# AI Question Generator Bot - Teams Edition

This project is a quiz bot that generates custom multiple-choice questions about any topic using AI. Built with Streamlit and Llama 3, it runs locally for maximum privacy and security, making it ideal for team learning and knowledge assessment in corporate environments.

## Project Summary

The Teams Question Bot leverages local AI to create personalized quizzes on demand. It features:

- **Local Processing**: All AI operations run on your machine with no external API dependencies
- **Customizable Difficulty**: Choose between beginner, intermediate, and advanced questions
- **Interactive Interface**: Clean, easy-to-use web interface powered by Streamlit
- **Performance Optimized**: Question caching and optimized AI parameters
- **Immediate Feedback**: Detailed results with correct/incorrect answer tracking

## Requirements

- **Operating System**: macOS (also works on Linux/Windows with minor adjustments)
- **Python**: Version 3.8 or newer
- **RAM**: Minimum 8GB (16GB recommended for better performance)
- **Storage**: ~5GB free space for the AI model
- **Processor**: x86-64 compatible CPU (Apple Silicon Macs also supported)
- **Network**: Local network only (if deploying for team use)
- **Python Packages**: streamlit, requests

## What This Bot Does

1. Asks for a topic and difficulty level (beginner, intermediate, advanced)
2. Generates 3 multiple-choice questions about the chosen topic
3. Presents questions one by one with four possible answers
4. Tracks user responses and evaluates answers
5. Provides a detailed score report with correct/incorrect breakdown
6. Adds entertaining corporate-style feedback for incorrect answers

## Detailed Setup Instructions

### Step 1: Install Required Software

1. Install Python 3.8+ if not already installed
   ```
   # Check current version
   python3 --version
   
   # Install via homebrew if needed
   brew install python
   ```

2. Clone or download this repository:
   ```
   git clone <repository-url>
   # Or download and extract the ZIP file
   ```

3. Navigate to the project folder:
   ```
   cd /path/to/TeamsBotV2
   ```

### Step 2: Set Up Virtual Environment

1. Create a virtual environment:
   ```
   python -m venv venv
   ```

2. Activate it:
   ```
   source venv/bin/activate
   ```

### Step 3: Install Dependencies

1. Install required Python packages:
   ```
   pip install streamlit requests
   ```

   or install from requirements file if provided:
   ```
   pip install -r requirements.txt
   ```

2. Install Ollama (for local AI model running):
   ```
   curl -fsSL https://ollama.com/install.sh | sh
   ```

### Step 4: Set Up AI Model

1. After installing Ollama, pull the Llama 3 model:
   ```
   ollama pull llama3
   ```

2. Start the Ollama service:
   ```
   ollama serve
   ```
   (This will run in the background on port 11434)

### Step 5: Launch the Application

1. With Ollama running, start the Streamlit app:
   ```
   streamlit run app.py
   ```

2. The application will open in your default web browser at http://localhost:8501

## Team Deployment Instructions

To make this quiz bot available to your entire team:

1. Set up the application on a server accessible to your team network
2. Run Streamlit with the network flag:
   ```
   streamlit run app.py --server.address 0.0.0.0
   ```
3. Share the server's IP address and port with team members:
   ```
   http://<server-ip>:8501
   ```
4. Ensure your firewall permits access to port 8501

## Using the Bot

1. Access the web interface at http://localhost:8501 (or team server URL)
2. Select a difficulty level from the dropdown (beginner, intermediate, advanced)
3. When prompted, enter any topic you'd like questions about
4. The bot will generate 3 multiple-choice questions
5. Answer each question by selecting one of the four options
6. Click "Submit Answer" to proceed to the next question
7. After completing all questions, review your score and feedback
8. The system automatically resets after providing results, ready for a new topic

## Troubleshooting Guide

### Problem: Application fails to start

**Symptoms:** Error messages when running `streamlit run app.py`
**Solutions:**
- Ensure virtual environment is activated (`source venv/bin/activate`)
- Verify Streamlit is installed (`pip install streamlit`)
- Check for Python version compatibility (`python --version`)

### Problem: Questions aren't generating

**Symptoms:** Spinner runs indefinitely or error message appears
**Solutions:**
- Verify Ollama is running (`ps aux | grep ollama`)
- Restart Ollama service (`ollama serve`)
- Check if model is properly downloaded (`ollama list`)
- Try simpler topics with more common knowledge

### Problem: Bot is extremely slow to generate questions

**Symptoms:** Generation takes more than 30 seconds
**Solutions:**
- Check system resources (CPU/RAM usage)
- Reduce competition from other resource-intensive applications
- Verify your machine meets minimum RAM requirements (8GB+)
- Consider using a more optimized model variant
- Check Ollama server logs for generation time (normal generation time is approximately 10 seconds)

### Problem: Team members can't access the server

**Symptoms:** "Connection refused" or "Page not found" errors
**Solutions:**
- Confirm server is running with proper address flag (`--server.address 0.0.0.0`)
- Check network firewall settings to allow port 8501
- Verify team members are using the correct IP address
- Test access within the same network first
- Ensure team members are on the same network or have VPN access if required

## Security Features

- **Zero External API Calls**: All processing happens locally
- **No Data Transmission**: Questions and answers never leave your machine
- **Corporate Firewall Compatible**: No internet access required after setup
- **Session-Based**: Each quiz session has unique identifier with no persistence
