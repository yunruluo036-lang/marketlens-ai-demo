from pathlib import Path
import pandas as pd
import streamlit as st
from marketlens.catalog import Catalog

st.set_page_config(page_title='MarketLens AI',page_icon='◈',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style> .block-container{max-width:1250px;padding-top:2rem} [data-testid="stMetric"]{border:1px solid #293d51;border-radius:12px;padding:16px;background:#142235} [data-testid="stSidebar"]{border-right:1px solid #293d51} h1,h2,h3{letter-spacing:-.025em} </style>''',unsafe_allow_html=True)
root=Path(__file__).resolve().parent/'marketlens_public/snapshot'
with st.sidebar:
    st.title('◈ MarketLens AI')
    st.caption('RESEARCH PLATFORM / v0.8')
    page=st.radio('Workspace',['Overview','Market Data','AI Models','Uncertainty Lab','Decision Lab','Backtesting','Statistical Validation','Research Agent'],label_visibility='collapsed')
    st.divider(); st.caption('Historical research • No live trading')
try:
    catalog=Catalog(root)
except (OSError,ValueError,KeyError) as e:
    st.error('Research snapshot unavailable. Generate it locally with python -m marketlens.export and include the reviewed snapshot in the demo repository.'); st.stop()

def table(key):
    try: return catalog.table(key)
    except (OSError,ValueError,KeyError):
        st.error(f'Research table unavailable or failed integrity check: {key}'); st.stop()
def source(key):
    e=catalog.evidence(key); st.caption(f"Source: {e['source']} · SHA256 {e['snapshot_sha256'][:12]}…")
def show(key):
    d=table(key); st.dataframe(d,hide_index=True,use_container_width=True); source(key); return d
def fee_select(d): return st.selectbox('Hypothetical additional cost per contract (USD)',sorted(d.fee.unique()),index=list(sorted(d.fee.unique())).index(.02) if .02 in d.fee.unique() else 0)
def metrics(items):
    for col,(label,value) in zip(st.columns(len(items)),items): col.metric(label,value)
def money(x): return f'${x:,.2f}' if x>=0 else f'−${abs(x):,.2f}'
def payoff_plot(d): st.bar_chart(d.set_index('rule').total_simulated_payoff)

st.title(page)
st.caption('MarketLens AI  /  Decision intelligence under uncertainty')
st.info('Offline research only. Historical prices are not verified executable quotes; costs and payoffs are hypothetical.')
if page=='Overview':
    d=table('development'); h=table('holdout'); b=table('backtest'); b=b[b.fee==.02]; c=table('coverage')
    metrics([('Development markets',f'{d.markets.sum():,}'),('Holdout markets',f'{h.markets.sum():,}'),('Decision policies',str(b.rule.nunique()))])
    st.subheader('Independent historical evaluation'); payoff_plot(b); source('backtest')
    st.markdown('**Research question:** When does retaining multiple candidate probabilities change decisions, and what are the robustness–opportunity cost trade-offs?')
    st.write('Data → probability models → uncertainty → decision rules → historical evaluation → supplementary statistics.')
    st.warning('The probability set is not automatically a justified ambiguity set. Statistical intervals are post-hoc and subset-specific.')
elif page=='Market Data':
    for key,title in [('development','Development dataset'),('holdout','Historical holdout')]:
        st.subheader(title); d=table(key); st.metric('Valid markets',f'{d.markets.sum():,}'); st.bar_chart(d.set_index('day').markets); st.dataframe(d,hide_index=True); source(key)
    st.subheader('Excluded market reasons'); show('rejections')
elif page=='AI Models':
    st.subheader('Development evaluation'); d=table('models'); split=st.selectbox('Split',sorted(d.split.unique())); d=d[d.split==split]; st.bar_chart(d.set_index('model').brier_score); st.dataframe(d,hide_index=True); source('models')
    st.caption('Lower Brier score and log loss are better. AUC measures ranking, not probability calibration.')
    st.subheader('Frozen models on holdout'); show('holdout_models')
elif page=='Uncertainty Lab':
    d=table('uncertainty').iloc[0]; metrics([('Exploratory markets',int(d.markets)),('Mean range',f'{100*d.mean_range:.2f} pp'),('Direction disagreement',f'{d.direction_disagreement_rate:.2%}')]); source('uncertainty')
    st.bar_chart(pd.DataFrame({'Entropy (bits)':[d.within_entropy,d.between_entropy]},index=['Within-model','Between-model']))
    st.caption('Equal-weight entropy decomposition; proxies, not direct measurements of epistemic or aleatoric uncertainty.')
    st.subheader('Validation-only model eligibility'); show('eligibility')
elif page=='Decision Lab':
    d=table('decisions'); fee=fee_select(d); d=d[d.fee==fee]; st.caption('Phase 6 exploratory sample, not the independent holdout.'); st.bar_chart(d.set_index('rule')[['up','down','abstain']],stack=True); payoff_plot(d); st.dataframe(d,hide_index=True); source('decisions')
    st.subheader('Leave-one-model-out sensitivity'); show('sensitivity'); st.caption('Sensitivity analysis does not select a new candidate set.')
    st.markdown('EU maximizes mean expected utility; Maxmin maximizes worst-case expected utility; Minimax Regret minimizes worst-case expected regret.')
elif page=='Backtesting':
    d=table('backtest'); fee=fee_select(d); x=d[d.fee==fee]; st.subheader('Holdout performance'); payoff_plot(x); st.dataframe(x,hide_index=True); source('backtest')
    st.subheader('Daily cumulative simulated payoff'); p=table('payoff_path'); p=p[p.fee==fee]; st.line_chart(p.pivot(index='day',columns='rule',values='cumulative_payoff')); source('payoff_path'); st.caption('Daily aggregates; maximum drawdown in the table comes from the original market-level evaluation, not this daily curve.')
    st.subheader('Absolute maximum drawdown'); st.bar_chart(x.set_index('rule').max_drawdown)
    st.subheader('Market regime analysis'); r=table('regimes'); kind=st.selectbox('Regime proxy',sorted(r.regime_type.unique())); r=r[(r.fee==fee)&(r.regime_type==kind)]; st.dataframe(r,hide_index=True); source('regimes'); st.caption('Market confidence and model disagreement are not BTC volatility regimes.')
elif page=='Statistical Validation':
    st.warning('Post-hoc supplementary segmented bootstrap. Intervals describe eligible subsets only; no multiple-comparison correction. Missingness may bias results.')
    st.subheader('Coverage'); show('coverage'); d=table('statistics'); fee=fee_select(d); ref=st.selectbox('Reference',sorted(d.reference.unique())); rule=st.selectbox('Policy',sorted(d[d.reference==ref].rule.unique())); x=d[(d.fee==fee)&(d.reference==ref)&(d.rule==rule)].sort_values('block'); st.dataframe(x,hide_index=True); source('statistics')
    st.caption('Positive = policy minus reference. Full mean and eligible-subset mean are distinct. A zero-crossing interval is inconclusive.')
    import altair as alt
    valid=x.dropna(subset=['lower','upper','mean'])
    if not valid.empty:
        base=alt.Chart(valid).encode(y=alt.Y('block:O',title='Block length')); bars=base.mark_rule(strokeWidth=3).encode(x=alt.X('lower:Q',title='USD per market',scale=alt.Scale(zero=True)),x2='upper:Q'); points=base.mark_point(filled=True,size=80).encode(x='mean:Q'); zero=alt.Chart(pd.DataFrame({'zero':[0]})).mark_rule(strokeDash=[4,4]).encode(x='zero:Q'); st.altair_chart(bars+points+zero,use_container_width=True)
    with st.expander('Original frozen bootstrap results'): show('original_bootstrap')
else:
    st.subheader('Research Agent — planned for Phase 9'); st.write('The current release contains deterministic evidence tools, not an LLM or autonomous agent.'); from marketlens.tools import list_tools,read_research_table
    key=st.selectbox('Inspect read-only tool',list_tools()[0]['parameters']['table']); st.json(read_research_table(catalog,key,limit=5)); st.caption('Tool result includes source, snapshot checksum and limitations. No arbitrary file access or execution.')
st.divider(); st.caption(f"Snapshot created {catalog.manifest['created_utc']} · MarketLens AI · Research prototype")
