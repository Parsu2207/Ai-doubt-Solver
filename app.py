# app.py - Enhanced Version with AI Integration
import streamlit as st
from utils import extract_text, chunk_text
from models import (
    answer_question_ai, 
    generate_notes_ai,
    generate_flashcards,
    extract_key_concepts,
    generate_study_guide,
    create_quiz_questions
)

# Page configuration
st.set_page_config(
    page_title="AI Study Assistant Pro",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        font-weight: bold;
        background: linear-gradient(120deg, #1f77b4, #2ca02c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .feature-box {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3rem;
        font-weight: bold;
    }
    .quiz-question {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .flashcard {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        cursor: pointer;
        transition: transform 0.3s;
    }
    .flashcard:hover {
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<p class="main-header">🧠 AI Study Assistant Pro</p>', unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Powered by Advanced AI for Better Learning</p>", unsafe_allow_html=True)
st.markdown("---")

# Initialize session state
if 'content' not in st.session_state:
    st.session_state.content = None
if 'filename' not in st.session_state:
    st.session_state.filename = None
if 'chunks' not in st.session_state:
    st.session_state.chunks = None
if 'key_concepts' not in st.session_state:
    st.session_state.key_concepts = None
if 'use_ai' not in st.session_state:
    st.session_state.use_ai = False

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings & Options")
    
    # AI Toggle
    st.session_state.use_ai = st.checkbox(
        "🤖 Use Advanced AI (Claude API)",
        value=st.session_state.use_ai,
        help="Enable this for significantly better results using Claude AI. Requires API key."
    )
    
    if st.session_state.use_ai:
        api_key = st.text_input(
            "Claude API Key:",
            type="password",
            help="Get your API key from console.anthropic.com"
        )
        if api_key:
            st.session_state.api_key = api_key
            st.success("✅ API Key set!")
    
    st.markdown("---")
    
    st.header("📚 Features")
    st.markdown("""
    **🎯 Smart Q&A**
    - Context-aware answers
    - Multi-document support
    - Follow-up questions
    
    **📝 Advanced Notes**
    - AI-generated summaries
    - Bullet points & outlines
    - Key concepts extraction
    
    **🎴 Flashcards**
    - Auto-generated cards
    - Term definitions
    - Concept explanations
    
    **📋 Study Guides**
    - Structured learning paths
    - Topic breakdowns
    - Practice questions
    
    **❓ Quiz Generator**
    - Multiple choice questions
    - True/False questions
    - Short answer prompts
    """)
    
    st.markdown("---")
    st.markdown("**Supported Formats:**")
    st.markdown("📄 PDF | 📃 TXT | 📝 DOCX")

# Main content area
uploaded_file = st.file_uploader(
    "📁 Upload Your Study Material",
    type=['pdf', 'txt', 'docx'],
    help="Upload any course material, textbook chapter, or study document"
)

# Process uploaded file
if uploaded_file is not None:
    if st.session_state.filename != uploaded_file.name:
        with st.spinner("📖 Processing document with AI..."):
            content = extract_text(uploaded_file)
            
            if content.startswith("Error"):
                st.error(f"❌ {content}")
                st.session_state.content = None
                st.session_state.filename = None
                st.session_state.chunks = None
            else:
                st.session_state.content = content
                st.session_state.filename = uploaded_file.name
                # Chunk text for better processing
                st.session_state.chunks = chunk_text(content, chunk_size=1000)
                st.success(f"✅ '{uploaded_file.name}' processed! ({len(st.session_state.chunks)} sections)")
                st.balloons()

# Display options if content is loaded
if st.session_state.content:
    # Show document stats
    with st.expander("📊 Document Statistics", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Words", f"{len(st.session_state.content.split()):,}")
        col2.metric("Characters", f"{len(st.session_state.content):,}")
        col3.metric("Sections", len(st.session_state.chunks))
        col4.metric("File", st.session_state.filename)
    
    st.markdown("---")
    
    # Create tabs for different features
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "❓ Ask Questions",
        "📝 Generate Notes", 
        "🎴 Flashcards",
        "📋 Study Guide",
        "❓ Quiz Me"
    ])
    
    # Tab 1: Question Answering
    with tab1:
        st.subheader("💬 Ask Questions About Your Material")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            question = st.text_input(
                "Your question:",
                placeholder="e.g., What are the main concepts in this chapter?",
                key="qa_input"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            ask_button = st.button("🔍 Get Answer", type="primary", use_container_width=True)
        
        if ask_button and question.strip():
            with st.spinner("🤔 Analyzing and finding the best answer..."):
                try:
                    if st.session_state.use_ai and 'api_key' in st.session_state:
                        answer, confidence, sources = answer_question_ai(
                            st.session_state.content,
                            question,
                            st.session_state.api_key,
                            st.session_state.chunks
                        )
                        
                        st.markdown("### 📝 Answer:")
                        st.info(answer)
                        
                        # Show confidence and sources
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Confidence", f"{confidence}%")
                        with col_b:
                            if sources:
                                with st.expander("📚 Sources"):
                                    for i, source in enumerate(sources, 1):
                                        st.markdown(f"**Section {i}:** {source[:200]}...")
                    else:
                        # Fallback to basic method
                        from models import answer_question_basic
                        answer = answer_question_basic(st.session_state.content, question)
                        st.info(answer)
                        if not st.session_state.use_ai:
                            st.warning("💡 Enable AI mode for better answers!")
                            
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        # Suggested questions
        with st.expander("💡 Suggested Questions"):
            st.markdown("""
            - What are the main topics covered?
            - Can you explain [specific concept]?
            - What are the key takeaways?
            - How does [concept A] relate to [concept B]?
            - What are practical applications of this?
            """)
    
    # Tab 2: Note Generation
    with tab2:
        st.subheader("📝 Generate Study Notes")
        
        col1, col2 = st.columns(2)
        
        with col1:
            note_style = st.selectbox(
                "Note Style:",
                ["Bullet Points", "Detailed Summary", "Outline Format", "Cornell Notes"]
            )
        
        with col2:
            note_length = st.selectbox(
                "Length:",
                ["Brief", "Medium", "Comprehensive"]
            )
        
        if st.button("📋 Generate Notes", type="primary", use_container_width=True):
            with st.spinner("✍️ Creating your study notes..."):
                try:
                    if st.session_state.use_ai and 'api_key' in st.session_state:
                        notes = generate_notes_ai(
                            st.session_state.content,
                            st.session_state.api_key,
                            style=note_style,
                            length=note_length
                        )
                    else:
                        from models import generate_notes_basic
                        notes = generate_notes_basic(st.session_state.content)
                        if not st.session_state.use_ai:
                            st.warning("💡 Enable AI mode for better notes!")
                    
                    st.markdown("### 📚 Your Study Notes:")
                    st.markdown(notes)
                    
                    # Download options
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.download_button(
                            "⬇️ Download as TXT",
                            notes,
                            file_name=f"notes_{st.session_state.filename}.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                    with col_b:
                        st.download_button(
                            "⬇️ Download as Markdown",
                            notes,
                            file_name=f"notes_{st.session_state.filename}.md",
                            mime="text/markdown",
                            use_container_width=True
                        )
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Tab 3: Flashcards
    with tab3:
        st.subheader("🎴 Study Flashcards")
        
        num_cards = st.slider("Number of flashcards:", 5, 20, 10)
        
        if st.button("🎴 Generate Flashcards", type="primary", use_container_width=True):
            with st.spinner("Creating flashcards..."):
                try:
                    if st.session_state.use_ai and 'api_key' in st.session_state:
                        flashcards = generate_flashcards(
                            st.session_state.content,
                            st.session_state.api_key,
                            num_cards=num_cards
                        )
                        
                        st.markdown("### 🎴 Your Flashcards:")
                        st.markdown("*Click to reveal answers*")
                        
                        for i, card in enumerate(flashcards, 1):
                            with st.expander(f"Card {i}: {card['question']}", expanded=False):
                                st.markdown(f"**Answer:** {card['answer']}")
                                if 'explanation' in card:
                                    st.markdown(f"*{card['explanation']}*")
                    else:
                        st.warning("🔒 Enable AI mode to use flashcard generation!")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Tab 4: Study Guide
    with tab4:
        st.subheader("📋 Comprehensive Study Guide")
        
        if st.button("📖 Generate Study Guide", type="primary", use_container_width=True):
            with st.spinner("Creating comprehensive study guide..."):
                try:
                    if st.session_state.use_ai and 'api_key' in st.session_state:
                        guide = generate_study_guide(
                            st.session_state.content,
                            st.session_state.api_key
                        )
                        
                        st.markdown(guide)
                        
                        # Download study guide
                        st.download_button(
                            "⬇️ Download Study Guide",
                            guide,
                            file_name=f"study_guide_{st.session_state.filename}.md",
                            mime="text/markdown",
                            use_container_width=True
                        )
                    else:
                        st.warning("🔒 Enable AI mode to generate study guides!")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Tab 5: Quiz
    with tab5:
        st.subheader("❓ Test Your Knowledge")
        
        col1, col2 = st.columns(2)
        with col1:
            quiz_type = st.selectbox(
                "Question Type:",
                ["Multiple Choice", "True/False", "Short Answer", "Mixed"]
            )
        with col2:
            num_questions = st.slider("Number of questions:", 3, 15, 5)
        
        if st.button("🎯 Generate Quiz", type="primary", use_container_width=True):
            with st.spinner("Creating quiz questions..."):
                try:
                    if st.session_state.use_ai and 'api_key' in st.session_state:
                        questions = create_quiz_questions(
                            st.session_state.content,
                            st.session_state.api_key,
                            num_questions=num_questions,
                            question_type=quiz_type
                        )
                        
                        st.markdown("### 📝 Your Quiz:")
                        
                        for i, q in enumerate(questions, 1):
                            st.markdown(f"<div class='quiz-question'>", unsafe_allow_html=True)
                            st.markdown(f"**Question {i}:** {q['question']}")
                            
                            if q['type'] == 'multiple_choice':
                                answer = st.radio(
                                    "Choose your answer:",
                                    q['options'],
                                    key=f"q_{i}"
                                )
                            elif q['type'] == 'true_false':
                                answer = st.radio(
                                    "Select:",
                                    ["True", "False"],
                                    key=f"q_{i}"
                                )
                            else:
                                answer = st.text_input(
                                    "Your answer:",
                                    key=f"q_{i}"
                                )
                            
                            with st.expander("Show Answer"):
                                st.success(f"**Answer:** {q['answer']}")
                                if 'explanation' in q:
                                    st.info(f"**Explanation:** {q['explanation']}")
                            
                            st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.warning("🔒 Enable AI mode to generate quizzes!")
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")

else:
    # Landing page when no file is uploaded
    st.info("👆 Upload a document to get started!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 🎯 Smart Q&A
        Get accurate answers to your questions with AI-powered context understanding
        """)
    
    with col2:
        st.markdown("""
        ### 📝 Auto Notes
        Generate structured study notes automatically in your preferred style
        """)
    
    with col3:
        st.markdown("""
        ### 🎴 Study Tools
        Create flashcards, quizzes, and comprehensive study guides
        """)

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray;'>Built with ❤️ using Streamlit, Claude AI & Advanced NLP</p>",
    unsafe_allow_html=True
)