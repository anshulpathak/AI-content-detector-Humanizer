import streamlit as st
from utils.pdf_utils import extract_text_from_pdf, word_count
from utils.pdf_generator import generate_structured_pdf_from_text
from pages.humanize_text import (
    minimal_rewriting, preserve_linebreaks_rewrite,
    count_words, count_sentences,
    extract_citations, restore_citations
)
import re

def show_pdf_humanize_page():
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
        if st.button("Text Humanizer →", type="secondary"):
            st.session_state["current_page"] = "Humanize AI Text"
            st.rerun()
    
    st.title("📄 PDF to Humanized Text Converter")

    st.markdown("""
    ### Transform Entire PDF Documents into Natural, Human-Like Content
    
    Upload a PDF document and automatically convert all AI-generated content into natural, 
    human-sounding text while preserving citations, formatting, and meaning. Perfect for 
    refining academic papers, reports, and documents.
    """)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        #### 📤 **Smart PDF Processing**
        - **Automatic text extraction** from any PDF
        - **Preserves document structure** and paragraphs
        - **Citation protection** - academic references stay intact
        - **Batch processing** - handle long documents efficiently
        """)

    with col2:
        st.markdown("""
        #### ✍️ **Intelligent Humanization**
        - **Sentence-by-sentence enhancement** for natural flow
        - **Synonym replacement** for variety
        - **Academic transitions** for better coherence
        - **Contraction expansion** for formal tone
        """)

    with col3:
        st.markdown("""
        #### 💾 **Easy Export**
        - **Download as PDF** with proper formatting
        - **Download as text** file (.txt)
        - **Before/after statistics** showing improvements
        - **Structured output** with chapters preserved
        """)

    st.markdown("---")

    # Initialize session state
    if "pdf_humanize_processed" not in st.session_state:
        st.session_state["pdf_humanize_processed"] = False
    if "pdf_humanize_name" not in st.session_state:
        st.session_state["pdf_humanize_name"] = None
    if "extracted_pdf_text" not in st.session_state:
        st.session_state["extracted_pdf_text"] = ""
    if "humanized_pdf_text" not in st.session_state:
        st.session_state["humanized_pdf_text"] = ""

    st.subheader("🎛️ Customize Enhancement Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        p_syn = st.slider(
            "**Synonym Replacement Intensity**", 
            0.0, 1.0, 0.2, 0.05,
            help="Higher values replace more words with synonyms"
        )
    
    with col2:
        p_trans = st.slider(
            "**Academic Transition Frequency**", 
            0.0, 1.0, 0.2, 0.05,
            help="Higher values add more transitional phrases"
        )

    st.subheader("📁 Upload Your PDF Document")
    uploaded_pdf = st.file_uploader(
        "Choose a PDF file", 
        type=["pdf"], 
        label_visibility="collapsed"
    )
    st.caption("Drag and drop file here • Limit 200MB per file • PDF format only")

    # Reset processing state if a new file is uploaded
    if uploaded_pdf and st.session_state.get("pdf_humanize_name") != uploaded_pdf.name:
        st.session_state["pdf_humanize_processed"] = False
        st.session_state["pdf_humanize_name"] = uploaded_pdf.name
        st.session_state["extracted_pdf_text"] = ""
        st.session_state["humanized_pdf_text"] = ""

    if uploaded_pdf:
        if st.button("🚀 Humanize PDF Content", type="primary", use_container_width=True):
            pdf_bytes = uploaded_pdf.read()
            
            with st.spinner("📄 Extracting text from PDF..."):
                extracted_text = extract_text_from_pdf(pdf_bytes)
                st.session_state["extracted_pdf_text"] = extracted_text

            if not extracted_text.strip():
                st.error("❌ No text could be extracted from this PDF. Please ensure it contains selectable text.")
                return

            # Show original stats
            orig_wc = count_words(extracted_text)
            orig_sc = count_sentences(extracted_text)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Original Word Count", orig_wc)
            with col2:
                st.metric("Original Sentence Count", orig_sc)

            with st.spinner("🔍 Protecting citations..."):
                no_refs_text, placeholders = extract_citations(extracted_text)
                
            with st.spinner("✍️ Humanizing content... This may take a moment for large documents."):
                partially_rewritten = preserve_linebreaks_rewrite(
                    no_refs_text, p_syn=p_syn, p_trans=p_trans
                )
                
            with st.spinner("✅ Restoring citations and finalizing..."):
                final_text = restore_citations(partially_rewritten, placeholders)
                
                # Normalize spaces
                final_text = re.sub(r"[ \t]+([.,;:!?])", r"\1", final_text)
                final_text = re.sub(r"(\()[ \t]+", r"\1", final_text)
                final_text = re.sub(r"[ \t]+(\))", r"\1", final_text)
                final_text = re.sub(r"[ \t]{2,}", " ", final_text)
                final_text = re.sub(r"``\s*(.+?)\s*''", r'"\1"', final_text)
                
                st.session_state["humanized_pdf_text"] = final_text

            # Calculate new stats
            new_wc = count_words(final_text)
            new_sc = count_sentences(final_text)

            st.session_state["pdf_humanize_processed"] = True
            
            st.success(f"✅ Successfully humanized your PDF! Added **{new_wc - orig_wc} words** and **{new_sc - orig_sc} sentences**")

        # Display results if processed
        if st.session_state["pdf_humanize_processed"] and st.session_state["humanized_pdf_text"]:
            st.subheader("🎉 Your Humanized PDF Content")
            
            # Display humanized text
            st.text_area(
                "Humanized Content",
                st.session_state["humanized_pdf_text"],
                height=400,
                label_visibility="collapsed"
            )

            # Download buttons
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    "📋 Download as Text (.txt)",
                    data=st.session_state["humanized_pdf_text"],
                    file_name=f"humanized_{uploaded_pdf.name.replace('.pdf', '.txt')}",
                    mime="text/plain",
                    type="primary",
                    use_container_width=True
                )
            
            with col2:
                # Generate PDF
                pdf_buffer = generate_structured_pdf_from_text(
                    st.session_state["humanized_pdf_text"],
                    title=f"Humanized: {uploaded_pdf.name.replace('.pdf', '')}"
                )
                st.download_button(
                    "📄 Download as PDF (.pdf)",
                    data=pdf_buffer,
                    file_name=f"humanized_{uploaded_pdf.name}",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

            # Enhancement summary
            st.markdown("### 📊 Enhancement Summary")
            
            orig_wc = count_words(st.session_state["extracted_pdf_text"])
            orig_sc = count_sentences(st.session_state["extracted_pdf_text"])
            new_wc = count_words(st.session_state["humanized_pdf_text"])
            new_sc = count_sentences(st.session_state["humanized_pdf_text"])
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Words Added", new_wc - orig_wc, delta="Enhancement")
            with col2:
                st.metric("Sentences Added", new_sc - orig_sc, delta="Flow")
            with col3:
                st.metric("Final Word Count", new_wc)
            with col4:
                st.metric("Final Sentence Count", new_sc)

            # Show original text in expander
            with st.expander("📄 View Original Extracted Text"):
                st.text_area(
                    "Original PDF Text",
                    st.session_state["extracted_pdf_text"],
                    height=300,
                    label_visibility="collapsed"
                )
    else:
        st.info("""
        👆 **Ready to transform your PDF?** 
        - Upload a PDF document above
        - Adjust enhancement settings with the sliders
        - Click 'Humanize PDF Content' to process
        - Your citations will be automatically protected!
        """)

if __name__ == "__main__":
    show_pdf_humanize_page()