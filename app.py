
import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
from datetime import datetime, timezone

st.set_page_config(page_title="USA Unclaimed Money Finder", page_icon="🔎", layout="wide")

# Official discovery sources. State systems often require their own interactive search;
# the app does not bypass CAPTCHAs, authentication, or access restrictions.
FEDERAL_SOURCES = [
    {"agency":"USA.gov", "category":"Federal directory", "url":"https://www.usa.gov/unclaimed-money",
     "description":"Official guide to federal and state unclaimed money programs."},
    {"agency":"NAUPA", "category":"State unclaimed property", "url":"https://unclaimed.org/search/",
     "description":"Directory/search entry point for participating state unclaimed-property programs."},
    {"agency":"PBGC", "category":"Pensions", "url":"https://www.pbgc.gov/wr/benefits",
     "description":"Pension benefit search and missing-participant resources. Confirm current search page at PBGC."},
    {"agency":"FDIC", "category":"Failed-bank deposits", "url":"https://closedbanks.fdic.gov/funds/",
     "description":"FDIC unclaimed funds search for certain failed-bank deposits."},
    {"agency":"U.S. Department of Labor", "category":"Unpaid wages", "url":"https://www.dol.gov/agencies/whd/data",
     "description":"Wage and Hour Division public data and enforcement information."},
    {"agency":"U.S. Courts", "category":"Bankruptcy funds", "url":"https://www.uscourts.gov/court-programs/bankruptcy",
     "description":"Bankruptcy program information; individual unclaimed-funds searches may be court-specific."},
    {"agency":"Treasury Fiscal Service", "category":"Treasury securities", "url":"https://www.treasurydirect.gov/",
     "description":"TreasuryDirect information. The former Treasury Hunt service is discontinued."},
]

STATE_PORTALS = [
("Alabama","https://treasury.alabama.gov/unclaimed-property/"),
("Alaska","https://unclaimedproperty.alaska.gov/"),
("Arizona","https://azdor.gov/unclaimed-property"),
("Arkansas","https://www.auditor.ar.gov/unclaimed-property/"),
("California","https://www.sco.ca.gov/upd.html"),
("Colorado","https://colorado.findyourunclaimedproperty.com/"),
("Connecticut","https://portal.ct.gov/OTT/Unclaimed-Property/"),
("Delaware","https://unclaimedproperty.delaware.gov/"),
("Florida","https://fltreasurehunt.gov/"),
("Georgia","https://dor.georgia.gov/unclaimed-property"),
("Hawaii","https://www.unclaimedproperty.hawaii.gov/"),
("Idaho","https://sto.idaho.gov/Unclaimed-Property/"),
("Illinois","https://icash.illinoistreasurer.gov/"),
("Indiana","https://indianaunclaimed.gov/"),
("Iowa","https://greatiowatreasurehunt.gov/"),
("Kansas","https://www.kansascash.com/"),
("Kentucky","https://treasury.ky.gov/Unclaimed-Property/"),
("Louisiana","https://treasury.la.gov/unclaimed-property"),
("Maine","https://www.maineunclaimedproperty.gov/"),
("Maryland","https://interactive.marylandtaxes.gov/Individuals/Unclaim/default.aspx"),
("Massachusetts","https://findmassmoney.com/"),
("Michigan","https://unclaimedproperty.michigan.gov/"),
("Minnesota","https://mn.gov/commerce/consumers/your-money/unclaimed-property/"),
("Mississippi","https://treasury.ms.gov/for-citizens/unclaimed-property/"),
("Missouri","https://treasurer.mo.gov/UnclaimedProperty/"),
("Montana","https://tap.dor.mt.gov/"),
("Nebraska","https://treasurer.nebraska.gov/up/"),
("Nevada","https://nevadatreasurer.gov/Unclaimed_Property/"),
("New Hampshire","https://www.nh.gov/treasury/"),
("New Jersey","https://unclaimedproperty.nj.gov/"),
("New Mexico","https://www.tax.newmexico.gov/individuals/unclaimed-property/"),
("New York","https://www.osc.ny.gov/unclaimed-funds"),
("North Carolina","https://www.nccash.com/"),
("North Dakota","https://land.nd.gov/unclaimed-property"),
("Ohio","https://com.ohio.gov/divisions-and-programs/unclaimed-funds"),
("Oklahoma","https://oktap.tax.ok.gov/OkTAP/_/"),
("Oregon","https://unclaimed.oregon.gov/"),
("Pennsylvania","https://www.patreasury.gov/unclaimed-property/"),
("Rhode Island","https://treasury.ri.gov/unclaimed-property"),
("South Carolina","https://treasurer.sc.gov/what-we-do/unclaimed-property-program/"),
("South Dakota","https://sdtreasurer.gov/Unclaimed_Property"),
("Tennessee","https://treasury.tn.gov/Unclaimed-Property"),
("Texas","https://claimittexas.gov/"),
("Utah","https://mycash.utah.gov/"),
("Vermont","https://www.vermonttreasurer.gov/content/unclaimed-property"),
("Virginia","https://vamoneysearch.org/"),
("Washington","https://ucp.dor.wa.gov/"),
("West Virginia","https://wvtreasury.com/Unclaimed-Property"),
("Wisconsin","https://statetreasury.wisconsin.gov/Pages/UnclaimedProperty.aspx"),
("Wyoming","https://statetreasurer.wyo.gov/unclaimed-property/"),
("District of Columbia","https://dc.findyourunclaimedproperty.com/"),
]

st.title("🔎 USA Unclaimed Money Finder")
st.caption("Official-source research dashboard • Public records only • No private banking data")
st.info("This tool is a discovery and research dashboard. State portals use different systems; many do not expose a public API or permit bulk extraction. It will not bypass login, CAPTCHA, rate limits, or access controls.")

tab1, tab2, tab3 = st.tabs(["Individual lookup", "Aggregate research", "Sources & export"])

with tab1:
    st.subheader("Authorized individual lookup")
    st.write("Search only for yourself, or a person you are legally authorized to represent. Results are searched on the official state portal; this app does not harvest private account details.")
    name = st.text_input("Owner name", placeholder="Full name (optional)")
    state = st.selectbox("State / jurisdiction", ["All states"] + [x[0] for x in STATE_PORTALS])
    if st.button("Prepare official search", type="primary"):
        selected = STATE_PORTALS if state == "All states" else [x for x in STATE_PORTALS if x[0] == state]
        st.session_state["selected_portals"] = selected
        st.session_state["search_name"] = name.strip()
    if "selected_portals" in st.session_state:
        rows = []
        for s, url in st.session_state["selected_portals"]:
            # Query string is intentionally not guessed; most portals have proprietary forms.
            rows.append({"Jurisdiction":s, "Official search portal":url,
                         "Search name entered":st.session_state.get("search_name","") or "(enter directly on portal)",
                         "Method":"Open portal; submit name there"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True,
                     column_config={"Official search portal":st.column_config.LinkColumn("Official search portal")})
        st.caption("For privacy, the name is not transmitted to these sites by this dashboard. Use the official portal's own search form.")

with tab2:
    st.subheader("Country-level and state-level research")
    st.write("Aggregate totals and record counts are shown only when the relevant authority publishes them. No national total is inferred by adding incompatible state figures.")
    category = st.selectbox("Asset category", ["All categories","Bank deposits","Insurance","Stocks / dividends","Wages","Pensions","Refunds","Other property"])
    st.metric("Jurisdictions listed", len(STATE_PORTALS))
    st.metric("Verified live aggregate totals fetched", "Not yet available")
    st.warning("There is no single authoritative live API covering all U.S. unclaimed property. Aggregate amounts must be imported from each state's published reports or open-data API and timestamped.")
    st.markdown("**Federal / national discovery sources**")
    fdf = pd.DataFrame(FEDERAL_SOURCES)
    st.dataframe(fdf, use_container_width=True, hide_index=True,
                 column_config={"url":st.column_config.LinkColumn("Official source")})
    st.download_button("Download federal source directory (CSV)", fdf.to_csv(index=False).encode("utf-8"),
                       "federal_unclaimed_money_sources.csv", "text/csv")

with tab3:
    st.subheader("Source directory")
    sdf = pd.DataFrame([{"Jurisdiction":s,"Official portal":u} for s,u in STATE_PORTALS])
    st.dataframe(sdf, use_container_width=True, hide_index=True,
                 column_config={"Official portal":st.column_config.LinkColumn("Official portal")})
    st.download_button("Download all state portals (CSV)", sdf.to_csv(index=False).encode("utf-8"),
                       "usa_state_unclaimed_property_portals.csv", "text/csv")
    st.markdown("**Data handling**")
    st.markdown("- Public fields only: published owner name, property description, amount (if published), jurisdiction, record ID, source URL, and source update date.\n- Excluded: bank account numbers, SSNs, passwords, private contact details, and non-public claim documents.\n- A claim match is not proof of ownership. Verify identity and submit claims only through the official state or agency.")
    st.caption("Build timestamp: " + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
