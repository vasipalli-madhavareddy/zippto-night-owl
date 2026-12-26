# Zippto Night Owl: are late-night orders making or losing money?
 
Zippto, a 10-minute grocery app, launched midnight to 4 AM delivery in 4 cities and waived the delivery fee for a random half of users. This project tests whether night delivery makes money.
 
## Links
- **Live dashboard:** https://zippto-night-owl-9acxcaahqixwwnhwhsrf9d.streamlit.app/
- **Report and CFO memo:** [report.pdf](report.pdf)
 
## Answer in short
**Night orders lose money.** Each loses ₹21.52, while each day order earns ₹97.17. The loss is about ₹6.32 lakh over the 8 weeks since launch.
 
**Recommendation:** stop free night delivery, pause night delivery in Gurugram and Hyderabad, and test Bengaluru and Mumbai with the fee for 4 weeks.
 
## What I found
 
| Metric (since 28 September 2026) | Night | Day |
|---|---|---|
| Margin per order | −₹21.52 | ₹97.17 |
| Average order value | ₹475.08 | ₹575.30 |
| On-time delivery | 80.31% | 66.58% |
| Refund rate | 2.72% | 1.81% |
 
- Night orders are 16.89% of all orders.
- Night margin by city: Bengaluru −₹1.77, Mumbai −₹9.41, Gurugram −₹50.65, Hyderabad −₹52.14.
- 85.72% of night customers placed 2 or more night orders.
- Free delivery raised night orders per user by 14.9% (95% CI about 10% to 19%).
- It did not clearly raise the share of users ordering at night, and it lowered margin per user.
- The lift fell from 37% in week 1 to about 0% in week 8.
 
## How I did it
1. **Cleaned the data:** converted 102,224 UTC timestamps to IST, standardised city names, removed 3,702 duplicate rows and 900 test orders, matched 10,005 refunds to their orders and excluded 8,661 cancelled orders. This took 340,249 raw rows to 316,981 delivered orders.
2. **Built the margin:** 22% of (GMV − discount) + delivery fee − rider cost − ₹7 packaging − night store cost. Store cost includes nights with no orders. Refunds are not deducted.
3. **Answered the 12 business questions** with pandas. Answers and queries are in the report.
4. **Analysed the experiment:** balance checks, differences with 95% confidence intervals and a week-by-week novelty check.
5. **Built a Streamlit dashboard** with filters for week, city, hour band and experiment group, and drill-down from city to store to hour.
 
## Files
| File | What it does |
|---|---|
| `analysis.py` | Cleaning, unit economics and the 12 answers |
| `experiment.py` | Experiment analysis |
| `build_data.py` | Makes the dashboard data in `dash_data/` |
| `app.py` | Streamlit dashboard |
| `requirements.txt` | Packages for the online dashboard |
 
## Run it yourself
The raw data is not included. Put the dataset files in a `data/` folder, then run:
 
```
python -m pip install pandas numpy scipy streamlit pyarrow
python analysis.py
python experiment.py
python build_data.py
python -m streamlit run app.py
```
 
## Limitations
- There is only 8 weeks of data after launch.
- No group went without night delivery, so the data cannot show whether nights build a habit or add new demand.
- Days since signup differed slightly between the experiment groups.
- The fee-on test recommendation is a projection, not a measured result.
 
## Use of AI
I used Claude to write the code, guide the setup and draft the report and this README. I ran the scripts on my computer and checked that the printed results matched the reported ones.
 
