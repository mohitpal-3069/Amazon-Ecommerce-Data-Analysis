from monitoring import compare, fetch_snapshot
from datetime import datetime,timezone
from pathlib import Path
from io import BytesIO
import os
import pandas as pd
import requests
import streamlit as st
from pipeline import ROOT, database, queries, read

st.set_page_config(page_title="Market Lens | Amazon India",layout="wide")
st.markdown("""<style>[data-testid="stMetric"]{background:#122339;padding:16px;border-radius:14px;border-bottom:3px solid #FFAC38}
[data-testid="stMetricValue"]{font-size:1.8rem}</style>""",unsafe_allow_html=True)
st.sidebar.header("Market Lens")
page=st.sidebar.radio("Workspace",["Overview","Price lab","Ratings","Product explorer","Price monitor","SQL & quality"])
st.sidebar.caption("Amazon India · Independent analysis")
st.markdown(":orange[**AMAZON INDIA**]　 /　 PRODUCT INTELLIGENCE")
st.title(page)
all_data=pd.read_csv(ROOT/"powerbi/Products.csv")
if page=="Price monitor":
    st.caption("Compare a trusted price export against the historical catalog. FX is a separate daily reference.")
    uploaded=st.file_uploader("Optional price snapshot · CSV",type="csv")
    st.download_button("Download blank template","product_id,price,observed_at\n","price_template.csv")
    threshold=st.slider("Price drop alert (%)",1,50,10)
    auto=st.toggle("Check configured feed every minute while open",True)
    @st.fragment(run_every=60 if auto else None)
    def refresh():
        manual=st.button("Check now")
        now=datetime.now(timezone.utc)
        st.caption(f"Checked {now:%d %b %Y · %H:%M UTC}")
        if manual or "fx_time" not in st.session_state or (now-st.session_state.fx_time).total_seconds()>=3600:
            st.session_state.fx_time=now
            st.session_state.fx_failed=False
            try:
                r=requests.get("https://api.frankfurter.dev/v1/latest?base=USD&symbols=INR",timeout=8)
                r.raise_for_status()
                j=r.json()
                rate=float(j["rates"]["INR"])
                if not 0<rate<10000: raise ValueError
                st.session_state.fx=(j["date"],rate)
            except (OSError,ValueError,KeyError,TypeError):
                st.session_state.fx_failed=True
        if st.session_state.fx_failed:
            st.warning("FX check failed. Any displayed quote is cached.")
        if "fx" in st.session_state:
            day,rate=st.session_state.fx
            st.metric("USD 1 in INR",f"₹{rate:.2f}")
            st.caption(f"Frankfurter · reference date {day} · Historical median price at this rate USD {all_data.price.median()/rate:.2f}")
        src=os.getenv("AMAZON_PRICE_CSV")
        endpoint=os.getenv("AMAZON_PRICE_URL")
        if not src and not endpoint and uploaded is None:
            st.info("No live price feed connected. Upload a CSV or configure AMAZON_PRICE_CSV or AMAZON_PRICE_URL on a private server.")
            return
        try:
            if uploaded is not None:
                raw=uploaded.getvalue()
                st.caption("Uploaded snapshot")
            elif src:
                raw=Path(src).read_bytes()
                st.caption("Configured local file")
            else:
                raw=fetch_snapshot(endpoint,os.getenv("AMAZON_PRICE_TOKEN"))
                st.caption("Configured HTTPS snapshot")
            f=pd.read_csv(BytesIO(raw),usecols=["product_id","price","observed_at"],dtype={"product_id":str})
            f.price=pd.to_numeric(f.price)
            f.observed_at=pd.to_datetime(f.observed_at,utc=True)
            if f.empty or f.isna().any().any() or f.product_id.duplicated().any() or not f.price.between(.01,1e9).all() or (f.observed_at>now).any():raise ValueError
        except (ValueError,OSError,TypeError):
            st.error("Invalid feed. Supply one positive INR price and a valid UTC timestamp per product ID.")
            return
        key="upload_history" if uploaded else "file_history"
        if st.button("Reset comparison"):
            st.session_state.pop(key,None)
        try:
            current=compare(f,st.session_state.get(key),now)
        except ValueError as exc:
            st.error(str(exc))
            return
        st.session_state[key]=current
        m=current.reset_index().merge(all_data[["product_id","product_name","price"]],on="product_id",suffixes=("_feed","_archive"))
        st.caption(f"{len(m)} matches · {len(f)-len(m)} unknown IDs · Oldest observation {f.observed_at.min()}")
        if (now-f.observed_at.min()).days>=1:st.warning("Some observations are at least 24 hours old.")
        if m.empty:
            st.warning("No product IDs matched. Check the export against the catalog.")
            return
        m["change_pct"]=100*(m.price_feed/m.price_archive-1)
        alerts=m[(~m.stale) & m.since_previous_pct.round(6).le(-threshold)]
        left,right=st.columns(2)
        left.metric(f"At least {threshold}% below archive",int(m.change_pct.round(6).le(-threshold).sum()))
        right.metric("Fresh drops vs previous observation",len(alerts))
        st.caption("change_pct uses the historical catalog. New drops require two successive observations in this session and a current price under 24 hours old.")
        if len(alerts):
            st.download_button("Download price alerts",alerts.drop(columns="product_name").to_csv(index=False),"price_alerts.csv")
        st.dataframe(m.sort_values("change_pct"),hide_index=True,width="stretch")
    refresh()
    st.stop()
st.caption("Historical Kaggle snapshot · Prices in INR · Ratings measure feedback, not purchases.")
if page=="SQL & quality":
    q=queries()
    with database() as db:
        st.dataframe(db.execute(read("verify_cleaning.sql")).df(),hide_index=True)
        key=st.selectbox("Business analysis",list(q))
        st.code(q[key],language="sql")
        result=db.execute(q[key]).df()
        st.dataframe(result,hide_index=True,width="stretch")
        st.download_button("Export results",result.to_csv(index=False),"analysis.csv")
    st.stop()
cats=st.sidebar.multiselect("Category",sorted(all_data.main_category.unique()))
bands=st.sidebar.multiselect("Price range",sorted(all_data.price_band.unique()))
d=all_data.copy()
if cats:d=d[d.main_category.isin(cats)]
if bands:d=d[d.price_band.isin(bands)]
if d.empty:
    st.warning("No matching products. Clear one filter.")
    st.stop()
for col,label,value in zip(st.columns(4),["Products","Median price","Median discount","Mean rating"],[f"{len(d):,}",f"₹{d.price.median():,.0f}",f"{d.discount_pct.median():.0f}%",f"{d.rating.mean():.2f} / 5" if d.rating.notna().any() else "Unknown"]):
    col.metric(label,value)
if page=="Overview":
    a,b=st.columns([3,2])
    a.subheader("Category mix")
    a.bar_chart(d.main_category.value_counts().rename("Products"),horizontal=True,sort="-Products",color="#FFAD40")
    b.subheader("Price distribution")
    b.bar_chart(d.price_band.value_counts().rename("Products"),color="#64C9C1")
    st.subheader("Category benchmarks")
    st.dataframe(d.groupby("main_category").agg(Products=("product_id","size"),Median_INR=("price","median"),Mean_discount_pct=("discount_pct","mean"),Mean_rating=("rating","mean")).sort_values("Products",ascending=False).round(2),width="stretch")
elif page=="Price lab":
    discount=st.slider("Scenario discount from list price (%)",0,90,25)
    d["scenario_price"]=(d.list_price*(1-discount/100)).round(2)
    d["change"]=d.scenario_price-d.price
    st.caption("Scenario only · No sales volume, margin or demand assumptions.")
    st.bar_chart(d.groupby("price_band")[["price","scenario_price"]].median(),stack=False,color=["#FFAD40","#64C9C1"])
    st.dataframe(d[["product_name","list_price","price","scenario_price","change"]],hide_index=True)
elif page=="Ratings":
    st.subheader("Discount versus rating")
    if d.rating.nunique()>1 and d.discount_pct.nunique()>1:
        st.caption(f"Pearson correlation {d.rating.corr(d.discount_pct):.3f} · {d.rating.count()} rated products · Association alone cannot establish causation.")
    st.scatter_chart(d,x="discount_pct",y="rating",color="main_category")
    st.subheader("High ratings with fewer than 100 ratings")
    st.dataframe(d[(d.rating>=4.5)&(d.rating_count<100)][["product_name","rating","rating_count"]],hide_index=True)
else:
    term=st.text_input("Find product or ID")
    d=d[d.product_name.str.contains(term,regex=False,case=False)|d.product_id.str.contains(term,regex=False,case=False)]
    st.dataframe(d,hide_index=True,width="stretch")
st.download_button("Download selection",d.to_csv(index=False),"products.csv")
