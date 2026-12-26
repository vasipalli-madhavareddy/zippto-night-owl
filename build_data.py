# makes the small files the dashboard reads
import os
from analysis import *

os.makedirs('dash_data', exist_ok=True)
x = d.copy()
x['night'] = x.ist.dt.hour < 4
x['hour'] = x.ist.dt.hour
x['week'] = (x.ist.dt.normalize() - pd.to_timedelta(x.ist.dt.weekday, unit='D')).dt.strftime('%Y-%m-%d')
x['margin'] = (cost['gross_margin_on_goods']*(x.gmv-x.discount) + x.delivery_fee
               - x.hour.map(rider) - cost['packaging_cost_per_order'])
x['ontime'] = x.delivered_minutes <= x.promised_minutes
grp = pd.read_csv(P+'experiment_assignment.csv').set_index('customer_id').experiment_group
x['group'] = x.customer_id.map(grp).fillna('not assigned')
x['customer'] = pd.factorize(x.customer_id)[0]   # hides real IDs
x[['week','city','store_id','hour','night','group','customer','gmv','margin','ontime']].to_parquet('dash_data/orders.parquet', index=False)

days = pd.date_range(LAUNCH, x.ist.max().normalize())
ns = st[st.night_enabled][['store_id','city']].merge(pd.DataFrame({'date':days}), how='cross')
ns['week'] = (ns.date - pd.to_timedelta(ns.date.dt.weekday, unit='D')).dt.strftime('%Y-%m-%d')
ns['cost'] = cost['night_store_cost_per_store_per_night_inr']
ns.groupby(['city','store_id','week'], as_index=False).cost.sum().to_csv('dash_data/store_cost.csv', index=False)
print('dashboard data saved')
