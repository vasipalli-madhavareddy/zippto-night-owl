import pandas as pd, numpy as np, json
from scipy import stats
P='data/'
o=pd.read_csv(P+'orders.csv'); raw=len(o)
cost=json.load(open(P+'cost_sheet.json'))

# 1. timestamps -> IST (rows ending in Z are UTC)
utc=o.created_at.str.endswith('Z')
ts=pd.to_datetime(o.created_at.str.replace('T',' ').str.rstrip('Z'))
o['ist']=ts+pd.to_timedelta(np.where(utc,330,0),unit='min')
# 2. city spellings
o['city']=o.city.str.strip().str.lower().map({'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru',
 'mumbai':'Mumbai','bombay':'Mumbai','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'})
assert o.city.notna().all()
# 3. duplicates (one per order_id)
print('copies disagreeing on IST time:',(o.groupby('order_id').ist.nunique()>1).sum())
c=o.drop_duplicates('order_id'); dups=raw-len(c)
# 4. test orders
tests=c.is_test.sum(); c=c[~c.is_test]
# 5. split refunds, keep delivered
ref=c[c.status=='REFUNDED']; d=c[c.status=='DELIVERED'].copy()
print(f'raw {raw}, UTC raw {utc.sum()}, duplicates {dups}, tests {tests}, cancelled {(c.status=="CANCELLED").sum()}, refunds {len(ref)}, delivered {len(d)}')
r=(-ref.set_index(ref.order_id.str.replace('-R','')).gmv)
print('unmatched refunds',(~r.index.isin(d.order_id)).sum())
d['refund']=d.order_id.map(r).fillna(0)

LAUNCH=pd.Timestamp('2026-09-28')
s=d[d.ist>=LAUNCH].copy(); s['night']=s.ist.dt.hour<4
print('date range',d.ist.min(),d.ist.max())
rider=pd.read_csv(P+'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
s['rider']=s.ist.dt.hour.map(rider)
s['pre']=cost['gross_margin_on_goods']*(s.gmv-s.discount)+s.delivery_fee-s.rider-cost['packaging_cost_per_order']
st=pd.read_csv(P+'stores.csv')
nights=(s.ist.max().normalize()-LAUNCH).days+1
fixed=st.night_enabled.sum()*nights*cost['night_store_cost_per_store_per_night_inr']
print('nights',nights,'night store cost',fixed,'night orders at non-night stores',(s.night&~s.store_id.isin(st[st.night_enabled].store_id)).sum())

print('\nQ2',(s.groupby('city').gmv.sum()-s.groupby('city').refund.sum()).sort_values(ascending=False).round(0).to_dict())
print('Q3',round(100*s.night.mean(),2))
g=s.groupby('night')
print('Q4 AOV',g.gmv.mean().round(2).to_dict())
print('Q5 on-time',(100*(s.delivered_minutes<=s.promised_minutes).groupby(s.night).mean()).round(2).to_dict(),'missing mins',s.delivered_minutes.isna().sum())
cm=g.pre.sum(); n=g.size(); cm[True]-=fixed
print('Q6 CM/order',(cm/n).round(2).to_dict())
print('   refund-adjusted',((cm-cost['gross_margin_on_goods']*g.refund.sum())/n).round(2).to_dict())
ns=s[s.night]
city_fixed=st[st.night_enabled].groupby('city').size()*nights*cost['night_store_cost_per_store_per_night_inr']
print('Q7',((ns.groupby('city').pre.sum()-city_fixed)/ns.groupby('city').size()).round(2).to_dict())
k=ns.groupby('customer_id').size(); print('Q8',round(100*(k>=2).mean(),2))
print('Q9 refund%',(100*g.refund.sum()/g.gmv.sum()).round(3).to_dict())

e=pd.read_csv(P+'experiment_assignment.csv')
e['n']=e.customer_id.map(k).fillna(0)
a=e[e.experiment_group=='free_delivery'].n; b=e[e.experiment_group=='control'].n
diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
print('Q12 free',a.mean(),'control',b.mean(),'lift%',100*diff/b.mean(),'CI%',100*(diff-1.96*se)/b.mean(),100*(diff+1.96*se)/b.mean(),'p',stats.ttest_ind(a,b,equal_var=False).pvalue)
