import streamlit as st, httpx, os, json

API = os.getenv("API_URL","http://localhost:8000")
st.set_page_config(page_title="QIC Co-Pilot", layout="centered")
st.title("QIC Lifestyle Co-Pilot")
st.caption("Your next best 3 actions — personalized, explainable, 1-tap.")

ctx_area = st.selectbox("Current area", ["West Bay","Al Sadd","Lusail","Corniche"], index=0)

def fetch_recs():
    try:
        r = httpx.post(f"{API}/recommend", json={"user_id":"u1","context_area":ctx_area}, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Backend error: {e}")
        return {"cards":[],"loyalty_points":"?"}

colA, colB = st.columns([1,1])
if colA.button("Refresh recommendations"): pass
data = fetch_recs()

st.metric("Loyalty points", data.get("loyalty_points","?"))

for c in data.get("cards",[]):
    with st.container(border=True):
        st.subheader(c["title"])
        st.write(c["detail"])
        st.caption("Why: " + " • ".join(c["because"]))
        col1,col2 = st.columns([3,1])
        col1.write(f"Earn **{c['loyalty_points']}** points")
        if col2.button(c["cta"], key=c["id"]):
            ep = "book" if c["action"]=="book" else ("renew" if c["action"]=="renew" else None)
            if ep:
                httpx.post(f"{API}/action/{ep}", json={"user_id":"u1","card_id":c["id"]})
                st.success(f"Done! +{c['loyalty_points']} points")

m = httpx.get(f"{API}/metrics")
st.caption(f"Latency p95: {m.json().get('p95_ms',0)} ms • Clicks: {m.json().get('clicks',0)}")
