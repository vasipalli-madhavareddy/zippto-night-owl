import pandas as pd
import streamlit as st

st.set_page_config(page_title='Zippto Night Owl', layout='wide')

@st.cache_data
def load():
    return pd.read_parquet('dash_data/orders.parquet'), pd.read_csv('dash_data/store_cost.csv')
orders, stores = load()

def band(h):
    return 'Night 00-04' if h < 4 else 'Morning 04-12' if h < 12 else 'Afternoon 12-17' if h < 17 else 'Evening 17-24'
orders['band'] = orders.hour.map({h: band(h) for h in range(24)})

st.title('Zippto Night Owl: do late-night orders make money?')
side = st.sidebar
weeks = sorted(orders.week.unique())
start, end = side.select_slider('Weeks (week starting)', weeks, value=('2026-09-28', weeks[-1]))
def pick(label, col):
    options = sorted(orders[col].unique())
    return side.multiselect(label, options, default=options)
cities = pick('City', 'city')
bands = pick('Hour band', 'band')
groups = pick('Experiment group', 'group')

# base = place and time filters only; o = all filters
base = orders[orders.week.between(start, end) & orders.city.isin(cities)]
o = base[base.band.isin(bands) & base.group.isin(groups)]
sc = stores[stores.week.between(start, end) & stores.city.isin(cities)]

def store_cost(sel, allnight, cost):
    # night store cost, shared by the fraction of night orders selected
    total = allnight.shape[0]
    return cost * sel.night.sum() / total if total else (cost if 'Night 00-04' in bands else 0)

if o.empty:
    st.warning('No orders for these filters.')
    st.stop()

def metrics(sel, allnight, cost):
    n = len(sel)
    return {'Orders': n, 'GMV (Rs)': sel.gmv.sum(), 'AOV (Rs)': sel.gmv.mean(),
            'Margin per order (Rs)': (sel.margin.sum() - store_cost(sel, allnight, cost)) / n,
            'Repeat rate %': 100 * (sel.customer.value_counts() >= 2).mean(),
            'On-time %': 100 * sel.ontime.mean()}

m = metrics(o, base[base.night], sc.cost.sum())
for col, (name, value) in zip(st.columns(6), m.items()):
    col.metric(name, f'{value:,.0f}' if name in ('Orders', 'GMV (Rs)') else f'{value:,.2f}')
st.caption('Repeat rate: share of customers in this selection with 2+ orders. '
           'Margin is before refunds and includes night store cost.')

def table(col, sel, allbase, costs):
    rows = []
    for key, part in sel.groupby(col):
        night = allbase[allbase.night & (allbase[col] == key)] if col != 'hour' else allbase[allbase.night]
        c = costs[costs[col] == key].cost.sum() if col in costs else costs.cost.sum()
        rows.append({col: key, **metrics(part, night, c)})
    return pd.DataFrame(rows).set_index(col)

trend = table('week', o, base, sc)
left, right = st.columns(2)
left.subheader('Orders by week'); left.line_chart(trend['Orders'])
right.subheader('Margin per order by week'); right.line_chart(trend['Margin per order (Rs)'])

st.subheader('By city')
st.dataframe(table('city', o, base, sc).round(2), width='stretch')

st.subheader('Drill down: city, then store, then hour')
city = st.selectbox('City', sorted(o.city.unique()))
co, cb, cc = o[o.city == city], base[base.city == city], sc[sc.city == city]
st.dataframe(table('store_id', co, cb, cc).round(2), width='stretch')
store = st.selectbox('Store', sorted(co.store_id.unique()))
st.dataframe(table('hour', co[co.store_id == store], cb[cb.store_id == store],
                   cc[cc.store_id == store]).round(2), width='stretch')
