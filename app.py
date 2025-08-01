
import streamlit as st
import pandas as pd
import re

def parse_frozenset(text):
    # Extract items from string like "frozenset({'Item1', 'Item2'})"
    return set(re.findall(r"'(.*?)'", text))

# Load rules
rule = pd.read_csv("rule.csv")

# Apply safe parser
rule['antecedents'] = rule['antecedents'].apply(lambda x: parse_frozenset(str(x)))
rule['consequents'] = rule['consequents'].apply(lambda x: parse_frozenset(str(x)))

# Recommend function
def recommend_products(user_cart, rule, top_n=5):
    recommendations = []
    for _, row in rule.iterrows():
        if set(row['antecedents']).issubset(set(user_cart)):
            for item in row['consequents']:
                if item not in user_cart:
                    recommendations.append({
                        'Product': item,
                        'Confidence': row['confidence'],
                        'Lift': row['lift']
                    })
    if not recommendations:
        return ["No strong recommendations found."]
    recommendations.sort(key=lambda x: (x['Confidence'], x['Lift']), reverse=True)
    return recommendations[:top_n]

# Streamlit UI
st.title("🛍️ Product Recommendation System")
all_products = sorted(set().union(*rule['antecedents'], *rule['consequents']))
with st.expander("ℹ️ What do Confidence and Lift mean? Click to learn!"):
    st.markdown("""
    ### 📘 Basic Concepts
    - **Confidence**: Think of it as the *chance* of buying the recommended item **if you already bought** the selected ones.
      > _Example: If you bought bread, and there's a 70% chance you also buy butter, confidence is **0.70**._

    - **Lift**: Measures how much more likely two items are bought **together** compared to random chance.
      > _Example: If lift is **2.5**, it means you're **2.5 times more likely** to buy butter if you already bought bread._

    ### 🔍 Why do these matter?
    - High **confidence** = strong likelihood.
    - High **lift** = strong relationship (more than just coincidence).

    🤓 So when you get a recommendation like:
    > 🔸 **Butter** — Confidence: `0.70`, Lift: `2.50`

    It means butter is **very likely** to be bought **with what you selected**, and this link is **much stronger than random guessing**.
    """)

user_cart = st.multiselect("🛒 Select products you bought:", all_products)


if st.button("Get Recommendations"):
    if user_cart:
        results = recommend_products(user_cart, rule)
        st.subheader("Recommended Products")
        if isinstance(results[0], dict):
            for r in results:
                st.markdown(f"🔸 **{r['Product']}** — Confidence: `{r['Confidence']:.2f}`, Lift: `{r['Lift']:.2f}`")
        else:
            st.info(results[0])
    else:
        st.warning("Please select at least one product.")
