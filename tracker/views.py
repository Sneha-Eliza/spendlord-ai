from django.shortcuts import render, redirect
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime
from .models import Habit, Transaction
from .ml_model import predict_next_month


def dashboard(request):

    # ==============================
    # Handle Form Submission
    # ==============================
    if request.method == "POST":
        habit_name = request.POST.get("habit")
        amount = float(request.POST.get("amount"))
        date_input = request.POST.get("date")
        today = timezone.now().date()
        if date_input:
            selected_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            if selected_date > today:
                selected_date = today
        else:
            selected_date = today

        habit, _ = Habit.objects.get_or_create(name=habit_name)

        Transaction.objects.create(
            habit=habit,
            amount=amount,
            date=selected_date
        )

        return redirect("dashboard")

    # ==============================
    # Fetch Data
    # ==============================
    transactions = Transaction.objects.all()

    total_spend = transactions.aggregate(
        total=Sum("amount")
    )["total"] or 0

    habit_totals = list(
        transactions
        .values("habit__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    # ==============================
    # Top Habit Logic
    # ==============================
    top_habit = None
    top_amount = 0

    if habit_totals:
        top_habit = habit_totals[0]["habit__name"]
        top_amount = habit_totals[0]["total"]

    # ==============================
    # ML Prediction
    # ==============================
    prediction = predict_next_month()

    # ==============================
    # Roast Engine 🔥
    # ==============================
    roast = "You're financially mysterious 👀"

    if total_spend == 0:
        roast = "You haven't spent anything. Are you alive? 👀"

    elif total_spend > 20000 and top_habit:
        roast = f"You spent ₹{top_amount} mostly on {top_habit}. Are you sponsoring them? 💀"

    elif total_spend > 10000 and top_habit:
        roast = f"{top_habit} is draining your wallet (₹{top_amount}). Respectfully… why? 😭"

    elif total_spend < 3000:
        roast = "Suspiciously responsible… who are you? 😏"

    if prediction and prediction > total_spend:
        roast += " Also… next month looks worse 📈💀"

    # ==============================
    # Chart Data
    # ==============================
    labels = [item["habit__name"] for item in habit_totals]
    values = [float(item["total"]) for item in habit_totals]

    # ==============================
    # Context
    # ==============================
    today = timezone.now().date()

    context = {
        "total_spend": total_spend,
        "habit_totals": habit_totals,
        "prediction": prediction,
        "roast": roast,
        "top_habit": top_habit,
        "top_amount": top_amount,
        "today": today,
        "labels": labels,
        "values": values,
    }

    return render(request, "tracker/dashboard.html", context)
