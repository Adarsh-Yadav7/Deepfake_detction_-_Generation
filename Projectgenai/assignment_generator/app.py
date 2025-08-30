import streamlit as st
import google.generativeai as genai

# -----------------------------
# 🔑 Configure Gemini API (Updated)
# -----------------------------
st.set_page_config(page_title="AI Assignment Generator", page_icon="📘", layout="centered")

GEMINI_API_KEY = "AIzaSyCGS72o8teyhpXI1e5dZFIF-ckSvI1fssg"  # Make sure this key is valid

try:
    genai.configure(api_key=GEMINI_API_KEY)
    st.success("✅ Gemini API configured successfully!")
except Exception as e:
    st.error(f"❌ API Configuration failed: {e}")

# -----------------------------
# 🎯 Function to generate assignment (Updated)
# -----------------------------
def generate_assignment(topic, subject, difficulty, word_limit):
    try:
        # Use the correct model name
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = f"""
        You are an AI-driven assistant that generates project-based assignments. 
        Create 2  a detailed project assignment on the topic: '{topic}'.
        
        Subject: {subject}
        Difficulty: {difficulty}
        Word Limit: Approximately {word_limit} words

        The assignment should include:
        1. 📝 Title
        2. 📋 Description
        3. 🎯 Objectives
        4. 🛠️ Tools/Technologies Required
        5. 📖 Step-by-Step Implementation Guide
        6. 📊 Expected Output/Results
        7. 📝 Evaluation Criteria
        8. 💡 Additional Resources (optional)

        Make the assignment practical, engaging, and educational.
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        return f"Error generating assignment: {str(e)}"

# -----------------------------
# 🖥️ Streamlit UI
# -----------------------------


st.title("📘 AI-Driven Project Assignment Generator")
st.write("Generate project-based assignments instantly using AI")

# Input fields with better defaults
col1, col2 = st.columns(2)

with col1:
    topic = st.text_input("Enter Project Topic:", "Deepfake Detection System")
    subject = st.text_input("Enter Subject:", "Artificial Intelligence")

with col2:
    difficulty = st.selectbox("Select Difficulty Level:", ["Beginner", "Intermediate", "Advanced"])
    word_limit = st.slider("Word Limit:", 100, 2000, 500)

# Additional options
st.subheader("🎛️ Additional Options")
col3, col4 = st.columns(2)
with col3:
    include_code = st.checkbox("Include code examples", value=True)
with col4:
    include_resources = st.checkbox("Include learning resources", value=True)

if st.button("🚀 Generate Assignment", type="primary"):
    if not topic or not subject:
        st.warning("⚠️ Please fill in all required fields")
    else:
        with st.spinner("🤖 AI is generating your project assignment..."):
            try:
                output = generate_assignment(topic, subject, difficulty, word_limit)
                
                st.success("✅ Assignment Generated Successfully!")
                st.subheader("📋 Generated Assignment")
                
                # Display with better formatting
                st.markdown(output)
                
                # Download option
                st.download_button(
                    label="📥 Download as Text",
                    data=output,
                    file_name=f"{topic.replace(' ', '_')}_assignment.txt",
                    mime="text/plain",
                    type="primary"
                )
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Make sure your Gemini API key is valid and you have internet connection")

# Add sidebar information
st.sidebar.title("ℹ️ About")
st.sidebar.info("""
This AI-powered tool generates project-based assignments for students and educators.

**Features:**
- Customizable assignments
- Multiple difficulty levels
- Downloadable format
- AI-powered content generation

**How to use:**
1. Fill in the topic and subject
2. Select difficulty level
3. Adjust word limit if needed
4. Click 'Generate Assignment'
""")

# Add API key validation in sidebar
st.sidebar.subheader("🔑 API Status")
if GEMINI_API_KEY:
    st.sidebar.success("API Key: Configured")
else:
    st.sidebar.error("API Key: Missing")

st.sidebar.subheader("📊 Usage Tips")
st.sidebar.write("""
- Be specific with your topic
- Choose appropriate difficulty level
- Include relevant subject area
- Use descriptive titles for better results
""")