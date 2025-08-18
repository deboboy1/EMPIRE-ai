import streamlit as st, os, requests
st.set_page_config(page_title='Empire AI', page_icon='🤖', layout='wide')
st.title('🤖 EMPIRE — Your Assistant')
EMPIRE_API = os.environ.get('EMPIRE_API','http://127.0.0.1:8800')
if 'messages' not in st.session_state: st.session_state.messages = []
user = st.text_input('Say something to EMPIRE:','')
col1, col2 = st.columns([3,1])
with col1:
    if st.button('Send'):
        if user:
            st.session_state.messages.append(('You', user))
            try:
                r = requests.post(f'{EMPIRE_API}/chat', json={'message': user}, timeout=20).json()
                reply = r.get('reply','(no reply)')
            except Exception as e:
                reply = f'(Backend error: {e})'
            st.session_state.messages.append(('EMPIRE', reply))
with col2:
    if st.button('Add memory: this convo'):
        texts = [m[1] for m in st.session_state.messages if m[0] in ('You','EMPIRE')]
        try:
            requests.post(f'{EMPIRE_API}/memory/add', json={'texts': texts})
            st.success('Saved to memory.')
        except Exception as e:
            st.error(e)
for s,m in st.session_state.messages:
    st.write(f'**{s}:** {m}')
