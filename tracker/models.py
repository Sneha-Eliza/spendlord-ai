from django.db import models

# Create your models here.
#Consist of two tables - Habit (Habit such as uber, take away etc) and Transaction(expense associated with a particular habit)
class Habit(models.Model):
    name = models.CharField(max_length= 100)
    def __str__(self):
        return self.name

class Transaction(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE)
    amount = models.FloatField()
    date = models.DateField()
    def __str__(self):
        return f"{self.habit.name} - {self.amount}"
