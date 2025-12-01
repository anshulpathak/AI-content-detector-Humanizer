import streamlit as st
import pandas as pd
import altair as alt
from utils.ai_detection_utils import classify_text_hf
from nltk.tokenize import sent_tokenize, word_tokenize
from pages.humanize_text import (
    minimal_rewriting,
    preserve_linebreaks_rewrite,
    extract_citations, restore_citations
)
from utils.text_diff_analyzer import analyze_text_changes, generate_visual_diff
import re

def count_words(text):
    return len(word_tokenize(text))

def count_sentences(text):
    return len(sent_tokenize(text))

def show_text_detection_page():
    # Navigation buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("← Back to Main", type="secondary"):
            st.session_state["current_page"] = "Main"
            st.rerun()
    with col2:
        if st.button("PDF Detection →", type="secondary"):
            st.session_state["current_page"] = "PDF Detection & Annotation"
            st.rerun()
    with col3:
        if st.button("Humanize Text →", type="secondary"):
            st.session_state["current_page"] = "Humanize AI Text"
            st.rerun()
    
    st.title("🔍 Text AI Content Detector")

    st.markdown("""
    ### Quick AI Detection for Any Text
    
    Paste any text to instantly analyze whether it was written by AI or humans. Get detailed 
    sentence-by-sentence classification and percentage breakdowns without needing to upload a PDF.
    Perfect for quick checks and validation.
    """)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        #### ⚡ **Instant Analysis**
        - **Paste any text** - no file upload needed
        - **Real-time detection** - results in seconds
        - **Sentence-level accuracy** - precise classification
        - **No limits** - analyze as much text as needed
        """)

    with col2:
        st.markdown("""
        #### 🎯 **Detailed Classification**
        - **Four categories**:
          - 🟢 Human-written
          - 🔵 Human-written & AI-refined
          - 🟠 AI-generated & AI-refined
          - 🔴 AI-generated
        - **Percentage breakdown** by category
        - **Visual charts** for easy understanding
        """)

    with col3:
        st.markdown("""
        #### 📊 **Comprehensive Results**
        - **Interactive visualizations**
        - **Sentence-by-sentence breakdown**
        - **Word and sentence counts**
        - **Export results** as needed
        """)

    st.markdown("---")

    st.markdown("""
    ### 🎯 **Perfect For:**
    - **Quick checks** of short texts and paragraphs
    - **Email verification** - check if emails are AI-written
    - **Content validation** - verify authenticity of articles
    - **Student work review** - quick assignment checks
    - **Social media posts** - analyze authenticity
    """)

    st.info("💡 **Pro Tip**: For best results, paste complete sentences or paragraphs. The AI detection works best with contextual text.")

    st.markdown("---")

    # Initialize session state
    if "text_detection_result" not in st.session_state:
        st.session_state["text_detection_result"] = None
    if "text_detection_percentages" not in st.session_state:
        st.session_state["text_detection_percentages"] = None
    if "text_detection_humanized" not in st.session_state:
        st.session_state["text_detection_humanized"] = None
    if "text_detection_original" not in st.session_state:
        st.session_state["text_detection_original"] = None

    st.subheader("📝 Enter Text to Analyze")
    
    input_text = st.text_area(
        "Paste your text here:", 
        height=250,
        placeholder="Paste the text you want to analyze for AI content detection...",
        label_visibility="collapsed"
    )

    if st.button("🔍 Analyze & Humanize Text", type="primary", use_container_width=True):
        if not input_text.strip():
            st.warning("📝 Please enter some text to analyze first.")
            return

        # Show text stats
        word_count = count_words(input_text)
        sentence_count = count_sentences(input_text)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Word Count", word_count)
        with col2:
            st.metric("Sentence Count", sentence_count)

        # Store original text
        st.session_state["text_detection_original"] = input_text

        with st.spinner("🤖 Analyzing text with AI detection..."):
            classification_map, percentages = classify_text_hf(input_text)
            st.session_state["text_detection_result"] = classification_map
            st.session_state["text_detection_percentages"] = percentages

        with st.spinner("✍️ Generating humanized version..."):
            # Protect citations
            no_refs_text, placeholders = extract_citations(input_text)
            # Humanize with moderate settings
            humanized = preserve_linebreaks_rewrite(no_refs_text, p_syn=0.3, p_trans=0.2)
            # Restore citations
            humanized = restore_citations(humanized, placeholders)
            # Clean up formatting
            humanized = re.sub(r"[ \t]+([.,;:!?])", r"\1", humanized)
            humanized = re.sub(r"(\()[ \t]+", r"\1", humanized)
            humanized = re.sub(r"[ \t]+(\))", r"\1", humanized)
            humanized = re.sub(r"[ \t]{2,}", " ", humanized)
            humanized = re.sub(r"``\s*(.+?)\s*''", r'"\1"', humanized)
            
            st.session_state["text_detection_humanized"] = humanized

        st.success("✅ Analysis and humanization complete! See results below.")

    # Display humanized text first if available
    if st.session_state["text_detection_humanized"]:
        st.subheader("✨ Complete Humanized Text")
        
        # Show stats comparison
        orig_wc = count_words(st.session_state["text_detection_original"])
        orig_sc = count_sentences(st.session_state["text_detection_original"])
        new_wc = count_words(st.session_state["text_detection_humanized"])
        new_sc = count_sentences(st.session_state["text_detection_humanized"])
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Words", f"{new_wc}", delta=f"+{new_wc - orig_wc}")
        with col2:
            st.metric("Sentences", f"{new_sc}", delta=f"+{new_sc - orig_sc}")
        
        # Display humanized text
        st.text_area(
            "Humanized Result",
            st.session_state["text_detection_humanized"],
            height=200,
            label_visibility="collapsed"
        )
        
        # Download button
        st.download_button(
            "📋 Download Humanized Text",
            data=st.session_state["text_detection_humanized"],
            file_name="humanized_text.txt",
            mime="text/plain",
            use_container_width=True
        )
        
        st.markdown("---")

    # Display results if available
    if st.session_state["text_detection_percentages"]:
        st.subheader("📊 AI Detection Results Overview")

        # Create metrics row
        col1, col2, col3, col4 = st.columns(4)
        human_content = st.session_state["text_detection_percentages"].get("Human-written", 0)
        human_ai_refined = st.session_state["text_detection_percentages"].get("Human-written & AI-refined", 0)
        ai_human_refined = st.session_state["text_detection_percentages"].get("AI-generated & AI-refined", 0)
        ai_content = st.session_state["text_detection_percentages"].get("AI-generated", 0)

        with col1:
            st.metric("Human Content", f"{human_content:.1f}%", delta="Original", delta_color="normal")
        with col2:
            st.metric("Human + AI", f"{human_ai_refined:.1f}%", delta="Enhanced", delta_color="off")
        with col3:
            st.metric("AI + Human", f"{ai_human_refined:.1f}%", delta="Edited", delta_color="off")
        with col4:
            st.metric("AI Content", f"{ai_content:.1f}%", delta="Generated", delta_color="inverse")

        st.markdown("#### 📈 Visual Distribution")
        
        df = pd.DataFrame({
            "Category": list(st.session_state["text_detection_percentages"].keys()),
            "Percentage": list(st.session_state["text_detection_percentages"].values())
        })
        
        color_scale = alt.Scale(
            domain=["AI-generated", "AI-generated & AI-refined", "Human-written", "Human-written & AI-refined"],
            range=["#ff6666", "#ff9900", "#66CC99", "#6699FF"]
        )
        
        chart = (
            alt.Chart(df)
            .mark_bar()
            .encode(
                y=alt.Y("Category:N", sort="-x", title="Content Type"),
                x=alt.X("Percentage:Q", title="Percentage (%)", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("Category:N", scale=color_scale, legend=None),
                tooltip=["Category:N", "Percentage:Q"]
            )
            .properties(height=300, width=600)
        )
        st.altair_chart(chart, use_container_width=True)

        st.markdown("#### 📋 Detailed Breakdown")
        st.table(df.set_index("Category").style.format({"Percentage": "{:.1f}%"}))

        # Show granular changes analysis
        if st.session_state["text_detection_original"] and st.session_state["text_detection_humanized"]:
            with st.expander("🎓 Learn What Changed: Detailed Humanization Breakdown"):
                st.markdown("""
                ### 📚 Understanding the Humanization Process
                
                This section shows you **exactly** what changed and **why** - perfect for learning better writing techniques!
                """)
                
                changes = analyze_text_changes(
                    st.session_state["text_detection_original"],
                    st.session_state["text_detection_humanized"]
                )
                
                if changes:
                    st.markdown("### 🔍 Specific Changes Made:")
                    
                    for i, change in enumerate(changes, 1):
                        with st.container():
                            col1, col2 = st.columns([1, 4])
                            with col1:
                                st.markdown(f"### {change['icon']}")
                            with col2:
                                st.markdown(f"**{change['type']}**")
                                st.markdown(f"✏️ Changed: `{change['from']}` → `{change['to']}`")
                                st.info(f"💡 **Why:** {change['reason']}")
                        st.markdown("---")
                    
                    # Show summary of change types
                    st.markdown("### 📊 Change Summary:")
                    change_types = {}
                    for change in changes:
                        change_type = change['type']
                        change_types[change_type] = change_types.get(change_type, 0) + 1
                    
                    for change_type, count in change_types.items():
                        st.markdown(f"- **{change_type}**: {count} instance(s)")
                else:
                    st.info("No significant changes detected. The text was already well-written!")
                
                # Visual word-by-word diff
                st.markdown("### 🎨 Visual Word-by-Word Comparison:")
                st.markdown("**Legend:** ~~Removed~~ | **Added** | Regular (Unchanged)")
                
                # Show first 200 characters of each for comparison
                orig_preview = st.session_state["text_detection_original"][:200] + "..."
                human_preview = st.session_state["text_detection_humanized"][:200] + "..."
                
                diff_result = generate_visual_diff(orig_preview, human_preview)
                
                st.markdown("**Original Text:**")
                st.markdown(diff_result['original_diff'])
                
                st.markdown("**Humanized Text:**")
                st.markdown(diff_result['humanized_diff'])
                
                st.success("""
                📖 **Learning Tip:** Study these changes to understand:
                - How contractions become formal language
                - Where transitions improve flow
                - How synonyms add variety
                - Why word count increases naturally
                """)

        # Show sentence-by-sentence classification with humanized suggestions
        if st.session_state["text_detection_result"]:
            with st.expander("🔍 View Sentence-by-Sentence Classification & Humanization Suggestions"):
                st.info("💡 **See how each sentence can be improved!** Original text and humanized suggestions are shown side-by-side.")
                
                for sentence, classification in st.session_state["text_detection_result"].items():
                    if classification == "Human-written":
                        color = "green"
                        emoji = "🟢"
                    elif classification == "Human-written & AI-refined":
                        color = "blue"
                        emoji = "🔵"
                    elif classification == "AI-generated & AI-refined":
                        color = "orange"
                        emoji = "🟠"
                    else:  # AI-generated
                        color = "red"
                        emoji = "🔴"
                    
                    # Generate humanized version of the sentence
                    try:
                        # Protect citations first
                        no_refs_text, placeholders = extract_citations(sentence)
                        # Humanize with moderate settings
                        humanized = minimal_rewriting(no_refs_text, p_syn=0.3, p_trans=0.1)
                        # Restore citations
                        humanized = restore_citations(humanized, placeholders)
                        # Clean up formatting
                        humanized = re.sub(r"[ \t]+([.,;:!?])", r"\1", humanized)
                        humanized = re.sub(r"[ \t]{2,}", " ", humanized)
                        humanized = re.sub(r"``\s*(.+?)\s*''", r'"\1"', humanized)
                    except:
                        humanized = sentence  # Fallback to original if humanization fails
                    
                    st.markdown(f"{emoji} **{classification}**")
                    
                    # Create two columns for comparison
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**📄 Original:**")
                        st.markdown(f"_{sentence}_")
                    
                    with col2:
                        st.markdown("**✨ Humanized Suggestion:**")
                        st.markdown(f"_{humanized}_")
                    
                    st.markdown("---")

    else:
        st.info("""
        👆 **Ready to analyze and humanize text?**
        - Paste your text in the box above
        - Click 'Analyze & Humanize Text' to process
        - Get complete humanized version with download option
        - View AI detection results with detailed breakdowns
        - See sentence-by-sentence improvements
        """)

if __name__ == "__main__":
    show_text_detection_page()