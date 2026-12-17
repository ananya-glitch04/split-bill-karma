from flask import Flask, render_template, request, jsonify
from graph import calculate_balances, min_transactions, simplify_transactions
from karma import assign_karma_titles, get_karma_summary

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/calculate", methods=["POST"])
def calculate():
    try:
        data = request.get_json()
        members = data.get("members", [])
        expenses = data.get("expenses", [])

        # Build pairs for graph calculation
        pairs = []
        for exp in expenses:
            payer = exp.get("payer")
            amount = exp.get("amount")
            split_among = exp.get("split_among", [])
            
            if payer and amount and split_among:
                pairs.append((payer, float(amount), split_among))

        # Calculate balances
        balances = calculate_balances(pairs)
        
        # Find minimum transactions
        transactions = min_transactions(balances)
        
        # Simplify combined transactions
        simplified = simplify_transactions(transactions)
        
        # Assign karma titles
        karma_titles = assign_karma_titles(members, balances)
        karma_summary = get_karma_summary(balances)
        
        # Count raw debts for display
        raw_debt_count = 0
        for payer, amount, split_among in pairs:
            if split_among:
                # Each person in split_among (except payer) is a raw debt
                raw_debt_count += len([p for p in split_among if p != payer])

        return jsonify({
            "balances": balances,
            "transactions": simplified,
            "transaction_count": len(simplified),
            "raw_debt_count": raw_debt_count,
            "karma_titles": karma_titles,
            "karma_summary": karma_summary
        })

    except Exception as e:
        # Print the error to the terminal for debugging
        import traceback
        print(f"Error: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/karma", methods=["POST"])
def karma():
    try:
        data = request.get_json()
        members = data.get("members", [])
        expenses = data.get("expenses", [])

        pairs = []
        for exp in expenses:
            pairs.append((exp["payer"], exp["amount"], exp["split_among"]))

        balances = calculate_balances(pairs)
        titles = assign_karma_titles(members, balances)
        summary = get_karma_summary(balances)

        return jsonify({
            "titles": titles,
            "summary": summary,
            "balances": balances
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("💸 Split-Bill Karma starting...")
    app.run(debug=True, port=8000)
    