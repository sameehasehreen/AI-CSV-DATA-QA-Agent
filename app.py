from flask import Flask, render_template, request
import plotly.express as px
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

df = None


@app.route("/", methods=["GET", "POST"])
def home():
    global df

    table = None
    answer = ""
    chart = None
    pie_chart = None

    if request.method == "POST":

        # Upload CSV/Excel
        if "file" in request.files:

            file = request.files["file"]

            if file.filename != "":

                filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
                file.save(filepath)

                if file.filename.endswith(".csv"):
                    df = pd.read_csv(filepath)

                elif file.filename.endswith(".xlsx"):
                    df = pd.read_excel(filepath)

                table = df.head().to_html(
                    classes="table table-bordered",
                    index=False
                )

        # Ask Question
        question = request.form.get("question")

        if question and df is not None:

            q = question.lower()

            if "total sales" in q:

                total = df["Sales"].sum()
                answer = f"Total Sales = ₹{total:,}"

            elif "average sales" in q:

                avg = df["Sales"].mean()
                answer = f"Average Sales = ₹{avg:.2f}"

            elif "highest sales" in q:

                highest = df.loc[df["Sales"].idxmax()]
                answer = (
                    f"Highest Sales Product: "
                    f"{highest['Product']} "
                    f"from {highest['Region']} "
                    f"with ₹{highest['Sales']}"
                )

            elif "lowest sales" in q:

                lowest = df.loc[df["Sales"].idxmin()]
                answer = (
                    f"Lowest Sales Product: "
                    f"{lowest['Product']} "
                    f"from {lowest['Region']} "
                    f"with ₹{lowest['Sales']}"
                )

            elif "total profit" in q:

                total_profit = df["Profit"].sum()
                answer = f"Total Profit = ₹{total_profit:,}"

            elif "average profit" in q:

                avg_profit = df["Profit"].mean()
                answer = f"Average Profit = ₹{avg_profit:.2f}"

            elif "highest profit product" in q:

                product = df.loc[df["Profit"].idxmax()]
                answer = (
                    f"{product['Product']} has the highest profit "
                    f"of ₹{product['Profit']}"
                )

            elif "sales by region" in q:

                region_sales = (
                    df.groupby("Region")["Sales"]
                    .sum()
                    .reset_index()
                )

                answer = region_sales.to_html(
                    classes="table table-bordered",
                    index=False
                )

                fig = px.bar(
                    region_sales,
                    x="Region",
                    y="Sales",
                    title="Sales by Region"
                )

                chart = fig.to_html(full_html=False)

                pie = px.pie(
                    region_sales,
                    values="Sales",
                    names="Region",
                    title="Sales Distribution"
                )

                pie_chart = pie.to_html(full_html=False)

            elif "number of records" in q:

                answer = f"Total Records = {len(df)}"

            elif "summary" in q:

                answer = df.describe().to_html(
                    classes="table table-bordered"
                )

            else:

                answer = """
Available Questions:

1. Total Sales
2. Average Sales
3. Highest Sales
4. Lowest Sales
5. Total Profit
6. Average Profit
7. Highest Profit Product
8. Sales by Region
9. Number of Records
10. Summary
"""

    return render_template(
        "index.html",
        table=table,
        answer=answer
    )

if __name__ == "__main__":
    app.run(debug=True)