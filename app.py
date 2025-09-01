import streamlit as st
from smart_librarian.rag import ensure_loaded, retrieve
from smart_librarian.llm import recommend_with_tool
from smart_librarian.moderate import is_inappropriate, safe_guard

st.set_page_config(page_title="Smart Librarian", page_icon="📚")
st.title("Smart Librarian 📚")

q = st.text_input("Ce te interesează? (ex: Vreau o carte despre prietenie și magie)")
k = st.slider("Top-K candidați (RAG)", 3, 8, 5)
if st.button("Caută") and q:
    if is_inappropriate(q):
        st.warning(safe_guard(q))
    else:
        # proceed with RAG + LLM
        ensure_loaded()
        cands = retrieve(q, k=k)
        with st.expander("Candidați (RAG)"):
            for c in cands:
                st.write(f"**{c['metadata']['title']}** — {c['document']}")
        result = recommend_with_tool(q, cands)
        st.markdown("---")
        st.subheader("Răspuns")
        st.write(result)
