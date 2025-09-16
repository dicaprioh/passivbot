import streamlit as st
import sys

st.title('Streamlit diagnostic page')
st.write('python executable:', sys.executable)
st.write('python version:', sys.version)
try:
    st.write('streamlit version:', st.__version__)
except Exception as e:
    st.write('streamlit version: import error', e)

st.write('sys.path:')
for p in sys.path:
    st.write(p)

st.button('ok')

