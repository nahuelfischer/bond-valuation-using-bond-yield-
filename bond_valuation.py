import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Bond Valuation", layout="centered")

st.title("Bond Valuation (using bond yield)")

st.markdown("""
This tool computes the **value of a bond** ($B$) by using its **bond yield** ($y$, continuous compounding).

#### Formulae:

- $B$ = $\\sum_{i=1}^n c_i e^{-yt_i}$  
- $D$ = $\\sum_{i=1}^n t_i c_i e^{-yt_i} B^{-1}$  
  where  
  • $n$ = number of coupon payments  
  • $c_i$ = cashflow at time $t_i$  
  • $t_i$ = time (years)  
  • $D$ = Macaulay duration (years)  
""")


#Freq
def _freq_per_year_from_string(freq):
    if freq is None:
        return 1
    s = str(freq).lower()
    if "month" in s:
        return 12
    if "quarter" in s:
        return 4
    if "semi" in s:
        return 2
    return 1


def cashflow(maturity_years, face_value, coupon_perc, coupon_freq="Yearly", include_principal=True):
    """Return pandas.Series indexed by time in years with cashflow amounts."""
    if maturity_years is None or face_value is None or coupon_perc is None:
        raise ValueError("maturity_years, face_value and coupon_perc are required")
    n_per_year = _freq_per_year_from_string(coupon_freq)
    coupon_rate = float(coupon_perc) / 100.0
    n_periods = int(np.ceil(float(maturity_years) * n_per_year))
    if n_periods <= 0:
        raise ValueError("maturity must be > 0")
    times = np.arange(1, n_periods + 1) / n_per_year
    times = times.astype(float)
    times[-1] = float(maturity_years)
    coupon_payment = float(face_value) * coupon_rate / n_per_year
    payments = np.full(n_periods, coupon_payment, dtype=float)
    if include_principal:
        payments[-1] += float(face_value)
    s = pd.Series(data=payments, index=times, name="cashflow")
    s.index.name = "time_years"
    return s


def pv_continuous(cashflows: pd.Series, yield_perc):
    y = float(yield_perc) / 100.0
    if cashflows.empty:
        return 0.0
    return float((cashflows * np.exp(-y * cashflows.index)).sum())


def macaulay_duration_continuous(cashflows: pd.Series, yield_perc, pv=None):
    y = float(yield_perc) / 100.0
    if cashflows.empty:
        return 0.0
    if pv is None:
        pv = pv_continuous(cashflows, yield_perc)
    if pv == 0:
        return float('nan')
    numerator = (cashflows.index * cashflows * np.exp(-y * cashflows.index)).sum()
    return float(numerator / pv)


#Inputs
col1, col2 = st.columns(2)
face_value = col1.number_input("Face Value of Bond", value=100.0, step=1.0)
coupon_perc = col2.number_input("Coupon (percentage)", value=10.0, step=0.1)

coupon_paym = st.selectbox(
    "Coupon Payment Frequency",
    ["Monthly", "Quarter annually", "Semi annually", "Yearly"],
    index=2,
)

col4, col5 = st.columns(2)
bond_yield = col4.number_input("Bond Yield (continuous compounding, percentage)", value=12.0, step=0.1)
time = col5.number_input("Bond Maturity (in years)", value=3.0, step=0.5)

st.divider()

#InputDeltaY
st.subheader("Relationship between $\\Delta B$ and $\\Delta y$")
col6, col7 = st.columns(2)
delta_y = col6.number_input("Change of y (percentage)", value=1.0, step=0.1)

st.divider()


#CalculationDisplay
if st.button("Calculate Bond Value"):
    try:
        freq = coupon_paym or "Yearly"
        cfs = cashflow(time, face_value, coupon_perc, coupon_freq=freq)

        price = pv_continuous(cfs, bond_yield)
        duration = macaulay_duration_continuous(cfs, bond_yield, pv=price)

        price_plus = pv_continuous(cfs, bond_yield + float(delta_y))
        delta_price = price_plus - price

        st.subheader("📈 Results")
        c1, c2, c3 = st.columns(3)
        c1.metric("Bond Price", f"{price:,.2f}")
        c2.metric("Duration (years)", f"{duration:.3f}")
        c3.metric("ΔPrice (for Δy)", f"{delta_price:,.2f}")

        fig, ax = plt.subplots(figsize=(7, 5))
        ax.bar(cfs.index, cfs.values, width=0.03 * max(1, cfs.index.max()))
        ax.set_xlabel("Time (years)")
        ax.set_ylabel("Cashflow")
        ax.set_title("Cashflow Schedule")
        ax.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig)

        with st.expander("Show Cashflow Schedule"):
            st.dataframe(cfs.reset_index())

            #PresentValue
            try:
                y_decimal = float(bond_yield) / 100.0
                pv_per_payment = cfs * np.exp(-y_decimal * cfs.index)

                payments_df = cfs.reset_index()
                payments_df = payments_df.rename(columns={0: 'cashflow'}) if 0 in payments_df.columns else payments_df
                payments_df['PV'] = pv_per_payment.values
                payments_df.columns = ['time_years', 'cashflow', 'PV']

                with st.expander("Present value — per payment"):
                    st.dataframe(payments_df.style.format({
                        'time_years': '{:.3f}',
                        'cashflow': '{:,.2f}',
                        'PV': '{:,.2f}'
                    }))

                yearly = payments_df.copy()
                yearly['year'] = np.ceil(yearly['time_years']).astype(int)
                yearly_agg = yearly.groupby('year', as_index=True).agg(
                    cashflow_year=('cashflow', 'sum'),
                    pv_year=('PV', 'sum')
                ).reset_index()
                yearly_agg['cum_pv'] = yearly_agg['pv_year'].cumsum()

                with st.expander("Present value — yearly aggregation"):
                    st.dataframe(yearly_agg.style.format({
                        'year': '{}',
                        'cashflow_year': '{:,.2f}',
                        'pv_year': '{:,.2f}',
                        'cum_pv': '{:,.2f}'
                    }))
            except Exception:
                pass

    except Exception as e:
        st.error(f"⚠️ Error: {e}")


