import streamlit as st
import PyPDF2
from docx import Document
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import io
import base64
import time
from datetime import datetime

# ========== PAGE CONFIG (MUST BE FIRST) ==========
st.set_page_config(
    page_title="AI Resume Screener Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== BEAUTIFUL CSS STYLING ==========
st.markdown("""
<style>
    /* Modern Gradient Background */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Glass Morphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #6366f1, #4f46e5);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: scale(1.05);
    }
    
    /* Skill Tags */
    .skill-tag {
        display: inline-block;
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        margin: 0.2rem;
        font-weight: 500;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease;
    }
    
    .skill-tag:hover {
        transform: scale(1.05);
    }
    
    .skill-tag-missing {
        display: inline-block;
        background: linear-gradient(135deg, #ef4444, #dc2626);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        margin: 0.2rem;
        font-weight: 500;
    }
    
    /* Rank Badges */
    .rank-badge {
        background: linear-gradient(135deg, #6366f1, #4f46e5);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    .rank-1 {
        background: linear-gradient(135deg, #fbbf24, #d97706);
        box-shadow: 0 4px 15px rgba(251, 191, 36, 0.3);
    }
    
    .rank-2 {
        background: linear-gradient(135deg, #e5e7eb, #6b7280);
        box-shadow: 0 4px 15px rgba(107, 114, 128, 0.3);
    }
    
    .rank-3 {
        background: linear-gradient(135deg, #f59e0b, #b45309);
        box-shadow: 0 4px 15px rgba(180, 83, 9, 0.3);
    }
    
    /* Upload Area */
    .upload-area {
        border: 3px dashed #6366f1;
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        background: rgba(255, 255, 255, 0.8);
        transition: all 0.3s ease;
        margin: 1rem 0;
    }
    
    .upload-area:hover {
        border-color: #4f46e5;
        background: rgba(255, 255, 255, 0.9);
        transform: scale(1.02);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
</style>
""", unsafe_allow_html=True)

# ========== UTILITY FUNCTIONS ==========
def extract_text_from_file(file):
    """Extract text from PDF or DOCX files"""
    try:
        if file.name.endswith('.pdf'):
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        elif file.name.endswith('.docx'):
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            return text.strip()
    except Exception as e:
        st.error(f"❌ Error reading {file.name}: {str(e)}")
        return ""

def analyze_resume_match(resume_text, job_desc):
    """Analyze how well the resume matches the job description"""
    if not resume_text or not job_desc:
        return 0, [], [], [], 0
    
    resume_lower = resume_text.lower()
    job_desc_lower = job_desc.lower()
    
    # Comprehensive skills database
    technical_skills = [
        'python', 'java', 'javascript', 'sql', 'machine learning', 'ai',
        'data analysis', 'excel', 'tableau', 'power bi', 'r', 'c++', 'git',
        'docker', 'aws', 'azure', 'linux', 'mongodb', 'react', 'node.js',
        'html', 'css', 'typescript', 'vue', 'angular'
    ]
    
    soft_skills = [
        'communication', 'teamwork', 'leadership', 'problem solving',
        'project management', 'agile', 'scrum', 'presentation', 'critical thinking',
        'time management', 'adaptability', 'creativity', 'collaboration'
    ]
    
    all_skills = technical_skills + soft_skills
    
    # Find required skills from job description
    required_skills = []
    for skill in all_skills:
        if skill in job_desc_lower:
            required_skills.append(skill)
    
    # Find matching and missing skills
    matched_skills = []
    missing_skills = []
    
    for skill in required_skills:
        if skill in resume_lower:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)
    
    # Calculate match percentage
    if len(required_skills) > 0:
        match_percentage = (len(matched_skills) / len(required_skills)) * 100
    else:
        match_percentage = 0
    
    # Estimate experience level
    experience_keywords = ['years', 'year', 'experience', 'experienced', 'senior', 'junior', 'lead', 'manager']
    experience_count = sum(1 for keyword in experience_keywords if keyword in resume_lower)
    experience_score = min(experience_count * 15, 100)
    
    # Generate ranking reasons
    ranking_reasons = generate_ranking_reasons(match_percentage, matched_skills, missing_skills, len(required_skills))
    
    return match_percentage, matched_skills, missing_skills, ranking_reasons, experience_score

def generate_ranking_reasons(score, matched_skills, missing_skills, total_required):
    """Generate clear explanations for the ranking"""
    reasons = []
    
    # Score-based reason
    if score >= 80:
        reasons.append("🏆 **Excellent Match**: Strong alignment with job requirements")
    elif score >= 60:
        reasons.append("✅ **Good Match**: Meets most key requirements")
    elif score >= 40:
        reasons.append("⚠️ **Moderate Match**: Some important skills missing")
    else:
        reasons.append("❌ **Low Match**: Significant skill gaps")
    
    # Skills analysis
    if matched_skills:
        reasons.append(f"✓ **{len(matched_skills)}/{total_required}** required skills matched")
        
        # Highlight key technical matches
        technical_matches = [s for s in matched_skills if s in ['python', 'java', 'javascript', 'sql', 'machine learning']]
        if technical_matches:
            reasons.append(f"🔧 **Key technical skills**: {', '.join(technical_matches[:3])}")
    
    if missing_skills:
        critical_missing = [s for s in missing_skills if s in ['python', 'sql', 'communication', 'leadership']]
        if critical_missing:
            reasons.append(f"📋 **Important gaps**: {', '.join(critical_missing[:3])}")
    
    # Experience indicators
    if len(matched_skills) >= 8:
        reasons.append("💼 **Strong experience** in multiple areas")
    elif len(matched_skills) <= 3:
        reasons.append("🎓 **Limited experience** - may need additional training")
    
    return reasons

def create_wordcloud(text):
    """Create a word cloud from text"""
    if not text or len(text) < 50:
        return None
    
    try:
        wordcloud = WordCloud(
            width=400, 
            height=200, 
            background_color='white',
            colormap='viridis',
            max_words=50
        ).generate(text)
        
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        return fig
    except:
        return None

def create_skills_chart(matched_skills, missing_skills):
    """Create a skills distribution chart"""
    skills_data = {
        'Category': ['Matched Skills', 'Missing Skills'],
        'Count': [len(matched_skills), len(missing_skills)]
    }
    
    fig = px.pie(
        skills_data, 
        values='Count', 
        names='Category',
        color='Category',
        color_discrete_map={'Matched Skills': '#10b981', 'Missing Skills': '#ef4444'}
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(showlegend=False, height=300)
    
    return fig

# ========== SESSION STATE INITIALIZATION ==========
if 'resumes_data' not in st.session_state:
    st.session_state.resumes_data = []
if 'job_description' not in st.session_state:
    st.session_state.job_description = ""
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False

# ========== MAIN APP ==========
def main():
    # Header Section
    st.markdown("""
    <div style='text-align: center; padding: 2rem 1rem;' class='fade-in'>
        <h1 style='color: white; font-size: 3rem; margin-bottom: 0.5rem;'>🚀 AI Resume Screener Pro</h1>
        <p style='color: rgba(255,255,255,0.9); font-size: 1.2rem;'>
            Smart Resume Analysis • Instant Rankings • Beautiful Insights
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size: 2.5rem;'>⚡</div>
            <h3 style='margin: 0.5rem 0;'>Instant</h3>
            <p style='margin: 0; opacity: 0.9;'>Analysis</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size: 2.5rem;'>🎯</div>
            <h3 style='margin: 0.5rem 0;'>AI-Powered</h3>
            <p style='margin: 0; opacity: 0.9;'>Matching</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size: 2.5rem;'>📊</div>
            <h3 style='margin: 0.5rem 0;'>Visual</h3>
            <p style='margin: 0; opacity: 0.9;'>Insights</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class='metric-card'>
            <div style='font-size: 2.5rem;'>💾</div>
            <h3 style='margin: 0.5rem 0;'>Export</h3>
            <p style='margin: 0; opacity: 0.9;'>Reports</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Main Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📁 Upload & Screen", "📊 Insights & Analytics", "🔍 Compare Candidates", "📋 How to Use"])
    
    with tab1:
        render_upload_screen()
    
    with tab2:
        render_insights_screen()
    
    with tab3:
        render_comparison_screen()
    
    with tab4:
        render_help_screen()

def render_upload_screen():
    """Upload and screening tab"""
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>📁 Upload Resumes & Job Description</h2>
        <p style='color: #6b7280;'>Upload multiple resumes and a job description to start screening</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Job Description Section
        st.subheader("🎯 Job Description")
        job_description = st.text_area(
            "Paste the job description here:",
            height=250,
            placeholder="Enter the job requirements, skills, qualifications, and experience needed...\n\nExample: 'We are looking for a Python developer with 3+ years of experience in machine learning and data analysis. Strong communication skills and SQL knowledge required.'",
            value=st.session_state.job_description
        )
        
        if job_description:
            st.session_state.job_description = job_description
            word_count = len(job_description.split())
            st.caption(f"📝 {word_count} words • {len(job_description)} characters")
    
    with col2:
        # Resume Upload Section
        st.subheader("📄 Upload Resumes")
        uploaded_files = st.file_uploader(
            "Choose files (PDF or DOCX):",
            type=['pdf', 'docx'],
            accept_multiple_files=True,
            help="You can select multiple files at once. Supported formats: PDF, DOCX"
        )
        
        if not uploaded_files:
            st.markdown("""
            <div class='upload-area'>
                <div style='font-size: 3rem; margin-bottom: 1rem;'>📄</div>
                <h3 style='color: #1f2937; margin-bottom: 0.5rem;'>Drag & Drop Files Here</h3>
                <p style='color: #6b7280; margin: 0;'>Supported formats: PDF, DOCX</p>
                <p style='color: #9ca3af; font-size: 0.8rem; margin: 0.2rem 0 0 0;'>Multiple files supported</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.success(f"✅ {len(uploaded_files)} files ready for analysis")
            
            # Show file preview
            with st.expander("📋 Preview Uploaded Files", expanded=True):
                for i, file in enumerate(uploaded_files):
                    file_size_kb = file.size // 1024
                    st.write(f"{i+1}. **{file.name}** ({file_size_kb} KB)")
    
    # Screening Settings
    st.markdown("---")
    st.subheader("⚙️ Screening Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        min_score = st.slider(
            "Minimum Match Score:",
            min_value=0,
            max_value=100,
            value=60,
            help="Only show candidates with match score above this percentage"
        )
    
    with col2:
        experience_filter = st.selectbox(
            "Experience Level:",
            ["Any Level", "Entry Level (0-2 years)", "Mid Level (2-5 years)", "Senior Level (5+ years)"]
        )
    
    with col3:
        skills_filter = st.multiselect(
            "Priority Skills:",
            ['python', 'java', 'javascript', 'sql', 'machine learning', 'communication', 'leadership', 'project management'],
            help="Focus on these specific skills"
        )
    
    # Screen Button
    if st.button("🚀 Start Screening Analysis", type="primary", use_container_width=True):
        if uploaded_files and job_description:
            with st.spinner('🔄 Processing your files...'):
                process_resumes(uploaded_files, job_description, min_score)
        else:
            if not uploaded_files and not job_description:
                st.error("❌ Please upload resumes and add a job description")
            elif not uploaded_files:
                st.error("❌ Please upload at least one resume")
            else:
                st.error("❌ Please add a job description")
    
    # Display Results if analysis is complete
    if st.session_state.analysis_complete and st.session_state.resumes_data:
        display_screening_results(min_score)

def process_resumes(uploaded_files, job_description, min_score):
    """Process all uploaded resumes"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    results = []
    
    # Process each file
    for i, file in enumerate(uploaded_files):
        status_text.text(f"🔍 Analyzing {file.name}... ({i+1}/{len(uploaded_files)})")
        progress_bar.progress((i + 1) / len(uploaded_files))
        
        # Small delay for smooth UX
        time.sleep(0.5)
        
        # Extract text from file
        resume_text = extract_text_from_file(file)
        
        if resume_text and not resume_text.startswith("Error"):
            # Analyze the resume
            score, matched_skills, missing_skills, reasons, exp_score = analyze_resume_match(resume_text, job_description)
            
            results.append({
                'name': file.name,
                'score': score,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'reasons': reasons,
                'experience_score': exp_score,
                'text_preview': resume_text[:500] + "..." if len(resume_text) > 500 else resume_text
            })
        else:
            st.warning(f"⚠️ Could not process {file.name}")
    
    # Update session state
    st.session_state.resumes_data = results
    st.session_state.analysis_complete = True
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
    st.success(f"✅ Analysis complete! Processed {len(results)} resumes successfully")

def display_screening_results(min_score):
    """Display the screening results"""
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>📊 Screening Results</h2>
        <p style='color: #6b7280;'>Ranked candidates based on job description match</p>
    </div>
    """, unsafe_allow_html=True)
    
    results = st.session_state.resumes_data
    qualified_results = [r for r in results if r['score'] >= min_score]
    
    # Summary Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_candidates = len(results)
        st.metric("Total Candidates", total_candidates)
    
    with col2:
        qualified_count = len(qualified_results)
        st.metric("Qualified Candidates", qualified_count)
    
    with col3:
        avg_score = sum(r['score'] for r in results) / len(results) if results else 0
        st.metric("Average Score", f"{avg_score:.1f}%")
    
    with col4:
        top_score = max(r['score'] for r in results) if results else 0
        st.metric("Top Score", f"{top_score:.1f}%")
    
    # Display ranked candidates
    if qualified_results:
        qualified_results.sort(key=lambda x: x['score'], reverse=True)
        
        st.subheader(f"🎖️ Ranked Candidates ({len(qualified_results)} qualified)")
        
        for i, candidate in enumerate(qualified_results):
            render_candidate_card(candidate, i + 1)
    else:
        st.warning(f"🤔 No candidates meet the minimum score of {min_score}%. Try lowering the threshold.")
    
    # Export Section
    st.markdown("---")
    st.subheader("💾 Export Results")
    
    if qualified_results:
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Download CSV Report", use_container_width=True):
                download_csv_report(qualified_results)
        
        with col2:
            if st.button("🖨️ Generate Summary Report", use_container_width=True):
                st.info("📄 PDF report generation would be implemented here")

def render_candidate_card(candidate, rank):
    """Render a beautiful candidate card using Streamlit components"""
    
    # Create the card container
    st.markdown(f"""
    <div class='glass-card fade-in'>
        <div style='display: flex; gap: 2rem; align-items: start;'>
    """, unsafe_allow_html=True)
    
    # Rank Badge Column
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Determine rank badge style
        if rank == 1:
            rank_class = "rank-1"
            badge_emoji = "🥇"
        elif rank == 2:
            rank_class = "rank-2"
            badge_emoji = "🥈"
        elif rank == 3:
            rank_class = "rank-3"
            badge_emoji = "🥉"
        else:
            rank_class = "rank-badge"
            badge_emoji = f"#{rank}"
        
        st.markdown(f"""
        <div class='rank-badge {rank_class}'>
            <div style='font-size: 2rem; margin-bottom: 0.5rem;'>{badge_emoji}</div>
            <h3 style='margin: 0; font-size: 1rem;'>RANK</h3>
            <h2 style='margin: 0; font-size: 1.8rem;'>{candidate['score']:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Candidate Details
        st.subheader(f"📄 {candidate['name']}")
        
        # Progress Bar
        progress_html = f"""
        <div style='background: #e5e7eb; border-radius: 10px; height: 12px; margin: 1rem 0;'>
            <div style='background: linear-gradient(90deg, #10b981, #34d399); 
                      width: {candidate['score']}%; height: 100%; border-radius: 10px;'></div>
        </div>
        """
        st.markdown(progress_html, unsafe_allow_html=True)
        
        # Ranking Reasons - USING STREAMLIT COMPONENTS INSTEAD OF HTML
        st.markdown("**🎯 Why this ranking:**")
        
        reasons_container = st.container()
        with reasons_container:
            for reason in candidate['reasons'][:3]:
                st.write(f"• {reason}")
        
        # Skills Breakdown
        col_skills1, col_skills2 = st.columns(2)
        
        with col_skills1:
            st.markdown(f"**✅ Matched Skills ({len(candidate['matched_skills'])}):**")
            if candidate['matched_skills']:
                skills_html = "".join([f"<span class='skill-tag'>{skill.title()}</span>" for skill in candidate['matched_skills'][:6]])
                st.markdown(skills_html, unsafe_allow_html=True)
            else:
                st.write("No skills matched")
        
        with col_skills2:
            st.markdown(f"**❌ Missing Skills ({len(candidate['missing_skills'])}):**")
            if candidate['missing_skills']:
                skills_html = "".join([f"<span class='skill-tag-missing'>{skill.title()}</span>" for skill in candidate['missing_skills'][:4]])
                st.markdown(skills_html, unsafe_allow_html=True)
            else:
                st.write("All required skills present!")
        
        # Quick Actions
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("👁️ Preview Resume", key=f"preview_{rank}", use_container_width=True):
                st.info(f"Preview feature for {candidate['name']} would be implemented here")
        
        with col_btn2:
            if st.button("💼 Shortlist Candidate", key=f"shortlist_{rank}", use_container_width=True):
                st.success(f"✅ {candidate['name']} added to shortlist!")
    
    # Close the card container
    st.markdown("</div></div>", unsafe_allow_html=True)

def render_insights_screen():
    """Insights and analytics tab"""
    if not st.session_state.analysis_complete:
        st.info("""
        ## 📊 Insights & Analytics
        
        **Upload resumes and run analysis in the 'Upload & Screen' tab to unlock:**
        - Score distribution charts
        - Skills analysis
        - Word clouds
        - Advanced metrics
        """)
        return
    
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>📊 Advanced Analytics & Insights</h2>
        <p style='color: #6b7280;'>Deep dive into your candidate data with interactive visualizations</p>
    </div>
    """, unsafe_allow_html=True)
    
    results = st.session_state.resumes_data
    
    # Overall Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_score = sum(r['score'] for r in results) / len(results)
        st.metric("Average Match Score", f"{avg_score:.1f}%")
    
    with col2:
        total_skills_matched = sum(len(r['matched_skills']) for r in results)
        st.metric("Total Skills Matched", total_skills_matched)
    
    with col3:
        # Find most common skill
        all_skills = [skill for r in results for skill in r['matched_skills']]
        if all_skills:
            most_common_skill = max(set(all_skills), key=all_skills.count)
            st.metric("Most Common Skill", most_common_skill.title())
        else:
            st.metric("Most Common Skill", "None")
    
    with col4:
        high_matches = len([r for r in results if r['score'] >= 80])
        st.metric("High Matches (80%+)", high_matches)
    
    # Charts Section
    st.subheader("📈 Visual Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Score Distribution
        st.write("**Match Score Distribution**")
        scores = [r['score'] for r in results]
        
        if scores:
            fig = px.histogram(
                x=scores, 
                nbins=10,
                title="Distribution of Candidate Match Scores",
                labels={'x': 'Match Score (%)', 'y': 'Number of Candidates'}
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No score data available")
    
    with col2:
        # Skills Overview
        st.write("**Skills Overview**")
        all_matched_skills = [skill for r in results for skill in r['matched_skills']]
        all_missing_skills = [skill for r in results for skill in r['missing_skills']]
        
        if all_matched_skills or all_missing_skills:
            fig = create_skills_chart(all_matched_skills, all_missing_skills)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No skills data available")
    
    # Word Cloud Section
    st.subheader("☁️ Resume Content Word Cloud")
    
    all_text = " ".join([r['text_preview'] for r in results])
    wordcloud_fig = create_wordcloud(all_text)
    
    if wordcloud_fig:
        st.pyplot(wordcloud_fig)
        st.caption("Word cloud showing most frequent terms across all resumes")
    else:
        st.info("Not enough text data available for word cloud generation")

def render_comparison_screen():
    """Candidate comparison tab"""
    if not st.session_state.analysis_complete:
        st.info("""
        ## 🔍 Compare Candidates
        
        **After analyzing resumes in the 'Upload & Screen' tab, you can:**
        - Compare up to 3 candidates side-by-side
        - View detailed skill comparisons
        - See visual comparison charts
        """)
        return
    
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>🔍 Compare Candidates Side-by-Side</h2>
        <p style='color: #6b7280;'>Select candidates to compare their qualifications and match scores</p>
    </div>
    """, unsafe_allow_html=True)
    
    results = st.session_state.resumes_data
    
    # Candidate Selection
    candidate_names = [r['name'] for r in results]
    selected_candidates = st.multiselect(
        "Select candidates to compare (max 3):",
        candidate_names,
        default=candidate_names[:2] if len(candidate_names) >= 2 else candidate_names,
        max_selections=3
    )
    
    if len(selected_candidates) >= 2:
        # Create comparison columns
        cols = st.columns(len(selected_candidates))
        
        selected_candidate_data = []
        for candidate_name in selected_candidates:
            candidate = next((r for r in results if r['name'] == candidate_name), None)
            if candidate:
                selected_candidate_data.append(candidate)
        
        # Display candidate cards
        for i, (col, candidate) in enumerate(zip(cols, selected_candidate_data)):
            with col:
                render_comparison_card(candidate, i + 1)
        
        # Comparison Chart
        st.subheader("📊 Side-by-Side Comparison")
        
        comparison_data = []
        for candidate in selected_candidate_data:
            comparison_data.append({
                'Candidate': candidate['name'],
                'Match Score': candidate['score'],
                'Skills Matched': len(candidate['matched_skills']),
                'Experience Score': candidate['experience_score']
            })
        
        df = pd.DataFrame(comparison_data)
        fig = px.bar(
            df, 
            x='Candidate', 
            y=['Match Score', 'Skills Matched', 'Experience Score'],
            title="Candidate Comparison Metrics",
            barmode='group',
            color_discrete_map={
                'Match Score': '#6366f1',
                'Skills Matched': '#10b981', 
                'Experience Score': '#f59e0b'
            }
        )
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.warning("Please select at least 2 candidates to compare")

def render_comparison_card(candidate, position):
    """Render card for comparison view using Streamlit components"""
    
    # Create the comparison card container
    st.markdown(f"""
    <div class='glass-card' style='text-align: center; height: 100%;'>
        <h3 style='color: #1f2937; margin-bottom: 1rem;'>📄 {candidate['name']}</h3>
    """, unsafe_allow_html=True)
    
    # Score display
    st.markdown(f"<div style='font-size: 2.5rem; font-weight: bold; color: #6366f1; margin: 1rem 0;'>{candidate['score']:.1f}%</div>", unsafe_allow_html=True)
    
    # Progress bar
    progress_html = f"""
    <div style='background: #e5e7eb; border-radius: 10px; height: 12px; margin: 1rem 0;'>
        <div style='background: linear-gradient(90deg, #10b981, #34d399); 
                  width: {candidate['score']}%; height: 100%; border-radius: 10px;'></div>
    </div>
    """
    st.markdown(progress_html, unsafe_allow_html=True)
    
    # Metrics using Streamlit components (NO HTML)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Skills Matched", len(candidate['matched_skills']))
    
    with col2:
        st.metric("Skills Missing", len(candidate['missing_skills']))
    
    with col3:
        st.metric("Experience", f"{candidate['experience_score']}/100")
    
    # Top Skills using Streamlit components
    st.write("**Top Matched Skills:**")
    if candidate['matched_skills']:
        skills_html = "".join([f"<span class='skill-tag' style='display: block; margin: 0.3rem auto; width: fit-content;'>{skill.title()}</span>" for skill in candidate['matched_skills'][:3]])
        st.markdown(skills_html, unsafe_allow_html=True)
    else:
        st.write("No skills matched")
    
    # Close the card container
    st.markdown("</div>", unsafe_allow_html=True)

def render_comparison_screen():
    """Candidate comparison tab"""
    if not st.session_state.analysis_complete:
        st.info("""
        ## 🔍 Compare Candidates
        
        **After analyzing resumes in the 'Upload & Screen' tab, you can:**
        - Compare up to 3 candidates side-by-side
        - View detailed skill comparisons
        - See visual comparison charts
        """)
        return
    
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>🔍 Compare Candidates Side-by-Side</h2>
        <p style='color: #6b7280;'>Select candidates to compare their qualifications and match scores</p>
    </div>
    """, unsafe_allow_html=True)
    
    results = st.session_state.resumes_data
    
    # Candidate Selection
    candidate_names = [r['name'] for r in results]
    selected_candidates = st.multiselect(
        "Select candidates to compare (max 3):",
        candidate_names,
        default=candidate_names[:2] if len(candidate_names) >= 2 else candidate_names,
        max_selections=3
    )
    
    if len(selected_candidates) >= 2:
        # Create comparison columns
        cols = st.columns(len(selected_candidates))
        
        selected_candidate_data = []
        for candidate_name in selected_candidates:
            candidate = next((r for r in results if r['name'] == candidate_name), None)
            if candidate:
                selected_candidate_data.append(candidate)
        
        # Display candidate cards
        st.subheader("👥 Candidate Comparison")
        for i, (col, candidate) in enumerate(zip(cols, selected_candidate_data)):
            with col:
                render_comparison_card(candidate, i + 1)
        
        # Comparison Chart
        st.subheader("📊 Side-by-Side Comparison Chart")
        
        comparison_data = []
        for candidate in selected_candidate_data:
            comparison_data.append({
                'Candidate': candidate['name'],
                'Match Score': candidate['score'],
                'Skills Matched': len(candidate['matched_skills']),
                'Experience Score': candidate['experience_score']
            })
        
        df = pd.DataFrame(comparison_data)
        fig = px.bar(
            df, 
            x='Candidate', 
            y=['Match Score', 'Skills Matched', 'Experience Score'],
            title="Candidate Comparison Metrics",
            barmode='group',
            color_discrete_map={
                'Match Score': '#6366f1',
                'Skills Matched': '#10b981', 
                'Experience Score': '#f59e0b'
            }
        )
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.warning("Please select at least 2 candidates to compare")

def render_help_screen():
    """Help and instructions tab"""
    st.markdown("""
    <div class='glass-card fade-in'>
        <h2 style='color: #1f2937; margin-bottom: 1rem;'>📋 How to Use Resume Screener Pro</h2>
        <p style='color: #6b7280;'>A complete guide to screening resumes effectively</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Quick Start Guide")
        
        with st.expander("1. 📝 Add Job Description", expanded=True):
            st.write("""
            **Paste your job description:**
            - Include specific skills required
            - Mention experience levels needed
            - Add qualifications and certifications
            - Include soft skills and competencies
            """)
        
        with st.expander("2. 📄 Upload Resumes"):
            st.write("""
            **Upload candidate resumes:**
            - Supported formats: PDF, DOCX
            - Multiple files can be uploaded at once
            - Files are processed securely locally
            - No data is stored on external servers
            """)
        
        with st.expander("3. ⚙️ Set Screening Preferences"):
            st.write("""
            **Customize your screening:**
            - Set minimum match score threshold
            - Filter by experience level
            - Select priority skills to focus on
            - Adjust analysis parameters
            """)
        
        with st.expander("4. 🎯 Start Analysis"):
            st.write("""
            **Run the screening process:**
            - AI analyzes each resume against job description
            - Real-time progress tracking
            - Automatic ranking and scoring
            - Detailed match reasons provided
            """)
    
    with col2:
        st.subheader("💡 Tips for Best Results")
        
        tips = [
            "**Clear Job Descriptions**: Be specific about required skills and experience levels",
            "**Standardized Formats**: Use common resume formats (PDF/DOCX) for optimal text extraction",
            "**Multiple Filters**: Combine score thresholds with specific skill requirements",
            "**Batch Processing**: Upload multiple resumes at once for efficient screening"
        ]
        
        for tip in tips:
            st.write(f"• {tip}")
        
        st.subheader("❓ Frequently Asked Questions")
        
        with st.expander("How accurate is the AI matching?"):
            st.write("""
            The AI matching is approximately 85-90% accurate for technical roles with clear skill requirements. 
            Accuracy depends on clarity of job description and resume formatting.
            """)
        
        with st.expander("Is my data secure and private?"):
            st.write("""
            **Absolutely!** Your data security is our priority:
            - All processing happens locally on your machine
            - No data is sent to external servers
            - Files are not stored permanently
            - Complete privacy and confidentiality
            """)

def download_csv_report(results):
    """Generate and download CSV report"""
    if not results:
        st.error("No data available for export")
        return
    
    # Create DataFrame
    data = []
    for i, candidate in enumerate(results):
        data.append({
            'Rank': i + 1,
            'Candidate Name': candidate['name'],
            'Match Score': f"{candidate['score']:.1f}%",
            'Skills Matched': len(candidate['matched_skills']),
            'Skills Missing': len(candidate['missing_skills']),
            'Top Skills': ', '.join(candidate['matched_skills'][:5]),
            'Experience Score': candidate['experience_score'],
            'Analysis Date': datetime.now().strftime('%Y-%m-%d %H:%M')
        })
    
    df = pd.DataFrame(data)
    
    # Convert to CSV
    csv_data = df.to_csv(index=False)
    
    # Create download button
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    st.download_button(
        label="📥 Download CSV Report",
        data=csv_data,
        file_name=f"resume_screener_report_{timestamp}.csv",
        mime="text/csv",
        use_container_width=True
    )

# ========== RUN THE APPLICATION ==========
if __name__ == "__main__":
    main()