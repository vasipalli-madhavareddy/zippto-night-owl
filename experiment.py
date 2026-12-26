from analysis import *   # reuses the cleaned data

print('\n===== EXPERIMENT =====')
c=pd.read_csv(P+'customers.csv')
u=e[['customer_id','experiment_group','n']].merge(c,on='customer_id')
G=u.experiment_group

def compare(name,col,data=u):
    a=data.loc[data.experiment_group=='free_delivery',col].dropna()
    b=data.loc[data.experiment_group=='control',col].dropna()
    diff=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    p=stats.ttest_ind(a,b,equal_var=False).pvalue
    print(f'{name:28s} free {a.mean():9.3f} control {b.mean():9.3f} diff {diff:8.3f} CI [{diff-1.96*se:.3f}, {diff+1.96*se:.3f}] p {p:.4g}')

print('\n1. Randomisation check (groups should look alike)')
print('group sizes',G.value_counts().to_dict(),'p',stats.binomtest(int((G=='control').sum()),len(u)).pvalue)
print('city p',stats.chi2_contingency(pd.crosstab(u.city,G))[1])
u['signup_days']=(LAUNCH-pd.to_datetime(u.signup_date)).dt.days
u['pre_orders']=u.customer_id.map(d[d.ist<LAUNCH].groupby('customer_id').size()).fillna(0)
compare('days since signup','signup_days'); compare('orders before launch','pre_orders')

print('\n2. Effect per assigned user')
night=s[s.night]
u['converted']=(u.n>0).astype(int)
u['night_aov']=u.customer_id.map(night.groupby('customer_id').gmv.mean())
u['night_margin']=u.customer_id.map(night.groupby('customer_id').pre.sum()).fillna(0)
u['total_margin']=u.customer_id.map(s.groupby('customer_id').pre.sum()).fillna(0)
u['day_orders']=u.customer_id.map(s[~s.night].groupby('customer_id').size()).fillna(0)
compare('conversion (any night order)','converted')
compare('night orders','n')
compare('night AOV (buyers only)','night_aov')
compare('night margin, Rs','night_margin')
compare('total margin, Rs','total_margin')
compare('day orders','day_orders')

print('\n3. Novelty check: lift by week')
size=G.value_counts()
w=night.assign(week=(night.ist-LAUNCH).dt.days//7+1, g=night.customer_id.map(e.set_index('customer_id').experiment_group))
t=w.groupby(['week','g']).size().unstack()/size
t['lift_%']=100*(t.free_delivery/t.control-1)
print(t.round(4).to_string())
print('slope of lift per week',np.polyfit(t.index,t['lift_%'],1)[0].round(2))
