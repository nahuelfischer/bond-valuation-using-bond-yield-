Bond valuation (using bond yield)

This python code can valuate bonds by discounting cashflows using bond yield (continously compounded). You can choose whether the coupon payments occur monthly, quarter annualy, semi annualy and yearly. There's also the possibility of calculating the change of the bond value from a change of the bond yield. The results are: Bond price, Macaulay duration and the delta of the bond price. More detailed results are displayed in a chart and in tables.

Requirements

This Python code requires the following packages:

streamlit

pandas

numpy

matplotlib

You can install any missing packages with:

pip install streamlit pandas numpy matplotlib

Once installed, run the program with:

streamlit run bond_valuation.py

This project was dedicated to what I have learnt reading Chapter 4 of John C. Hulls book.
