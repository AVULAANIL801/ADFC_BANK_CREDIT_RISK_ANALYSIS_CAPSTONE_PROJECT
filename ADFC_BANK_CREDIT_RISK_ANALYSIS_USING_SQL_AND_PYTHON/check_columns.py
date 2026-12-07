import pandas as pd

files = ["customers", "credit_scores", "loan_applications",
         "loan_accounts", "repayment_history"]

for f in files:
    df = pd.read_csv(f + ".csv")
    print("\n" + "=" * 60)
    print(f.upper())
    print("=" * 60)
    print(list(df.columns))

    # show the values of columns related to default, outstanding or loan id
    for c in df.columns:
        name = c.lower()
        if "default" in name or "status" in name:
            print("\nValues in", c, ":")
            print(df[c].value_counts(dropna=False).head(10))
        if "outstanding" in name or "balance" in name or "id" in name:
            print("\nSample of", c, ":", list(df[c].head(3)))